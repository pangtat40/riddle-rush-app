"""Direct (in-memory) tests for Riddle Rush.

LLM verdicts are mocked; consensus itself is exercised by the Studionet
integration evidence, not here.
"""
import time

import pytest

GEN = 10**18
CONTRACT = "contracts/riddle_rush.py"
QUESTION = "I have keys but open no locks. What am I?"
CRITERIA = (
    "CORRECT when the answer names a keyboard (any language, synonyms "
    "and spelling variants allowed). A piano is INCORRECT."
)
FEE = GEN // 10


@pytest.fixture
def clock(monkeypatch):
    state = {"now": 1_800_000_000}
    monkeypatch.setattr(time, "time", lambda: state["now"])
    return state


def deploy(vm, direct_deploy, host):
    vm.sender = host
    vm.value = 0
    return direct_deploy(CONTRACT)


def open_round(vm, game, host, seed=2 * GEN, duration=3600):
    vm.sender = host
    vm.value = seed
    rid = game.create_round("Keys riddle", QUESTION, CRITERIA, FEE, duration)
    vm.value = 0
    return rid


def guess(vm, game, player, rid, answer, value=FEE):
    vm.sender = player
    vm.value = value
    gid = game.submit_guess(rid, answer)
    vm.value = 0
    return gid


def mock_verdict(vm, verdict):
    vm.clear_mocks()
    vm.mock_llm(
        "judge of a riddle game",
        '{"verdict": "%s", "reason": "mocked"}' % verdict,
    )


def test_wrong_fee_grows_pot_first_correct_wins(
    direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie, clock
):
    game = deploy(direct_vm, direct_deploy, direct_alice)
    rid = open_round(direct_vm, game, direct_alice)
    assert game.get_round(rid)["pot"] == str(2 * GEN)

    wrong = guess(direct_vm, game, direct_bob, rid, "a piano")
    mock_verdict(direct_vm, "INCORRECT")
    assert game.judge_guess(wrong) == "INCORRECT"
    assert game.get_round(rid)["pot"] == str(2 * GEN + FEE)
    assert game.get_round(rid)["status"] == "OPEN"

    right = guess(direct_vm, game, direct_charlie, rid, "a keyboard")
    mock_verdict(direct_vm, "CORRECT")
    assert game.judge_guess(right) == "CORRECT"
    rnd = game.get_round(rid)
    assert rnd["status"] == "WON"
    assert rnd["payout"] == str(2 * GEN + 2 * FEE)
    assert rnd["winning_guess"] == right


def test_unjudged_guess_refunded_after_win(
    direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie, clock
):
    game = deploy(direct_vm, direct_deploy, direct_alice)
    rid = open_round(direct_vm, game, direct_alice)
    late = guess(direct_vm, game, direct_bob, rid, "a typewriter")
    right = guess(direct_vm, game, direct_charlie, rid, "keyboard")
    mock_verdict(direct_vm, "CORRECT")
    game.judge_guess(right)

    direct_vm.sender = direct_bob
    assert game.claim_refund(late) == "fee refunded"
    assert game.get_guess(late)["refunded"] is True
    with direct_vm.expect_revert("already refunded"):
        game.claim_refund(late)


def test_expire_refunds_everyone(
    direct_vm, direct_deploy, direct_alice, direct_bob, clock
):
    game = deploy(direct_vm, direct_deploy, direct_alice)
    rid = open_round(direct_vm, game, direct_alice, duration=600)
    gid = guess(direct_vm, game, direct_bob, rid, "a piano")
    mock_verdict(direct_vm, "INCORRECT")
    game.judge_guess(gid)

    with direct_vm.expect_revert("deadline has not passed"):
        game.expire_round(rid)
    clock["now"] += 601
    assert game.expire_round(rid) == "EXPIRED"

    direct_vm.sender = direct_bob
    assert game.claim_refund(gid) == "fee refunded"
    direct_vm.sender = direct_alice
    assert game.claim_seed(rid) == "seed refunded"
    with direct_vm.expect_revert("already claimed"):
        game.claim_seed(rid)


def test_expire_blocked_by_unjudged_guess(
    direct_vm, direct_deploy, direct_alice, direct_bob, clock
):
    game = deploy(direct_vm, direct_deploy, direct_alice)
    rid = open_round(direct_vm, game, direct_alice, duration=600)
    guess(direct_vm, game, direct_bob, rid, "keyboard")
    clock["now"] += 601
    with direct_vm.expect_revert("judge pending guesses first"):
        game.expire_round(rid)


def test_access_control_and_exact_fee(
    direct_vm, direct_deploy, direct_alice, direct_bob, clock
):
    game = deploy(direct_vm, direct_deploy, direct_alice)
    rid = open_round(direct_vm, game, direct_alice)

    # Host cannot guess in their own round.
    with direct_vm.expect_revert("host cannot guess"):
        guess(direct_vm, game, direct_alice, rid, "keyboard")
    # Exact entry fee enforced.
    with direct_vm.expect_revert("entry fee"):
        guess(direct_vm, game, direct_bob, rid, "keyboard", value=FEE // 2)
    # Unknown ids rejected.
    with direct_vm.expect_revert("unknown round"):
        game.get_round(99)
    # Refund not available while the round is open.
    gid = guess(direct_vm, game, direct_bob, rid, "a piano")
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("not refundable"):
        game.claim_refund(gid)
    # Double judging rejected.
    mock_verdict(direct_vm, "INCORRECT")
    game.judge_guess(gid)
    with direct_vm.expect_revert("already judged"):
        game.judge_guess(gid)

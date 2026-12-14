# Riddle Rush

A live riddle arena judged by **meaning**, built as an Intelligent
Contract on [GenLayer](https://genlayer.com) Studionet.

**Play it:** https://pangtat40.github.io/riddle-rush-app/

A host opens a round: a riddle, plain-language criteria for what counts
as a correct answer (synonyms, spelling variants, other languages — the
host writes the rules up front), a prize seed in GEN, a fixed entry fee
per guess, and a deadline. Players submit free-text answers with the
entry fee. Every guess is judged the moment anyone calls `judge_guess`:
GenLayer validators run an LLM against the host's criteria under
consensus and return one verdict from a closed set — **CORRECT** or
**INCORRECT**.

- The **first guess judged CORRECT takes the whole pot** immediately:
  the host's seed plus every judged-wrong entry fee plus the winner's
  own fee. Wrong fees grow the pot in real time, so the arena rewards
  speed.
- Guesses still unjudged when a round is won get their **fee back**.
- If nobody solves the riddle by the deadline, anyone can expire the
  round (once every guess has been judged, so a correct answer submitted
  in time can never be expired away): the **host reclaims the seed and
  every entry fee is refunded**. An unsolvable riddle earns the host
  nothing.
- The host cannot guess in their own round. There is no admin, owner
  withdrawal, or pause path: money moves only through the state machine.

## How judgment works

Equivalence strategy: custom leader/validator via
`gl.vm.run_nondet_unsafe`. The leader's LLM returns `{verdict, reason}`;
each validator re-runs the same prompt and accepts only if its own
verdict matches. The reason text is display-only and never compared,
because validators cannot reproduce prose byte-for-byte. All host and
player text is fenced as untrusted data in the prompt; an answer that
tries to instruct the judge, or offers more than one distinct guess, is
INCORRECT unless the host's criteria explicitly allow it.

Unlike commit–reveal riddle designs, Riddle Rush is a **live arena**:
criteria are public up front, answers are judged one by one as they
arrive, and the pot visibly grows with every wrong guess.

## Repository layout

- `contracts/riddle_rush.py` — the Intelligent Contract (pinned GenVM
  runner).
- `frontend/` — static dApp (genlayer-js): read-only browsing, demo
  wallet with Studionet faucet, round list, answer/judge/refund flows,
  submitted → pending → finalized/failed transaction states.
- `docs/` — built site served by GitHub Pages (`npm run build`).
- `tests/direct/` — in-memory tests with mocked LLM verdicts.
- `tests/integration/test_studionet.mjs` — live Studionet test: fresh
  deploy, wrong guess grows pot, correct guess paid (balance-verified),
  unjudged fee refunded, expired round refunds everyone, final contract
  balance zero.
- `scripts/demo.mjs` — production deploy + seeded demo rounds (one won,
  one open for visitors, one expired/refunded).
- `assets/` — logo and demo-video tooling (code-drawn, English
  voiceover + burned subtitles).

## Quality gates

```bash
genvm-lint check contracts/riddle_rush.py --json   # PASS
pytest tests/direct/ -v                            # see note below
npm run test:integration                           # live Studionet
npm run build                                      # frontend -> docs/
```

Note: in the build environment used for this project, genlayer-test's
direct loader failed to import the contract ("unexpected end of
memory"), so the direct tests are written but could not execute there;
the live Studionet integration test covers every path end to end with
real consensus. On a healthy machine `pytest tests/direct/ -v` should
run them as-is.

## Network

GenLayer Studionet, chain 61999 — simulation funds only, no real value.
Demo wallets generated in the browser are throwaway accounts; never send
real funds to them.

MIT licensed.

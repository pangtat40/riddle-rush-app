# Riddle Rush dApp — PROGRESS

Updated 2026-12-14 (second Builder Project, Gaming category; user order
14:06 WIB "pilih dari kategori yang mudah dibuat dan tidak ada bug").

## Deliverable
- Live app: https://pangtat40.github.io/riddle-rush-app/ (GitHub Pages,
  legacy build from `main:/docs`).
- Repo: https://github.com/pangtat40/riddle-rush-app
- Production contract (Studionet, chain 61999):
  0xA4Dae3C9818bC1e8F8E06f657D331545E267299F
  Explorer: https://explorer-studio.genlayer.com/address/0xA4Dae3C9818bC1e8F8E06f657D331545E267299F
  Deploy tx: 0x369d0df84438ae41ad7b606d8696ef276540f0e7956d172fe5f98750c38ae502
- Seeded demo rounds: #0 "Keys and space" WON (piano INCORRECT → pot
  2.1 GEN; "It's a computer keyboard!" CORRECT → 2.2 GEN paid,
  balance-verified); #1 "The echo" OPEN for visitors (3 GEN pot,
  0.1 GEN fee, 30-day deadline); #2 "River riddle" EXPIRED unsolved
  (fee refunded, seed reclaimed). Contract balance 3 GEN = open pot.

## Concept / differentiation
Live riddle arena: public criteria up front, free-text answers judged
one by one as they arrive (CORRECT/INCORRECT closed set), wrong fees
grow the pot, first correct takes all instantly; expiry refunds every
fee + seed. Deliberately different from existing commit–reveal riddle
projects (Sphinx, Riddle Vault — checked 2026-12-14): no sealing or
reveal windows, speed is the mechanic. Simple state machine chosen for
the user's "easy to build, bug-free" bar: 6 writes, 5 views, no
challenge/correction rounds.

## Quality gates (genlayer-dev workflow)
- Lint: `genvm-lint check contracts/riddle_rush.py --json` PASS
  (11 methods: 6 write, 5 view; warnings only for time.time() deadline
  reads + newer runner available; pinned runner py-genlayer:1jb45aa8…,
  same as the proven FolioFund deploy).
- Direct tests: written (tests/direct/test_riddle_rush.py — pot growth
  + first-correct payout, unjudged refund after win, expiry refunds,
  expire blocked by unjudged guess, access control/exact fee, mocked
  LLM) but BLOCKED in build environment: genlayer-test direct loader
  failed to import the contract ("unexpected end of memory") — same
  environment failure as FolioFund. Honest blocker; next step on a
  healthy machine: `pytest tests/direct/ -v`.
- Integration: PASSED live on Studionet — fresh deploy
  0x65F61E59eF7Af265775d7Ef0Ba62041676D3E0a9, every path exercised with
  real consensus and balances verified (wrong fee grows pot 2.0→2.1,
  correct takes 2.2, unjudged fee refunded, expiry fee+seed refunded,
  final contract balance 0). `npm run test:integration`.
- Production demo: scripts/demo.mjs hit a transient Studionet RPC error
  (HTML error page) after round 0 creation; scripts/resume-demo.mjs
  completed the demo from live state with fresh throwaway accounts.

## Assets
- assets/logo.png — 512×512 PNG, ~50 KB, code-drawn (gold question
  mark in a speed ring on purple, no text).
- assets/riddle-rush-demo.mp4 — ~66 s, 1080×1920, English voiceover +
  burned subtitles (gitignored via *.mp4; uploaded to Muse storage for
  the user to post on X).
- SUBMISSION.md — paste-ready Portal Project form values (01–07 +
  evidence).

## State
Portal NOT submitted — user fills the form himself (steps in
SUBMISSION.md). Deployed from throwaway Studionet accounts; Portal-
linked wallet key never imported. Studionet simulation funds only.

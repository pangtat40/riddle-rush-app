# Riddle Rush — Portal Builder Project submission (paste-ready)

## 01 Identity
- **Logo:** upload `assets/logo.png` (512×512 PNG, ~50 KB)
- **Project Name:** `Riddle Rush`
- **Primary Tag:** **Gaming**
- **Tag 1 / Tag 2:** subtag options appear after picking Gaming; choose
  the two closest, in this priority order: "Puzzle / Riddle Games",
  "Quiz / Trivia", "AI Judges / LLM Judging", "Prize Pools / Wager
  Games", "Casual Games". (Exact labels unknown until the dropdown
  opens — pick nearest matches.)

## 02 Project Summary — One-liner (≤180 chars)
> A live riddle arena where GenLayer validators and an LLM judge free-text answers by meaning — first correct answer takes the pot.

## 03 Project Overview — Description (≤1,000 chars)
> Riddle Rush is a live riddle arena judged by meaning, not spelling. A host seeds a prize pot in GEN and writes the riddle plus plain-language criteria for what counts as correct — synonyms, spelling variants, other languages; the host sets the rules up front. Players answer in free text for a small entry fee. Anyone can trigger judging: GenLayer validators run an LLM against the host's criteria under consensus and return CORRECT or INCORRECT. Wrong fees grow the pot in real time; the first correct answer takes everything instantly. Guesses still unjudged when a round is won are refunded, and if nobody solves the riddle by the deadline, every fee comes back and the host reclaims the seed — an unsolvable riddle earns nothing. No admin backdoor. Live dApp with demo wallet; every path demoed end to end on Studionet.

## 04 Demo Video (optional)
Post `assets/riddle-rush-demo.mp4` on X with this text, paste the post link:
> 🧩 Introducing Riddle Rush — a live riddle arena judged by meaning, built as an Intelligent Contract on @GenLayer.
>
> Hosts seed a prize pot and define what counts as correct. Players answer in free text; validators + an LLM judge each guess under consensus. Wrong fees grow the pot — first correct answer takes it all.
>
> Play the live app 👉 https://pangtat40.github.io/riddle-rush-app/
>
> No exact spelling. Just meaning. #GenLayer #IntelligentContracts

## 05 How-to — Write the exact path
1. **Open the live app** — Go to https://pangtat40.github.io/riddle-rush-app/ . Rounds and guesses load read-only from the Studionet contract — no wallet needed to browse. Round #0 shows a won game, round #1 is open to play.
2. **Create and fund a demo wallet** — Click "Create demo wallet", then "Fund from Studionet faucet". Throwaway in-browser account, simulation funds only.
3. **Answer the open riddle** — On round #1 ("The echo") click "✍️ Answer", type your answer in your own words, confirm. The 0.1 GEN entry fee is taken and your guess appears as PENDING.
4. **Trigger the on-chain judging** — Click "⚖ Judge" on your guess. Validators run an LLM against the host's criteria under consensus; the verdict (CORRECT or INCORRECT, with the judge's reason) appears on the guess card. A CORRECT verdict pays the whole pot to you immediately.
5. **Or host your own round** — In "Host a round", keep the prefilled example or write your own riddle and criteria, click "Create + fund round", watch submitted → pending → finalized. Your round card appears; other wallets can answer it (the host cannot guess in their own round).
6. **Refunds** — If a round expires unsolved, players click "Claim fee refund" and the host clicks "Claim seed back". Unjudged guesses in a won round can also claim their fee back.

## 06 Review Verification — Prove the path works
- **Expected verification outcome (≤500 chars):**
> Following the how-to on the live app: rounds load from the contract (round #0 WON with a 2.2 GEN payout, round #1 OPEN with a 3 GEN pot). Answering round #1 creates a PENDING guess; clicking Judge returns an LLM verdict under validator consensus with a reason. A correct answer ("an echo") wins the pot immediately; a wrong one grows it. All state is read live from the Studionet contract linked below.
- **Contract Link 1:** https://explorer-studio.genlayer.com/address/0xA4Dae3C9818bC1e8F8E06f657D331545E267299F

## 07 Project Links
- **Website (required):** https://pangtat40.github.io/riddle-rush-app/
- **GitHub:** https://github.com/pangtat40/riddle-rush-app

## Evidence & Supporting Information
- **GitHub Repository (required):** https://github.com/pangtat40/riddle-rush-app

## Exact user steps
1. Download logo + video from the Muse storage links in the chat report
   (before they expire).
2. Post the video on X with the text above; copy the post link.
3. portal.genlayer.foundation/submit-contribution → Builder → Project.
4. Fill 01–07 with the values above (Tag 1/2: nearest matches per the
   priority list).
5. Submit, screenshot the confirmation.

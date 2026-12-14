"""Scene script for Riddle Rush demo video. 'spoken' goes to TTS, 'subs' burned in."""

SCENES = [
    {
        "id": "hook",
        "title": "Riddle Rush",
        "spoken": "A riddle, a prize pot, and an A I judge that understands "
                  "meaning, not spelling. This is Riddle Rush, an "
                  "Intelligent Contract on GenLayer.",
        "subs": "A riddle, a prize pot, and an AI judge that understands "
                "meaning, not spelling. This is Riddle Rush on GenLayer.",
    },
    {
        "id": "host",
        "title": "Host a round",
        "spoken": "A host seeds the pot and writes the riddle, plus plain "
                  "language criteria for what counts as correct. Synonyms "
                  "allowed? The host decides, up front.",
        "subs": "The host seeds the pot, writes the riddle, and defines "
                "what counts as correct — in plain language.",
    },
    {
        "id": "guess",
        "title": "Answer in free text",
        "spoken": "Players answer in their own words for a small entry fee. "
                  "No exact string to match. Any language works.",
        "subs": "Players answer in their own words for a small entry fee. "
                "No exact string to match.",
    },
    {
        "id": "judge",
        "title": "Validators judge",
        "spoken": "Press judge, and GenLayer validators run an L L M against "
                  "the host criteria under consensus: correct, or incorrect.",
        "subs": "Validators run an LLM against the host criteria under "
                "consensus: CORRECT or INCORRECT.",
    },
    {
        "id": "pot",
        "title": "Wrong fees grow the pot",
        "spoken": "Every wrong answer feeds the pot. The first correct "
                  "answer takes everything, instantly and automatically.",
        "subs": "Wrong fees grow the pot. First correct answer takes "
                "everything, instantly.",
    },
    {
        "id": "refund",
        "title": "Nobody solves it?",
        "spoken": "If nobody solves it by the deadline, every entry fee "
                  "comes back and the host reclaims the seed. An "
                  "unsolvable riddle earns nothing.",
        "subs": "Unsolved by the deadline? Every fee refunds and the host "
                "reclaims the seed.",
    },
    {
        "id": "outro",
        "title": "Play it live",
        "spoken": "Riddle Rush is live on GenLayer Studionet. Create a demo "
                  "wallet, take your shot, and beat the arena.",
        "subs": "Live on GenLayer Studionet — pangtat40.github.io/riddle-rush-app",
    },
]

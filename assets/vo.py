"""Generate per-scene voiceover MP3s with the Muse tts CLI; record durations."""

import json
import subprocess
import sys
from pathlib import Path

from scenes import SCENES

HERE = Path(__file__).parent
AUDIO = HERE / "audio"


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def main() -> None:
    AUDIO.mkdir(exist_ok=True)
    durations = {}
    for scene in SCENES:
        out = AUDIO / f"{scene['id']}.mp3"
        if not out.exists():
            print(f"synthesizing {scene['id']} ...", flush=True)
            r = subprocess.run(
                ["/opt/hatch/bin/tts", "speak", "--language", "en",
                 "--output", str(out), "--text-stdin"],
                input=scene["spoken"], capture_output=True, text=True,
            )
            print(r.stdout.strip()[-300:])
            if r.returncode != 0 or not out.exists():
                print(r.stderr.strip()[-500:], file=sys.stderr)
                sys.exit(f"TTS failed for {scene['id']}")
        durations[scene["id"]] = round(duration(out), 3)
        print(scene["id"], durations[scene["id"]], "s")
    (HERE / "durations.json").write_text(json.dumps(durations, indent=2))
    print("total speech:", round(sum(durations.values()), 2), "s")


if __name__ == "__main__":
    main()

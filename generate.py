import argparse, json, os, random, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "output"
STORIES = json.loads((ROOT / "stories.json").read_text(encoding="utf-8"))

def run(cmd, env=None):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True, env=env)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=3)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    random.seed()
    chosen = random.sample(STORIES, k=min(args.count, len(STORIES)))
    for i, story in enumerate(chosen, 1):
        slug = f"episode_{i:02d}"
        text = f'{story["hook"]} {story["body"]} {story["ending"]}'
        (OUT / f"{slug}.txt").write_text(text, encoding="utf-8")
        wav = OUT / f"{slug}.wav"
        silent = OUT / f"{slug}_silent.webm"
        mp4 = OUT / f"{slug}.mp4"

        # Voix locale française, sans service externe.
        run(["espeak-ng", "-v", "fr-fr", "-s", "153", "-p", "42", "-a", "175", "-w", str(wav), text])

        env = os.environ.copy()
        env["SCENE_TITLE"] = story["title"]
        env["SCENE_HOOK"] = story["hook"]
        env["SCENE_BODY"] = story["body"]
        env["SCENE_ENDING"] = story["ending"]
        env["SCENE_TYPE"] = story["scene"]
        env["OUTPUT_WEBM"] = str(silent.resolve())
        run(["node", str(ROOT / "src" / "render.mjs")], env=env)
        run([
            "ffmpeg", "-y", "-i", str(silent), "-i", str(wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "25",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
            "-shortest", "-movflags", "+faststart", str(mp4)
        ])
        silent.unlink(missing_ok=True)
        wav.unlink(missing_ok=True)
        print(f"Created: {mp4}", flush=True)

if __name__ == "__main__":
    main()

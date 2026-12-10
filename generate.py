import json, os, random, subprocess
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "output"
VOICE = "fr_FR-siwis-medium"

def run(cmd, **kwargs):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True, **kwargs)

def duration_of(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True
    )
    return float(r.stdout.strip())

def make_ass(text, audio_duration, output):
    # Affiche une phrase à la fois, calée sur la durée audio estimée par longueur.
    import re
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
    if not sentences:
        sentences = [text]
    weights = [max(1, len(s)) for s in sentences]
    total = sum(weights)
    def stamp(seconds):
        cs = int(round(seconds * 100))
        h, cs = divmod(cs, 360000)
        m, cs = divmod(cs, 6000)
        sec, cs = divmod(cs, 100)
        return f"{h}:{m:02d}:{sec:02d}.{cs:02d}"
    lines = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 720", "PlayResY: 1280",
        "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,Arial,40,&H00FFFFFF,&H000000FF,&H00101010,&HBB000000,-1,0,0,0,100,100,0,0,1,3,1,2,52,52,190,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
    ]
    cursor = 0.0
    for sentence, weight in zip(sentences, weights):
        span = audio_duration * weight / total
        escaped = sentence.replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}")
        lines.append(f"Dialogue: 0,{stamp(cursor)},{stamp(cursor+span)},Default,,0,0,0,,{escaped}")
        cursor += span
    output.write_text("\n".join(lines), encoding="utf-8")

def main():
    OUT.mkdir(exist_ok=True)
    stories = json.loads((ROOT / "stories.json").read_text(encoding="utf-8"))
    count = int(os.getenv("VIDEO_COUNT", "1"))
    chosen = random.sample(stories, k=min(count, len(stories)))
    for i, story in enumerate(chosen, 1):
        slug = f"episode_{i:02d}"
        text = f'{story["hook"]} {story["body"]} {story["ending"]}'
        (OUT / f"{slug}.txt").write_text(text, encoding="utf-8")
        wav, silent, mp4 = OUT/f"{slug}.wav", OUT/f"{slug}_silent.webm", OUT/f"{slug}.mp4"

        # Piper neuronal hors-ligne après téléchargement du modèle dans le workflow.
        run(["python", "-m", "piper", "-m", VOICE, "-f", str(wav), "--", text])
        audio_seconds = duration_of(wav)
        video_seconds = max(25.0, audio_seconds + 0.8)

        env = os.environ.copy()
        env.update({
            "SCENE_TITLE": story["title"],
            "SCENE_HOOK": story["hook"],
            "SCENE_BODY": story["body"],
            "SCENE_ENDING": story["ending"],
            "OUTPUT_WEBM": str(silent.resolve()),
            "VIDEO_DURATION": str(round(video_seconds, 2))
        })
        run(["node", str(ROOT / "src" / "render.mjs")], env=env)

        ass = OUT / f"{slug}.ass"
        make_ass(text, audio_seconds, ass)
        # Sous-titres incrustés via libass ; le son est prolongé jusqu'à la fin de la vidéo.
        ass_path = ass.as_posix().replace(":", r"\\:")
        video_filter = f"subtitles='{ass_path}',fps=30,scale=720:1280:flags=lanczos,format=yuv420p"
        run([
            "ffmpeg", "-y", "-i", str(silent), "-i", str(wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-t", str(video_seconds), "-vf", video_filter,
            "-af", "apad", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(mp4)
        ])
        silent.unlink(missing_ok=True)
        wav.unlink(missing_ok=True)
        ass.unlink(missing_ok=True)
        print(f"Created: {mp4}", flush=True)

if __name__ == "__main__":
    main()

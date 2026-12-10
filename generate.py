import json, os, random, shutil, subprocess
from pathlib import Path

ROOT=Path(__file__).parent
OUT=ROOT/"output"
STORIES=json.loads((ROOT/"stories.json").read_text(encoding="utf-8"))

def run(cmd,env=None):
 print("+"," ".join(map(str,cmd)),flush=True)
 subprocess.run(cmd,check=True,env=env)

def probe_duration(path):
 result=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
  "-of","default=noprint_wrappers=1:nokey=1",str(path)],capture_output=True,text=True,check=True)
 return float(result.stdout.strip())

def main():
 OUT.mkdir(exist_ok=True)
 count=int(os.getenv("VIDEO_COUNT","1"))
 chosen=random.sample(STORIES,k=min(count,len(STORIES)))
 for i,story in enumerate(chosen,1):
  slug=f"episode_{i:02d}"; text=f'{story["hook"]} {story["body"]} {story["ending"]}'
  (OUT/f"{slug}.txt").write_text(text,encoding="utf-8")
  wav=OUT/f"{slug}.wav"; webm=OUT/f"{slug}_silent.webm"; mp4=OUT/f"{slug}.mp4"
  run(["espeak-ng","-v","fr-fr","-s","142","-p","42","-a","175","-w",str(wav),text])
  audio_seconds=probe_duration(wav)
  duration=max(30,min(45,audio_seconds+3))
  env=os.environ.copy()
  env.update({
   "SCENE_TITLE":story["title"],"SCENE_HOOK":story["hook"],
   "SCENE_BODY":story["body"],"SCENE_ENDING":story["ending"],
   "OUTPUT_WEBM":str(webm.resolve()),"VIDEO_DURATION":str(round(duration,2))
  })
  run(["node",str(ROOT/"src"/"render.mjs")],env=env)
  run(["ffmpeg","-y","-i",str(webm),"-i",str(wav),
   "-map","0:v:0","-map","1:a:0","-t",str(duration),
   "-vf","fps=30,scale=720:1280:flags=lanczos,format=yuv420p",
   "-af",f"apad=pad_dur={duration}","-c:v","libx264","-preset","veryfast",
   "-crf","19","-c:a","aac","-b:a","160k","-movflags","+faststart",str(mp4)])
  webm.unlink(missing_ok=True);wav.unlink(missing_ok=True)
  print(f"Created: {mp4} ({duration:.1f}s)",flush=True)

if __name__=="__main__":main()

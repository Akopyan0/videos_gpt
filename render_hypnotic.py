#!/usr/bin/env python3
"""JAN MUSIC: ocean stock-footage music video with bottom sound-reactive bars."""
import os, subprocess, urllib.request, time
from pathlib import Path

ROOT=Path("rendered")
ROOT.mkdir(exist_ok=True)
FOOTAGE=ROOT/"stock"
FOOTAGE.mkdir(exist_ok=True)
AUDIO_ID="1lsoXAglvhryqzGsR1FFODlvOZpQ-wBcb"
ASSETS=[
  [
    "Adis Resic",
    "https://www.pexels.com/video/futuristic-cyberpunk-city-at-night-28615179/",
    "https://videos.pexels.com/video-files/28615179/12433509_1920_1080_25fps.mp4"
  ],
  [
    "tokyo phoulike",
    "https://www.pexels.com/video/eerie-cityscape-at-night-with-rainfall-34842426/",
    "https://videos.pexels.com/video-files/34842426/14769663_1920_1080_30fps.mp4"
  ],
  [
    "George Morina",
    "https://www.pexels.com/video/rainy-night-in-the-city-3037497/",
    "https://videos.pexels.com/video-files/3037497/3037497-hd_1920_1080_30fps.mp4"
  ],
  [
    "Marc Mueller",
    "https://www.pexels.com/video/video-of-people-having-fun-at-concert-2022396/",
    "https://videos.pexels.com/video-files/2022396/2022396-hd_1920_1080_30fps.mp4"
  ],
  [
    "MART PRODUCTION",
    "https://www.pexels.com/video/woman-dancing-at-a-party-7269159/",
    "https://videos.pexels.com/video-files/7269159/7269159-hd_1920_1080_25fps.mp4"
  ],
  [
    "Nicola Narracci",
    "https://www.pexels.com/video/futuristic-neon-tunnel-with-radiant-circles-31401976/",
    "https://videos.pexels.com/video-files/31401976/13397910_1920_1080_30fps.mp4"
  ],
  [
    "tunnel motions",
    "https://www.pexels.com/video/vibrant-neon-tunnel-with-spinning-lights-33760681/",
    "https://videos.pexels.com/video-files/33760681/14332451_2048_1080_60fps.mp4"
  ],
  [
    "Nicola Narracci",
    "https://www.pexels.com/video/neon-hexagonal-tunnel-light-animation-32491795/",
    "https://videos.pexels.com/video-files/32491795/13855267_1920_1080_30fps.mp4"
  ],
  [
    "Colors Motion Graphics",
    "https://www.pexels.com/video/colorful-shapes-flashing-and-moving-12806577/",
    "https://videos.pexels.com/video-files/12806577/12806577-hd_1920_1080_60fps.mp4"
  ],
  [
    "Boris Hamer",
    "https://www.pexels.com/video/beograd-oluja-17686937/",
    "https://videos.pexels.com/video-files/17686937/17686937-hd_1920_1080_30fps.mp4"
  ]
]

def run(cmd):
    print("RUN", " ".join(map(str,cmd)), flush=True)
    subprocess.run(cmd,check=True)
def valid(p):
    x=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width","-of","csv=p=0",str(p)],text=True,capture_output=True)
    return x.returncode==0 and x.stdout.strip().isdigit()
def download(url,p):
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(req,timeout=55) as r,open(p,"wb") as out:
                while True:
                    b=r.read(1024*1024)
                    if not b:break
                    out.write(b)
            return
        except Exception as exc:
            print("Download issue",str(exc),flush=True)
            p.unlink(missing_ok=True)
            time.sleep(attempt+1)
    raise RuntimeError("download failed "+url)
def main():
    from subprocess import run as sp
    music=ROOT/"hypnotic_rhythm_4.m4a"
    run(["gdown",AUDIO_ID,"-O",str(music)])
    if music.stat().st_size<500000:raise RuntimeError("Drive audio download too small")
    audio_dur=float(sp(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(music)],capture_output=True,text=True,check=True).stdout.strip())
    print("MUSIC seconds",audio_dur,flush=True)
    pieces=[];credits=[]
    for i,(who,source,url) in enumerate(ASSETS):
        dst=FOOTAGE/f"raw_{i:02d}.mp4"
        try:
            download(url,dst)
            if not valid(dst):raise RuntimeError("invalid MP4")
            piece=FOOTAGE/f"scene_{i:02d}.mp4"
            run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(dst),"-t","12","-vf","scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=24,format=yuv420p","-an","-c:v","libx264","-preset","ultrafast","-crf","27",str(piece)])
            if valid(piece):
                pieces.append(piece);credits.append((who,source))
                print("Stock ok",len(pieces),who,flush=True)
            dst.unlink(missing_ok=True)
        except Exception as exc:
            print("Skipping stock",url,str(exc),flush=True)
    if len(pieces)<7:raise RuntimeError(f"Insufficient stock MP4 sources: {len(pieces)}")
    with open(ROOT/"PEXELS_CREDITS.txt","w") as f:
        f.write("Stock B-roll: Pexels\n")
        for who,source in credits:f.write(who+" - "+source+"\n")
    duration=0;playlist=[]
    while duration<audio_dur+3:
        for p in pieces:
            playlist.append(f"file '{p.resolve()}'")
            duration+=float(sp(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)],capture_output=True,text=True,check=True).stdout.strip())
            if duration>=audio_dur+3:break
    (ROOT/"concat.txt").write_text("\n".join(playlist)+"\n")
    # Sound-reactive frequency bar display, over a subtle dark glass bottom band.
    # video output and real original music, without watermark
    draw="drawbox=x=0:y=615:w=iw:h=105:color=black@0.35:t=fill"
    graph="[1:a]asplit=2[aud][spec];[spec]showfreqs=s=1050x90:mode=bar:ascale=sqrt:fscale=log:colors=0x32e6ff,format=rgba,colorkey=black:0.11:0.07[bars];[0:v]"+draw+"[bg];[bg][bars]overlay=x=(W-w)/2:y=622:shortest=1[v]"
    result=ROOT/"JAN_MUSIC_HYPNOTIC_RHYTHM_4_STOCK_720p.mp4"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(ROOT/"concat.txt"),"-i",str(music),"-filter_complex",graph,"-map","[v]","-map","[aud]","-t",str(audio_dur),"-c:v","libx264","-preset","veryfast","-crf","29","-maxrate","2400k","-bufsize","4800k","-pix_fmt","yuv420p","-r","24","-c:a","aac","-b:a","192k","-movflags","+faststart",str(result)])
    print("SUCCESS",str(result),result.stat().st_size,flush=True)
if __name__=="__main__":main()

#!/usr/bin/env python3
"""JAN MUSIC: ocean stock-footage music video with bottom sound-reactive bars."""
import os, subprocess, urllib.request, time
from pathlib import Path

ROOT=Path("rendered")
ROOT.mkdir(exist_ok=True)
FOOTAGE=ROOT/"stock"
FOOTAGE.mkdir(exist_ok=True)
AUDIO_ID="1NetcojNhVJOb93plwMXS-wM8jvSOIaoa"
ASSETS=[
 ("Tom Fisk","https://www.pexels.com/video/sea-landscape-nature-beach-4380614/","https://videos.pexels.com/video-files/4380614/4380614-hd_1920_1080_30fps.mp4"),
 ("K","https://www.pexels.com/video/top-view-footage-of-waves-of-the-sea-3859452/","https://videos.pexels.com/video-files/3859452/3859452-hd_1920_1080_24fps.mp4"),
 ("Taryn Elliott","https://www.pexels.com/video/tropical-landscape-6073398/","https://videos.pexels.com/video-files/6073398/6073398-hd_1920_1080_25fps.mp4"),
 ("Taryn Elliott","https://www.pexels.com/video/aerial-footage-of-a-beach-6073392/","https://videos.pexels.com/video-files/6073392/6073392-hd_1920_1080_25fps.mp4"),
 ("Rachel Claire","https://www.pexels.com/video/sunset-over-a-tropical-beach-7666606/","https://videos.pexels.com/video-files/7666606/7666606-hd_1922_1080_30fps.mp4"),
 ("Taryn Elliott","https://www.pexels.com/video/aerial-footage-of-a-beach-6073401/","https://videos.pexels.com/video-files/6073401/6073401-hd_1920_1080_25fps.mp4"),
 ("Zlatin Georgiev","https://www.pexels.com/video/yachts-on-the-sea-7555069/","https://videos.pexels.com/video-files/7555069/7555069-hd_1920_1080_25fps.mp4"),
 ("Ahmet Kurt","https://www.pexels.com/video/aerial-view-of-a-sailboat-in-the-ocean-19528653/","https://videos.pexels.com/video-files/19528653/19528653-hd_1920_1080_60fps.mp4"),
 ("Polina","https://www.pexels.com/video/drone-footage-of-yachts-in-a-marina-7692230/","https://videos.pexels.com/video-files/7692230/7692230-hd_1920_1080_30fps.mp4"),
 ("Traveling on the Go","https://www.pexels.com/video/boats-in-a-bay-from-above-20174326/","https://videos.pexels.com/video-files/20174326/20174326-hd_1920_1080_60fps.mp4"),
 ("Macourt Media","https://www.pexels.com/video/aerial-view-of-surfers-at-iconic-australian-beach-31845093/","https://videos.pexels.com/video-files/31845093/13566722_1920_1080_30fps.mp4"),
 ("Taryn Elliott","https://www.pexels.com/video/a-person-running-at-the-beach-while-surfing-8678054/","https://videos.pexels.com/video-files/8678054/8678054-hd_1920_1080_25fps.mp4"),
 ("Sergei Starostin","https://www.pexels.com/video/stunning-coastal-surfing-at-sunrise-30137016/","https://videos.pexels.com/video-files/30137016/12923590_1920_1080_25fps.mp4"),
 ("Florian Delee","https://www.pexels.com/video/stunning-sunset-over-hossegor-beach-32562921/","https://videos.pexels.com/video-files/32562921/13885748_1920_1080_60fps.mp4"),
 ("Alex Shmakov","https://www.pexels.com/video/scenic-aerial-view-of-waves-coastline-beach-38005562/","https://videos.pexels.com/video-files/38005562/16129215_1920_1080_25fps.mp4"),
 ("Yan Krukau","https://www.pexels.com/video/aerial-video-of-a-beautiful-landscape-7154008/","https://videos.pexels.com/video-files/7154008/7154008-hd_1920_1080_25fps.mp4")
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
    music=ROOT/"ocean_air_groove_2.m4a"
    run(["gdown","--id",AUDIO_ID,"-O",str(music)])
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
            run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(dst),"-t","17","-vf","scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=24,format=yuv420p","-an","-c:v","libx264","-preset","ultrafast","-crf","27",str(piece)])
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
    result=ROOT/"JAN_MUSIC_OCEAN_AIR_GROOVE_2_STOCK_VISUALIZER_720p.mp4"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(ROOT/"concat.txt"),"-i",str(music),"-filter_complex",graph,"-map","[v]","-map","[aud]","-t",str(audio_dur),"-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","-r","24","-c:a","aac","-b:a","192k","-movflags","+faststart",str(result)])
    print("SUCCESS",str(result),result.stat().st_size,flush=True)
if __name__=="__main__":main()

#!/usr/bin/env python3
"""JAN MUSIC 4K: Stock footage, colorful bass-reactive audio player, subscribe CTA."""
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
    if music.stat().st_size < 500000: raise RuntimeError("Drive audio is missing")
    audio_dur=float(sp(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(music)],capture_output=True,text=True,check=True).stdout.strip())
    print("TRACK DURATION",audio_dur,flush=True)
    pieces=[]; credits=[]
    for i,(who,source,url) in enumerate(ASSETS):
        dst=FOOTAGE/f"raw_4k_{i:02d}.mp4"
        try:
            download(url,dst)
            if not valid(dst): raise RuntimeError("bad MP4")
            piece=FOOTAGE/f"scene_4k_{i:02d}.mp4"
            run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(dst),"-t","12",
                 "-vf","scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=24,format=yuv420p",
                 "-an","-c:v","libx264","-preset","ultrafast","-crf","25",str(piece)])
            if valid(piece):
                pieces.append(piece);credits.append((who,source))
                print("READY SCENE",len(pieces),who,flush=True)
            dst.unlink(missing_ok=True)
        except Exception as exc:
            print("SKIPPED STOCK",url,str(exc),flush=True)
    if len(pieces)<7: raise RuntimeError(f"Not enough Pexels clips: {len(pieces)}")
    (ROOT/"PEXELS_CREDITS.txt").write_text(
        "Pexels video credits - JAN MUSIC / Hypnotic Rhythm 4K\n" +
        "\n".join(who+" - "+source for who,source in credits)+"\n",encoding="utf-8")
    duration=0; playlist=[]
    while duration < audio_dur + 3:
        for p in pieces:
            playlist.append(f"file '{p.resolve()}'")
            duration+=float(sp(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)],capture_output=True,text=True,check=True).stdout.strip())
            if duration >= audio_dur+3: break
    (ROOT/"concat_4k.txt").write_text("\n".join(playlist)+"\n")
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    # Display-only audio amplification: original sound is not altered.
    bars=("[1:a]asplit=2[aud][spec];"
          "[spec]volume=9,showfreqs=s=90x174:mode=bar:ascale=log:fscale=log:"
          "colors=0x50eaff|0xaf67ff:win_size=4096,"
          "scale=1980:174:flags=neighbor,drawgrid=w=22:h=174:t=5:c=black,"
          "format=rgba,colorkey=black:0.12:0.055[bars];")
    scene=("[0:v]scale=3840:2160:flags=lanczos,"
           "eq=contrast=1.075:saturation=1.17:brightness=-0.006,"
           "format=yuv420p,"
           "drawbox=x=0:y=1755:w=iw:h=405:color=black@0.62:t=fill,"
           "drawbox=x=170:y=2093:w=3500:h=5:color=white@0.25:t=fill,"
           f"drawtext=fontfile={font}:text='JAN MUSIC':fontcolor=0x63e5ff:fontsize=69:x=170:y=1814,"
           f"drawtext=fontfile={font}:text='HYPNOTIC RHYTHM':fontcolor=white:fontsize=49:x=170:y=1910,"
           f"drawtext=fontfile={font}:text='4K MUSIC EXPERIENCE':fontcolor=white@0.67:fontsize=31:x=170:y=1985[base];")
    overlay=("[base][bars]overlay=x=1690:y=1833:shortest=1,"
             "format=yuv420p,"
             f"drawtext=fontfile={font}:text='|':fontcolor=0x53f1ff:fontsize=61:"
             f"x=170+3460*min(t/{audio_dur:.4f},1):y=2041,"
             f"drawtext=fontfile={font}:text='SUBSCRIBE  -  JAN MUSIC':"
             "fontcolor=white:fontsize=65:x=(w-text_w)/2:y=285:"
             "box=1:boxcolor=black@0.64:boxborderw=29:"
             f"enable='between(t,25,31)+between(t,105,111)+gte(t,{audio_dur-11:.3f})'[v]")
    graph=bars+scene+overlay
    result=ROOT/"JAN_MUSIC_HYPNOTIC_RHYTHM_4_4K_ENHANCED.mp4"
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(ROOT/"concat_4k.txt"),
         "-i",str(music),"-filter_complex",graph,"-map","[v]","-map","[aud]",
         "-t",str(audio_dur),"-c:v","libx264","-preset","ultrafast","-crf","25",
         "-maxrate","3500k","-bufsize","7000k","-pix_fmt","yuv420p","-r","24",
         "-c:a","aac","-b:a","224k","-movflags","+faststart",str(result)])
    print("SUCCESS",str(result),result.stat().st_size,flush=True)
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss","28","-i",str(result),"-frames:v","1",str(ROOT/"HYPNOTIC_4K_PREVIEW.jpg")])
    (ROOT/"README_4K.txt").write_text(
      f"JAN MUSIC / Hypnotic Rhythm 4K Enhanced\nDuration: {audio_dur:.2f}s\n"
      "3840x2160 H.264; audio AAC; based on 1080p stock footage upscaled to UHD (not native 4K stock).\n"
      "Music from user's JAN MUSIC library. Visual equalizer reacts to the original soundtrack.\n"
      "Subscription CTA displayed 3 times. Stock credits in PEXELS_CREDITS.txt.\n",encoding="utf-8")
if __name__=="__main__":
    main()

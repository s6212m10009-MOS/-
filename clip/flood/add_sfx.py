# ใส่เสียงเอฟเฟกต์ช่วงฮุค: ฟ้าผ่าตอนเปิด + ฝนคลอจนจบฉาก 1  -> audio/mix.wav (ต้นฉบับไม่มี SFX อยู่ที่ audio/mix_nosfx.wav)
import json, subprocess
tl = json.load(open("timeline.json")); end1 = tl["lines"][1]["start"]
f = (f"[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0,volume=0.75,afade=t=out:st=1.2:d=1.8[th];"
     f"[2:a]aresample=44100,pan=stereo|c0=c0|c1=c0,atrim=0:{end1:.2f},volume=0.28,afade=t=in:st=0:d=0.3,afade=t=out:st={end1-1.2:.2f}:d=1.2[rn];"
     f"[0:a][th][rn]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.9[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/mix_nosfx.wav", "-i", "audio/sfx/thunder.mp3", "-i", "audio/sfx/rain.mp3",
                "-filter_complex", f, "-map", "[out]", "audio/mix.wav"], check=True)
print("ok sfx until", end1)

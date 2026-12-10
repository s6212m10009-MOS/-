# เสียงเอฟเฟกต์ฝุ่น -> audio/sfx_mix.wav (ยังไม่มีเสียงพากย์)
#  - ลมแห้งพัดฝุ่นคลอทั้งคลิป: ดังในฉาก 1 (ฮุค) กับฉาก 4 (ฝุ่นค้างในแอ่ง) ฉากอื่นเบาลง
#  - ลมกระโชกฝุ่นผ่านกล้อง: ตอนเปิดคลิป และตอนเริ่มฉาก 4
# ใช้ (ในโฟลเดอร์ clip/north): python3 add_sfx.py [video.mp4]  ถ้าใส่วิดีโอ จะได้ out/<ชื่อ>_sfx.mp4 ด้วย
import json, subprocess, sys, os
tl = json.load(open("timeline.json")); T = tl["total"]
S = {l["scene"]: l for l in tl["lines"]}
s2, s4, s5 = S["s2"]["start"], S["s4"]["start"], S["s5"]["start"]
LOW, HIGH = 0.14, 0.55
# ระดับเสียงลมตามเวลา: ไล่ขึ้นลงนุ่มๆ ช่วงละ 1.2 วิ
vol = (f"{LOW}+({HIGH}-{LOW})*(clip(({s2}+0.6-t)/1.2,0,1)"
       f"+clip((t-({s4}-0.6))/1.2,0,1)*clip(({s5}+0.6-t)/1.2,0,1))")
f = (f"[0:a]aresample=44100,atrim=0:{T},asetpts=N/SR/TB,volume='{vol}':eval=frame,"
     f"afade=t=in:st=0:d=0.4,afade=t=out:st={T-1.5}:d=1.5[wind];"
     f"[1:a]aresample=44100,volume=0.8[g1];"
     f"[2:a]aresample=44100,volume=0.6,adelay={int((s4 - 0.3) * 1000)}:all=1[g2];"
     f"[wind][g1][g2]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.9:level=disabled[out]")
os.makedirs("audio", exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", "audio/sfx/dust_wind.mp3",
                "-i", "audio/sfx/dust_gust.mp3", "-i", "audio/sfx/dust_gust.mp3",
                "-filter_complex", f, "-map", "[out]", "-t", str(T), "audio/sfx_mix.wav"], check=True)
print("ok audio/sfx_mix.wav", T, "วิ")
if len(sys.argv) > 1:
    v = sys.argv[1]; out = os.path.join("out", os.path.splitext(os.path.basename(v))[0] + "_sfx.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", "audio/sfx_mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print("ok", out)

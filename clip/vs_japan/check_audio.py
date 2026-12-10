# ตรวจว่าทุกประโยคมีเสียงจริง และคลิปสุดท้ายมีเสียงตลอด
# ใช้: python check_audio.py [out/clip.mp4]
import glob, re, subprocess, sys
import sys as _s; _s.stdout.reconfigure(encoding='utf-8')
def mean_db(args):
    log = subprocess.run(["ffmpeg", *args, "-af", "volumedetect", "-vn", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    m = re.search(r"mean_volume: ([-\d.]+)", log); return float(m.group(1)) if m else -99.0
bad = []
for f in sorted(glob.glob("audio/l*.mp3")):
    v = mean_db(["-i", f]); print(f"{f}: {v:.1f} dB"); bad += [f] if v < -30 else []
if len(sys.argv) > 1:
    clip = sys.argv[1]
    T = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip]).decode())
    print(f"{clip}: ยาว {T:.2f} วิ")
    t = 1.0
    while t < T - 1:
        v = mean_db(["-ss", f"{t}", "-t", "1", "-i", clip]); print(f"  {t:5.1f}s {v:.1f} dB"); bad += [f"{clip}@{t}"] if v < -30 else []; t += 5
print("ผ่าน" if not bad else f"เงียบผิดปกติ: {bad}")

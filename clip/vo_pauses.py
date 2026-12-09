# แสดงช่วงเงียบในไฟล์เสียง เพื่อเลือกจุดตัดให้ cut_vo.py
# ใช้: python vo_pauses.py vo.wav [threshold_dB=-35] [min_sec=0.25] [from_sec] [to_sec]
import re, subprocess, sys
import sys as _s; _s.stdout.reconfigure(encoding='utf-8')
src = sys.argv[1]; th = sys.argv[2] if len(sys.argv) > 2 else "-35"; d = sys.argv[3] if len(sys.argv) > 3 else "0.25"
rng = ["-ss", sys.argv[4], "-to", sys.argv[5]] if len(sys.argv) > 5 else []
off = float(sys.argv[4]) if len(sys.argv) > 5 else 0.0
log = subprocess.run(["ffmpeg", *rng, "-i", src, "-af", f"silencedetect=n={th}dB:d={d}", "-f", "null", "-"],
                     capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
s = [float(x) + off for x in re.findall(r"silence_start: ([\d.]+)", log)]
e = [float(x) + off for x in re.findall(r"silence_end: ([\d.]+)", log)]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).decode())
print(f"ยาว {dur:.2f} วิ  เจอ {len(e)} ช่วงเงียบ")
for a, b in zip(s, e):
    print(f"  {a:6.2f}-{b:6.2f}  ({b - a:.2f})")

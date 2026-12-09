# -*- coding: utf-8 -*-
"""
แบ่งไฟล์เสียงบรรยายไฟล์เดียว (เช่นที่ดาวน์โหลดจาก Google AI Studio) ออกเป็นทีละประโยค
ตามช่วงเงียบ แล้วสร้าง audio/lXX.mp3 + timeline.json ให้ตรงกับ script
ใช้:  python split_vo.py <ไฟล์เสียง.wav> [script_news.json]
"""
import json, re, shutil, subprocess, sys
import sys as _s; _s.stdout.reconfigure(encoding='utf-8')

SRC = sys.argv[1]
SCRIPT = sys.argv[2] if len(sys.argv) > 2 else "script_news.json"
lines = json.load(open(SCRIPT, encoding="utf-8"))
n = len(lines)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode().strip())

total = dur(SRC)
log = subprocess.run(["ffmpeg", "-i", SRC, "-af", "silencedetect=n=-38dB:d=0.18", "-f", "null", "-"],
                     capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
sil = [(s, e) for s, e in zip(starts, ends)]
lead = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
tail = sil[-1][0] if sil and abs(sil[-1][1] - total) < 0.05 else total
inner = [(s, e) for s, e in sil if s > lead + 0.05 and e < tail - 0.05]
if len(inner) < n - 1:
    sys.exit(f"เจอช่วงเงียบแค่ {len(inner)} ช่วง แต่ต้องการ {n - 1} — ลองให้ AI Studio เว้นช่วงระหว่างประโยคมากขึ้น")
cuts = sorted(sorted(inner, key=lambda x: x[1] - x[0], reverse=True)[:n - 1])
bounds = [lead] + [c for s, e in cuts for c in (s, e)] + [tail]
segs = [(bounds[2 * i], bounds[2 * i + 1]) for i in range(n)]

OFFSET = 0.2
timeline = []
for i, (l, (a, b)) in enumerate(zip(lines, segs)):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                    "-ac", "1", "-ar", "44100", "-b:a", "192k", f"audio/l{i:02d}.mp3"], check=True)
    timeline.append({**l, "start": round(a - lead + OFFSET, 3), "end": round(b - lead + OFFSET, 3)})
    print(f"{i:2d} {a:6.2f}-{b:6.2f}  {l['text'].replace('|', '')}")
T = timeline[-1]["end"] + 2.0
json.dump({"total": round(T, 2), "lines": timeline}, open("timeline.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"รวม {T:.1f} วิ")

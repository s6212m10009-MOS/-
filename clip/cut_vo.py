# ตัดเสียงตามจุดที่กำหนดเอง (วิ) แล้วทำ timeline.json  ใช้: python cut_vo.py vo.wav script.json "a-b,c-d,..."
import json, subprocess, sys
import sys as _s; _s.stdout.reconfigure(encoding='utf-8')
src, script, spec = sys.argv[1], sys.argv[2], sys.argv[3]
TEMPO = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0   # เร่งเสียง (ไม่เปลี่ยนโทน)
segs = [tuple(map(float, s.split("-"))) for s in spec.split(",")]
lines = json.load(open(script, encoding="utf-8")); assert len(lines) == len(segs), (len(lines), len(segs))
GAP, t, tl = 0.14, 0.12, []
for i, (l, (a, b)) in enumerate(zip(lines, segs)):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", "atrim=start=%f:end=%f,asetpts=PTS-STARTPTS,atempo=%f,afade=t=out:st=%f:d=0.03" % (a, b, TEMPO, (b - a) / TEMPO - 0.03),
                    "-ac", "1", "-ar", "44100", "-b:a", "192k", f"audio/l{i:02d}.mp3"], check=True)
    d = (b - a) / TEMPO
    tl.append({**l, "start": round(t, 3), "end": round(t + d, 3)}); t += d + GAP
    print(f"{i:2d} {tl[-1]['start']:6.2f}-{tl[-1]['end']:6.2f} {l['text'].replace('|',' ')}")
json.dump({"total": round(t + 1.8, 2), "lines": tl}, open("timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", round(t + 1.8, 2))

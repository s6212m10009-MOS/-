# ตัดเงียบหัว-ท้ายเสียงแต่ละบรรทัด -> audio/lXX.mp3 และสร้าง timeline.json (เว้น hold ต่อท้ายตามสคริปต์)
import json, subprocess
lines = json.load(open("script.json", encoding="utf-8")); t, tl = 0.5, []
for i, l in enumerate(lines):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"audio/raw/r{i:02d}.mp3", "-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
        "-ac", "1", "-ar", "44100", "-b:a", "192k", f"audio/l{i:02d}.mp3"], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"audio/l{i:02d}.mp3"]))
    tl.append({k: v for k, v in l.items() if k != "vo"} | {"start": round(t, 3), "end": round(t + d, 3)})
    print(f"{i:2d} {t:6.2f}-{t+d:6.2f} {l['scene']}"); t += d + 0.35 + l.get("hold", 0)
json.dump({"total": round(t + 0.5, 2), "lines": tl}, open("timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", round(t + 0.5, 2))

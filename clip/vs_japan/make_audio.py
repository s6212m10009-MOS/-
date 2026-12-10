# ตัดเงียบหัวท้ายเสียงบรรยาย -> audio/lXX.mp3, สร้าง timeline.json, ดนตรีสังเคราะห์, แล้วรวมเสียงบรรยาย+SFX ประกอบการเล่า -> audio/mix.wav
import json, wave, subprocess, numpy as np
sc = json.load(open("script.json", encoding="utf-8")); SR = 44100; GAP = 0.45
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
lines, t = [], 0.5
for i, l in enumerate(sc):
    trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"audio/raw/r{i:02d}.mp3", "-af", trim, "-b:a", "160k", f"audio/l{i:02d}.mp3"], check=True)
    d = dur(f"audio/l{i:02d}.mp3"); lines.append({**{k: l[k] for k in ("scene", "text", "sfx")}, "start": round(t, 3), "end": round(t + d, 3)})
    t += d + GAP + (0.35 if i in (0, 4) else 0)   # หลังฉากยกญี่ปุ่นมาวาง เว้นให้ภาพทำงาน
T = round(t + 1.6, 2); json.dump({"total": T, "lines": lines}, open("timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# ดนตรี: pad นุ่มๆ + ชีพจรเบส (โทนสดใส สารคดี)
tt = np.arange(int(T * SR)) / SR; note = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[48, 55, 60, 64], [45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59]]   # C Am F G
out = np.zeros_like(tt); bar = 4.0
for k in range(int(T / bar) + 1):
    c = chords[k % 4]; s, e = k * bar, (k + 1) * bar + 1.0; m = (tt >= s) & (tt < e); x = tt[m] - s
    env = np.minimum(x / 1.2, 1) * np.clip((e - s - x) / 1.0, 0, 1)
    for n in c: f = note(n); out[m] += env * (np.sin(2*np.pi*f*x) + .3*np.sin(2*np.pi*2*f*x+1)) * .07
    f = note(c[0] - 12)
    for b in np.arange(0, bar, 0.5):
        mb = m & (tt >= s + b) & (tt < s + b + .45); xb = tt[mb] - s - b; out[mb] += np.sin(2*np.pi*f*xb) * np.exp(-xb * 7) * .18
out *= np.clip(np.minimum(tt / 1.0, (T - tt) / 2.0), 0, 1); out = out / np.abs(out).max() * 0.5
with wave.open("audio/music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([out, out], 1) * 32767).astype("<i2").tobytes())
# SFX แต่ละฉาก: [ชื่อ, หน่วงจากต้นฉาก(วิ), ระดับเสียง]
SFX = {"s1": [("whoosh", -0.3, .7)], "s2": [("fly", .1, .5)], "s3": [("swoosh", 0, .55)], "s4": [("stretch", .8, .55)], "s5": [("fly", .3, .65)],
       "s6": [("pop", .2, .5)], "s7": [("ruler", .3, .6)], "s8": [("waves", 0, .35)], "s9": [("waves2", 0, .3)],
       "s10": [("rise", .2, .55)], "s11": [("ding", .1, .6), ("stamp", 1.6, .6), ("stamp", 1.9, .6)]}
args = ["ffmpeg", "-v", "error", "-y", "-i", "audio/music.wav"]; filt, vo, fx = [], [], []; n = 1
for i, l in enumerate(lines):
    args += ["-i", f"audio/l{i:02d}.mp3"]; d = int(l["start"] * 1000)
    filt.append(f"[{n}:a]aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={d}|{d},volume=1.5[v{i}]"); vo.append(f"[v{i}]"); n += 1
    for j, (name, off, vol) in enumerate(SFX.get(l["scene"], [])):
        args += ["-i", f"audio/sfx/{name}.mp3"]; d = int(max(0, l["start"] + off) * 1000)
        filt.append(f"[{n}:a]aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st=3.2:d=0.8,adelay={d}|{d},volume={vol}[f{i}_{j}]"); fx.append(f"[f{i}_{j}]"); n += 1
filt.append(f"{''.join(vo)}amix=inputs={len(vo)}:normalize=0,apad[vo]")
filt.append(f"{''.join(fx)}amix=inputs={len(fx)}:normalize=0,apad[fx]")
filt.append("[0:a]volume=0.3[m];[vo]asplit[vo1][vo2];[m][vo2]sidechaincompress=threshold=0.05:ratio=4:release=400[md]")
filt.append("[md][fx][vo1]amix=inputs=3:normalize=0,alimiter=limit=0.9[out]")
args += ["-filter_complex", ";".join(filt), "-map", "[out]", "-t", str(T), "audio/mix.wav"]
subprocess.run(args, check=True); print("ok", T)

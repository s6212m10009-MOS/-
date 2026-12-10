# ดนตรีพื้นหลังแบบสงบ (pad ช้า ไม่มีจังหวะ) + เสียงบรรยายตาม timeline -> audio/mix.wav
import json, wave, subprocess, numpy as np
tl = json.load(open("timeline.json", encoding="utf-8")); T = tl["total"]; SR = 44100
t = np.arange(int(T * SR)) / SR
note = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59]]   # Am F G Em
bar = 6.0; out = np.zeros_like(t)
for k in range(int(T / bar) + 1):
    s, e = k * bar, (k + 1) * bar + 2.0; m = (t >= s) & (t < e); tt = t[m] - s
    env = np.minimum(tt / 2.5, 1) * np.clip((e - s - tt) / 2.0, 0, 1)
    for n in chords[k % 4]:
        f = note(n); out[m] += env * (np.sin(2*np.pi*f*tt) + .25*np.sin(2*np.pi*2*f*tt + 1) + .5*np.sin(2*np.pi*f*1.004*tt)) * .06
# ระฆังเบาๆ ต้นห้อง
for k in range(int(T / bar) + 1):
    i = int(k * bar * SR); n = int(4 * SR); f = note(chords[k % 4][-1] + 12)
    if i + n < len(out): tt = np.arange(n) / SR; out[i:i+n] += np.sin(2*np.pi*f*tt) * np.exp(-tt * 1.3) * .05
out *= np.clip(np.minimum(t / 2.0, (T - t) / 3.0), 0, 1); out = out / np.abs(out).max() * 0.5
with wave.open("audio/music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([out, out], 1) * 32767).astype("<i2").tobytes())
args = ["ffmpeg", "-v", "error", "-y", "-i", "audio/music.wav"]; filt, labels = [], []
for i, l in enumerate(tl["lines"]):
    args += ["-i", f"audio/l{i:02d}.mp3"]; d = int(l["start"] * 1000)
    filt.append(f"[{i+1}:a]aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={d}|{d},volume=1.5[v{i}]"); labels.append(f"[v{i}]")
filt.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad[vo]")
filt.append("[0:a]volume=0.3[m];[vo]asplit[vo1][vo2];[m][vo2]sidechaincompress=threshold=0.05:ratio=3:release=600[md]")
filt.append("[md][vo1]amix=inputs=2:normalize=0,alimiter=limit=0.9[out]")
subprocess.run(args + ["-filter_complex", ";".join(filt), "-map", "[out]", "-t", str(T), "audio/mix.wav"], check=True); print("ok", T)

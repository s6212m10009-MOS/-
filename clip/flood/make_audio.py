# ดนตรีประกอบสังเคราะห์ (pad + pulse) + รวมเสียงบรรยายตาม timeline -> audio/mix.wav
import json, wave, subprocess, numpy as np
tl = json.load(open("timeline.json", encoding="utf-8")); T = tl["total"]; SR = 44100
t = np.arange(int(T * SR)) / SR
def note(m): return 440 * 2 ** ((m - 69) / 12)
chords = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]   # D  Bm  G  A
bar = 4.0; out = np.zeros_like(t)
for k in range(int(T / bar) + 1):
    c = chords[k % 4]; s, e = k * bar, (k + 1) * bar + 1.0
    m = (t >= s) & (t < e); tt = t[m] - s
    env = np.minimum(tt / 1.2, 1) * np.clip((e - s - tt) / 1.0, 0, 1)
    for n in c:
        f = note(n)
        out[m] += env * (np.sin(2*np.pi*f*tt) + .3*np.sin(2*np.pi*2*f*tt+1) + .15*np.sin(2*np.pi*f*1.003*tt)) * .08
    # bass pulse ทุก 0.5 วิ
    f = note(c[0] - 12)
    for b in np.arange(0, bar, 0.5):
        if s + b < 10: continue   # 10 วิแรกไม่มีจังหวะ/เอฟเฟกต์
        mb = m & (t >= s + b) & (t < s + b + .45); tb = t[mb] - s - b
        out[mb] += np.sin(2*np.pi*f*tb) * np.exp(-tb * 7) * .22
# ticks hi-hat เบาๆ
rng = np.random.default_rng(1)
for b in np.arange(0.25, T, 0.5):
    if b < 10: continue
    i = int(b * SR); n = int(.04 * SR)
    if i + n < len(out): out[i:i+n] += rng.standard_normal(n) * np.exp(-np.arange(n)/SR*90) * .025
fade = np.clip(np.minimum(t / 1.0, (T - t) / 2.0), 0, 1); out *= fade
out = out / np.abs(out).max() * 0.5
st = np.stack([out, out], 1)
with wave.open("audio/music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
# รวม VO
args = ["ffmpeg", "-v", "error", "-y", "-i", "audio/music.wav"]
filt, labels = [], []
for i, l in enumerate(tl["lines"]):
    args += ["-i", f"audio/l{i:02d}.mp3"]; d = int(l["start"] * 1000)
    filt.append(f"[{i+1}:a]aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={d}|{d},volume=1.6[v{i}]"); labels.append(f"[v{i}]")
filt.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad[vo]")
filt.append("[0:a]volume=0.35[m];[vo]asplit[vo1][vo2];[m][vo2]sidechaincompress=threshold=0.05:ratio=4:release=400[md]")
filt.append("[md][vo1]amix=inputs=2:normalize=0,alimiter=limit=0.9[out]")
args += ["-filter_complex", ";".join(filt), "-map", "[out]", "-t", str(T), "audio/mix.wav"]
subprocess.run(args, check=True); print("ok", T)

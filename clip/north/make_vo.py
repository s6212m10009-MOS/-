# เสียงพากย์ ElevenLabs -> audio/lNN.mp3, จัดเวลาใหม่ใน timeline.json ตามความยาวเสียงจริง, รวมกับ SFX ฝุ่น -> audio/mix.wav
# ใช้ (ในโฟลเดอร์ clip/north): python3 make_vo.py [--regen]   (ไม่ใส่ --regen จะใช้ไฟล์เสียงเดิมถ้ามีอยู่แล้ว)
import json, os, subprocess, sys, urllib.request
VOICE = "jucSqawHKM1rUNf78oZQ"      # Duang - Deep, Engaging Storyteller (ElevenLabs, ผู้ชาย)
MODEL = "eleven_v3"
GAP, LEAD, TAIL = 0.45, 0.3, 1.6
# ความยาวขั้นต่ำต่อฉาก ให้กล้องมีเวลาเคลื่อน (ฉาก 5 กล้องบินผ่าน 5 จังหวัด)
MIN = {"s2": 5.0, "s3": 5.5, "s4": 6.0, "s5": 7.8, "s6": 5.0}
SCRIPT = [
 ("s1", "ฝุ่นกลับมาแล้ว|ภาคเหนือ", "[urgent] ฝุ่นพีเอ็มสองจุดห้า... กลับมาแล้ว! ที่ภาคเหนือ"),
 ("s2", "ดูภาพรวมทั้งประเทศ|9 จังหวัดภาคเหนือตอนบน", "[curious] ลองดูภาพรวมทั้งประเทศกันก่อน แล้วซูมไปที่... เก้าจังหวัดภาคเหนือตอนบน"),
 ("s3", "ภาคเหนือมีภูเขาล้อมรอบ|เป็นแอ่งกระทะ", "[storytelling] ภาคเหนือ มีภูเขาล้อมรอบ... เหมือนแอ่งกระทะ"),
 ("s4", "อากาศเย็นกดทับตอนกลางคืน|ฝุ่นลอยขึ้นไม่ได้|ค้างอยู่ในแอ่ง", "[serious] พอตกกลางคืน อากาศเย็นกดทับลงมา ฝุ่นลอยขึ้นไม่ได้... [concerned] เลยค้างอยู่ในแอ่ง"),
 ("s5", "ไล่ดูทีละจังหวัด|มาตรฐาน 37.5 มคก./ลบ.ม.", "[serious] ไล่ดูทีละจังหวัด... ค่ามาตรฐานอยู่ที่ สามสิบเจ็ดจุดห้า ไมโครกรัมต่อลูกบาศก์เมตร"),
 ("s6", "เช็กค่าฝุ่นในแอป Air4Thai|ค่าสูง ใส่หน้ากาก N95|งดกิจกรรมกลางแจ้ง", "[warm] ก่อนออกจากบ้าน เช็กค่าฝุ่นในแอป แอร์โฟร์ไทย ก่อนนะครับ ถ้าค่าสูง ใส่หน้ากาก เอ็นเก้าสิบห้า และงดกิจกรรมกลางแจ้ง"),
 ("s7", "แถวบ้านคุณฝุ่นสีอะไร?|คอมเมนต์บอกกัน", "[friendly] แถวบ้านคุณ ฝุ่นสีอะไร? คอมเมนต์บอกกันหน่อยครับ"),
]
os.makedirs("audio/raw", exist_ok=True)
regen = "--regen" in sys.argv
def tts(text, path):
    body = json.dumps({"text": text, "model_id": MODEL, "language_code": "th",
                       "voice_settings": {"stability": 0.0, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128", body,
                                 {"xi-api-key": "dummy", "Content-Type": "application/json"})   # คีย์จริงใส่โดยพร็อกซี
    open(path, "wb").write(urllib.request.urlopen(req, timeout=120).read())
def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
lines, t = [], LEAD
for i, (sc, text, vo) in enumerate(SCRIPT):
    raw, cut = f"audio/raw/r{i:02d}.mp3", f"audio/l{i:02d}.mp3"
    if regen or not os.path.exists(raw): tts(vo, raw); print("tts", sc)
    # ตัดความเงียบหัวท้าย
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "afade=t=in:d=0.02,areverse,afade=t=in:d=0.08,areverse", cut], check=True)
    d = dur(cut); span = max(d, MIN.get(sc, 0))
    lines.append({"scene": sc, "text": text, "vo": vo, "start": round(t, 3), "end": round(t + d, 3), "slot": round(span, 3)})
    print(f"{sc} {d:5.2f}s  start {t:5.2f}")
    t += span + GAP
total = round(t - GAP + TAIL, 2)
json.dump({"note": "เวลาตามเสียงพากย์จริง (make_vo.py)", "total": total, "lines": lines}, open("timeline.json", "w"), ensure_ascii=False, indent=1)
# ฉากถัดไปเริ่มที่ start ของมัน กล้องอ่าน st/en จาก timeline เลยขยับตามอัตโนมัติ
subprocess.run([sys.executable, "add_sfx.py"], check=True)
args = ["ffmpeg", "-v", "error", "-y", "-i", "audio/sfx_mix.wav"]; filt, lab = [], []
for i, l in enumerate(lines):
    args += ["-i", f"audio/l{i:02d}.mp3"]; ms = int(l["start"] * 1000)
    filt.append(f"[{i+1}:a]aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={ms}|{ms},volume=1.5[v{i}]"); lab.append(f"[v{i}]")
filt.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,apad[vo]")
# เพลงประกอบ (ElevenLabs Music, audio/music_raw.mp3) รวมกับ SFX แล้วหลบเสียงพากย์ด้วย sidechain
MUSIC = "audio/music_raw.mp3"; MVOL = 0.32
if os.path.exists(MUSIC):
    args += ["-i", MUSIC]; m = len(lines) + 1
    filt.append(f"[{m}:a]aresample=44100,atrim=0:{total},asetpts=N/SR/TB,volume={MVOL},afade=t=in:d=0.6,afade=t=out:st={total-2.2}:d=2.2[mus]")
    filt.append("[0:a][mus]amix=inputs=2:normalize=0[bed]")
else:
    filt.append("[0:a]anull[bed]")
filt.append("[vo]asplit[vo1][vo2];[bed][vo2]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=400[bedd]")
filt.append("[bedd][vo1]amix=inputs=2:normalize=0,alimiter=limit=0.9:level=disabled[out]")
args += ["-filter_complex", ";".join(filt), "-map", "[out]", "-t", str(total), "audio/mix.wav"]
subprocess.run(args, check=True)
print("ok total", total, "วิ -> audio/mix.wav")

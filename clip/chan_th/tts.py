# สร้างเสียงบรรยายแต่ละบรรทัดด้วย ElevenLabs -> audio/raw/rXX.mp3   ใช้: python3 tts.py [model]
import json, sys, urllib.request
VOICE = "jucSqawHKM1rUNf78oZQ"   # Duang (ภาษาไทย)
MODEL = sys.argv[1] if len(sys.argv) > 1 else "eleven_v3"
for i, l in enumerate(json.load(open("script.json", encoding="utf-8"))):
    body = json.dumps({"text": l["vo"], "model_id": MODEL, "language_code": "th",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
                                 data=body, headers={"Content-Type": "application/json", "xi-api-key": "x"})
    open(f"audio/raw/r{i:02d}.mp3", "wb").write(urllib.request.urlopen(req, timeout=120).read()); print(i, l["vo"])

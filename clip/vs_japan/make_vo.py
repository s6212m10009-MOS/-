# สร้างเสียงบรรยายด้วย ElevenLabs (เสียง Duang, eleven_v3) -> audio/raw/rXX.mp3
import json, urllib.request, sys
V = "jucSqawHKM1rUNf78oZQ"
only = set(map(int, sys.argv[1:]))
for i, l in enumerate(json.load(open("script.json", encoding="utf-8"))):
    if only and i not in only: continue
    body = json.dumps({"text": l["vo"], "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V}?output_format=mp3_44100_128", body,
                                 {"Content-Type": "application/json", "xi-api-key": "dummy"})
    open(f"audio/raw/r{i:02d}.mp3", "wb").write(urllib.request.urlopen(req, timeout=120).read()); print("vo", i)

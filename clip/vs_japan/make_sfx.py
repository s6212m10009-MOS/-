# เสียงประกอบการเล่า (ไม่มีเอฟเฟกต์สั่นภาพ) จาก ElevenLabs Sound Effects -> audio/sfx/*.mp3
import json, urllib.request
SFX = {
 "whoosh": ("cinematic whoosh transition with a soft deep boom at the end, clean, no music", 2.0),
 "swoosh": ("light airy swoosh of a map sliding across the screen", 1.2),
 "stretch": ("rubbery elastic stretching sound, cartoon, playful, short", 1.8),
 "fly":    ("object flying across the sky whoosh, rising then landing with soft thud", 2.5),
 "pop":    ("two satisfying UI pop sounds then a bright counting tick-tick-tick ending in a chime", 2.5),
 "ruler":  ("measuring tape pulled out quickly, zipping sound, then click", 1.8),
 "waves":  ("gentle ocean waves on a shore with seagulls far away", 4.0),
 "waves2": ("soft ocean shoreline waves washing in, calm", 4.0),
 "rise":   ("rising cinematic swell with a mountain wind gust, ends with a soft shimmer", 3.0),
 "ding":   ("friendly notification ding, two-tone, bright and clean", 1.0),
 "stamp":  ("soft UI click pop", 0.5),
}
for k, (p, d) in SFX.items():
    body = json.dumps({"text": p, "duration_seconds": d, "prompt_influence": 0.5}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", body, {"Content-Type": "application/json", "xi-api-key": "dummy"})
    open(f"audio/sfx/{k}.mp3", "wb").write(urllib.request.urlopen(req, timeout=120).read()); print("sfx", k)

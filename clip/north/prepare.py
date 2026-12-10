# แปลง data_north -> north/web: dem512.f32, sat.jpg, meta.json, provinces.json (เส้นขอบจังหวัดเป็นพิกัด uv 0..1 บนแผนที่)
# ใช้ (ในโฟลเดอร์ clip): python north/prepare.py
import json, math, shutil, numpy as np
m = json.load(open("data_north/meta.json"))
dem = np.load("data_north/dem.npy")
step = dem.shape[0] // 512
d = dem[::step, ::step][:512, :512].copy()
d[d < 0] = -60                       # ทะเล/ค่าว่าง ให้เป็นแอ่งตื้นเท่ากันหมด
d.astype("<f4").tofile("north/web/dem512.f32")
shutil.copy("data_north/sat.jpg", "north/web/sat.jpg")
n = 2 ** m["z"]
def uv(lon, lat):
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return [round((x - m["x0"]) / m["N"], 5), round((y - m["y0"]) / m["N"], 5)]
TH = {"Chiang Mai": "เชียงใหม่", "Chiang Rai": "เชียงราย", "Lampang": "ลำปาง", "Lamphun": "ลำพูน",
      "Mae Hong Son": "แม่ฮ่องสอน", "Nan": "น่าน", "Phayao": "พะเยา", "Phrae": "แพร่", "Uttaradit": "อุตรดิตถ์",
      "Tak": "ตาก", "Sukhothai": "สุโขทัย", "Phitsanulok": "พิษณุโลก", "Bangkok Metropolis": "กรุงเทพฯ"}
NORTH = ["Chiang Mai", "Chiang Rai", "Lampang", "Lamphun", "Mae Hong Son", "Nan", "Phayao", "Phrae", "Uttaradit"]
src = json.load(open("data_north/provinces_src.json"))
out = []
for f in src["features"]:
    name = f["properties"]["name"]; g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    rings = [[uv(*p) for p in poly[0][::2]] for poly in polys]      # วงนอกอย่างเดียว ลดจุดลงครึ่งหนึ่ง
    big = max(polys, key=lambda p: len(p[0]))[0]
    lon = sum(p[0] for p in big) / len(big); lat = sum(p[1] for p in big) / len(big)
    out.append({"en": name, "th": TH.get(name, ""), "north": name in NORTH, "rings": rings, "c": uv(lon, lat), "ll": [round(lon, 3), round(lat, 3)]})
json.dump({"meta": m, "provinces": out}, open("north/web/provinces.json", "w"), ensure_ascii=False)
json.dump(m, open("north/web/meta.json", "w"))
print("ok", len(out), "จังหวัด, ภาคเหนือตอนบน", sum(p["north"] for p in out), "| ความสูง", float(d.min()), float(d.max()), "| พื้นที่", m["S"], "กม.")
for p in out:
    if p["north"]: print(p["th"], p["c"])

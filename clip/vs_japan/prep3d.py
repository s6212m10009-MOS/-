# ข้อมูลฉาก 3 มิติ: ภาพดาวเทียมพื้นหลัง z5 (กว้าง กันขอบดำ) + DEM terrarium z5 -> web/base.jpg, web/dem.i16
# พื้นที่ z5 x 21..31, y 7..18  (= พิกัด z6 x 42..64, y 14..38; lon 56.25..180, lat ~66.5..-16.6)
import io, urllib.request, concurrent.futures as cf
import numpy as np
from PIL import Image
Z, X0, X1, Y0, Y1 = 5, 21, 31, 7, 18
NX, NY = X1 - X0 + 1, Y1 - Y0 + 1
def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "map-render-script/1.0"})
    for _ in range(4):
        try: return urllib.request.urlopen(req, timeout=30).read()
        except Exception as e: err = e
    raise err
img = Image.new("RGB", (NX * 256, NY * 256)); dem = np.zeros((NY * 256, NX * 256), np.float32)
tiles = [(x, y) for x in range(X0, X1 + 1) for y in range(Y0, Y1 + 1)]
with cf.ThreadPoolExecutor(8) as ex:
    for (x, y), d in zip(tiles, ex.map(get, [f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{Z}/{y}/{x}" for x, y in tiles])):
        img.paste(Image.open(io.BytesIO(d)).convert("RGB"), ((x - X0) * 256, (y - Y0) * 256))
    for (x, y), d in zip(tiles, ex.map(get, [f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png" for x, y in tiles])):
        a = np.asarray(Image.open(io.BytesIO(d)).convert("RGB")).astype(np.float32)
        dem[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
img.save("web/base.jpg", quality=88)
d2 = dem.reshape(NY * 128, 2, NX * 128, 2).max(axis=(1, 3))     # 1408 x 1536 (ใช้ค่าสูงสุดให้ยอดเขาไม่หาย)
np.clip(d2, 0, 9000).astype("<i2").tofile("web/dem.i16")
print("base", img.size, "dem", d2.shape, d2.max())

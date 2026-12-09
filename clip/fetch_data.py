# ดาวน์โหลด DEM (AWS Terrain Tiles, terrarium) + ภาพดาวเทียม (Esri World Imagery) รอบจุดที่กำหนด
# ใช้: python fetch_data.py data <lat> <lon> [n_tiles=4] [z_img=14]   (4 tiles ที่ z12 ≈ 37 กม.; พื้นที่ใหญ่ เช่น 12 tiles ให้ใช้ z_img=13)
import math, io, os, sys, urllib.request, concurrent.futures as cf
from PIL import Image
import numpy as np
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
LAT, LON = float(sys.argv[2]), float(sys.argv[3])
Z_DEM = 12
Z_IMG = int(sys.argv[5]) if len(sys.argv) > 5 else 14
N = int(sys.argv[4]) if len(sys.argv) > 4 else 4   # N x N tiles ที่ zoom 12
def tile(lat, lon, z):
    n = 2 ** z; x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y
cx, cy = tile(LAT, LON, Z_DEM)
x0, y0 = int(cx) - N // 2 + (1 if cx % 1 > .5 else 0), int(cy) - N // 2 + (1 if cy % 1 > .5 else 0)
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "map-render-script/1.0"})
    for _ in range(4):
        try: return urllib.request.urlopen(req, timeout=30).read()
        except Exception as e: err = e
    raise err
# DEM
dem = np.zeros((N * 256, N * 256), np.float32)
jobs = {(i, j): f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z_DEM}/{x0+i}/{y0+j}.png" for i in range(N) for j in range(N)}
with cf.ThreadPoolExecutor(8) as ex:
    for (i, j), data in zip(jobs, ex.map(get, jobs.values())):
        a = np.asarray(Image.open(io.BytesIO(data)).convert("RGB")).astype(np.float32)
        dem[j*256:(j+1)*256, i*256:(i+1)*256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
np.save(os.path.join(out, "dem.npy"), dem)
print("DEM", dem.shape, dem.min(), dem.max())
# Imagery
k = 2 ** (Z_IMG - Z_DEM); M = N * k
img = Image.new("RGB", (M * 256, M * 256))
jobs = {(i, j): f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{Z_IMG}/{y0*k+j}/{x0*k+i}" for i in range(M) for j in range(M)}
with cf.ThreadPoolExecutor(8) as ex:
    for (i, j), data in zip(jobs, ex.map(get, jobs.values())):
        img.paste(Image.open(io.BytesIO(data)).convert("RGB"), (i * 256, j * 256))
img.save(os.path.join(out, "sat.jpg"), quality=92)
# ตำแหน่งยอดเขาในภาพ (0..1)
print("summit_uv", (cx - x0) / N, (cy - y0) / N)
n = 2 ** Z_DEM
lat_t = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y0 / n))))
tile_km = 40075 * math.cos(math.radians(LAT)) / n
import json
json.dump({"lat": LAT, "lon": LON, "S": round(tile_km * N, 3), "z": Z_DEM, "x0": x0, "y0": y0, "N": N}, open(os.path.join(out, "meta.json"), "w"))
print("area_km", tile_km * N)

# ดาวน์โหลด DEM (AWS Terrain Tiles) + ภาพดาวเทียม (Esri) แบบเลือก zoom ได้ สำหรับแผนที่ระดับภาค
# ใช้: python fetch_north.py <out> <lat> <lon> <n_tiles> <z_dem> <z_img>
import math, io, os, sys, json, urllib.request, concurrent.futures as cf
from PIL import Image
import numpy as np
out, LAT, LON, N, Z_DEM, Z_IMG = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
os.makedirs(out, exist_ok=True)
def tile(lat, lon, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
cx, cy = tile(LAT, LON, Z_DEM)
x0, y0 = round(cx - N / 2), round(cy - N / 2)
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "map-render-script/1.0"})
    for _ in range(4):
        try: return urllib.request.urlopen(req, timeout=40).read()
        except Exception as e: err = e
    raise err
dem = np.zeros((N * 256, N * 256), np.float32)
jobs = {(i, j): f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z_DEM}/{x0+i}/{y0+j}.png" for i in range(N) for j in range(N)}
with cf.ThreadPoolExecutor(6) as ex:
    for (i, j), data in zip(jobs, ex.map(get, jobs.values())):
        a = np.asarray(Image.open(io.BytesIO(data)).convert("RGB")).astype(np.float32)
        dem[j*256:(j+1)*256, i*256:(i+1)*256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
np.save(os.path.join(out, "dem.npy"), dem)
k = 2 ** (Z_IMG - Z_DEM); M = N * k
img = Image.new("RGB", (M * 256, M * 256))
jobs = {(i, j): f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{Z_IMG}/{y0*k+j}/{x0*k+i}" for i in range(M) for j in range(M)}
with cf.ThreadPoolExecutor(6) as ex:
    for (i, j), data in zip(jobs, ex.map(get, jobs.values())):
        img.paste(Image.open(io.BytesIO(data)).convert("RGB"), (i * 256, j * 256))
img.save(os.path.join(out, "sat.jpg"), quality=90)
n = 2 ** Z_DEM
lon_w, lon_e = x0 / n * 360 - 180, (x0 + N) / n * 360 - 180
lat_n = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y0 / n))))
lat_s = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y0 + N) / n))))
S = 40075 * math.cos(math.radians(LAT)) / n * N
json.dump({"lat": LAT, "lon": LON, "z": Z_DEM, "x0": x0, "y0": y0, "N": N, "S": round(S, 2),
           "bbox": [lon_w, lat_s, lon_e, lat_n]}, open(os.path.join(out, "meta.json"), "w"))
print("DEM", dem.shape, float(dem.min()), float(dem.max()), "bbox", lon_w, lat_s, lon_e, lat_n, "S_km", S)

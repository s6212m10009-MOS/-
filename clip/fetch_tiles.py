# ดาวน์โหลดภาพดาวเทียม Esri World Imagery เป็นตาราง tile -> <out>/sat.jpg + meta.json
# ใช้: python fetch_tiles.py <out> <z> <x0> <y0> <N>
import io, json, os, sys, urllib.request, concurrent.futures as cf
from PIL import Image
out, z, x0, y0, N = sys.argv[1], *map(int, sys.argv[2:6]); os.makedirs(out, exist_ok=True)
def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "map-render-script/1.0"})
    for _ in range(4):
        try: return urllib.request.urlopen(r, timeout=30).read()
        except Exception as e: err = e
    raise err
img = Image.new("RGB", (N * 256, N * 256))
jobs = {(i, j): f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y0+j}/{x0+i}" for i in range(N) for j in range(N)}
with cf.ThreadPoolExecutor(8) as ex:
    for (i, j), d in zip(jobs, ex.map(get, jobs.values())): img.paste(Image.open(io.BytesIO(d)).convert("RGB"), (i * 256, j * 256))
img.save(f"{out}/sat.jpg", quality=88); json.dump({"z": z, "x0": x0, "y0": y0, "N": N}, open(f"{out}/meta.json", "w")); print("ok", img.size)

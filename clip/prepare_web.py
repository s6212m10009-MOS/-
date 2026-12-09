# แปลงข้อมูลจาก fetch_data.py ให้ renderer ใช้: data/dem.npy -> web/dem512.f32, data/sat.jpg -> web/sat.jpg, meta.json
# ใช้: python prepare_web.py
import json, shutil, numpy as np
import sys as _s; _s.stdout.reconfigure(encoding='utf-8')
dem = np.load("data/dem.npy")
step = dem.shape[0] // 512
dem[::step, ::step][:512, :512].astype("<f4").tofile("web/dem512.f32")
shutil.copy("data/sat.jpg", "web/sat.jpg")
shutil.copy("data/meta.json", "web/meta.json")
m = json.load(open("data/meta.json"))
print(f"ok  พื้นที่ {m['S']} กม.  ความสูง {dem.min():.0f}-{dem.max():.0f} ม.")

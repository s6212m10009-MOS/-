# เตรียมข้อมูล: เส้นพรมแดนไทย/ญี่ปุ่น (Natural Earth 50m) + ภาพดาวเทียม Esri z5 + ญี่ปุ่นที่ย้ายมาวางทับไทยแบบขนาดจริง
import json, math, io, urllib.request, concurrent.futures as cf
import numpy as np
from PIL import Image
g = json.load(open("data/ne50.geojson"))
def polys(iso):
    f = next(f for f in g["features"] if f["properties"]["ADM0_A3"] == iso)
    gm = f["geometry"]; P = gm["coordinates"] if gm["type"] == "MultiPolygon" else [gm["coordinates"]]
    return [p[0] for p in P]
TH, JP = polys("THA"), polys("JPN")
R = 6371.0
def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[1], a[0], b[1], b[0]))
    return 2 * R * math.asin(math.sqrt(math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
def extent(P):
    pts = [p for r in P for p in r[::2]]; best = (0, None, None)
    for i in range(len(pts)):
        for j in range(i+1, len(pts)):
            d = hav(pts[i], pts[j])
            if d > best[0]: best = (d, pts[i], pts[j])
    return best
def sph_area(P):  # km² (ตะวันออก-ตะวันตก บนทรงกลม)
    s = 0
    for r in P:
        a = 0
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            a += math.radians(x2 - x1) * (2 + math.sin(math.radians(y1)) + math.sin(math.radians(y2)))
        s += abs(a) * R * R / 2
    return s
# ไทย: เหนือสุด-ใต้สุด
th_pts = [p for r in TH for p in r]; n, s_ = max(th_pts, key=lambda p: p[1]), min(th_pts, key=lambda p: p[1])
jp_main = [r for r in JP if max(p[1] for p in r) > 30]  # 4 เกาะหลัก+ใกล้เคียง (ไม่รวมโอกินาวา)
print("TH area", sph_area(TH), "JP area", sph_area(JP))
print("TH N-S", hav(n, s_), n, s_)
print("JP extent all", extent(JP)[0], "main", extent(jp_main)[0])
# ย้ายญี่ปุ่นมาวางที่ไทย: ระยะ/ทิศจากจุดศูนย์กลางญี่ปุ่น -> วางรอบจุดศูนย์กลางไทย (azimuthal equidistant)
def center(P):
    pts = [p for r in P for p in r]; return (sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts))
def bearing(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[1], a[0], b[1], b[0])); dl = lo2 - lo1
    return math.atan2(math.sin(dl)*math.cos(la2), math.cos(la1)*math.sin(la2) - math.sin(la1)*math.cos(la2)*math.cos(dl))
def dest(a, brg, d):
    la1, lo1 = math.radians(a[1]), math.radians(a[0]); dr = d / R
    la2 = math.asin(math.sin(la1)*math.cos(dr) + math.cos(la1)*math.sin(dr)*math.cos(brg))
    lo2 = lo1 + math.atan2(math.sin(brg)*math.sin(dr)*math.cos(la1), math.cos(dr) - math.sin(la1)*math.sin(la2))
    return (math.degrees(lo2), math.degrees(la2))
cj = (137.5, 37.0)   # กลางเกาะฮนชู
ct = (100.8, 15.0)   # กลางประเทศไทย (ภาคกลาง)
JP_ON_TH = [[dest(ct, bearing(cj, p), hav(cj, p)) for p in r] for r in JP]
print("moved JP area", sph_area(JP_ON_TH))
# ภาพดาวเทียม z5: lon 84.375..151.875 (x 23..29), lat ~ -5.6..48.9 (y 11..16)
Z = 6; X0, X1, Y0, Y1 = 46, 59, 22, 33
img = Image.new("RGB", ((X1-X0+1)*256, (Y1-Y0+1)*256))
def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "map-render-script/1.0"})
    return urllib.request.urlopen(req, timeout=30).read()
jobs = {(x, y): f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{Z}/{y}/{x}" for x in range(X0, X1+1) for y in range(Y0, Y1+1)}
with cf.ThreadPoolExecutor(8) as ex:
    for (x, y), d in zip(jobs, ex.map(get, jobs.values())):
        img.paste(Image.open(io.BytesIO(d)).convert("RGB"), ((x-X0)*256, (y-Y0)*256))
img.save("web/sat.jpg", quality=90)
def uv(p):  # lon/lat -> 0..1 บนภาพ
    n = 2 ** Z; x = (p[0] + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(p[1]))) / math.pi) / 2 * n
    return [round((x - X0) / (X1-X0+1), 5), round((y - Y0) / (Y1-Y0+1), 5)]
simp = lambda r, k: r[::k] + [r[0]]
def conv(P, minpts=6): return [[uv(p) for p in simp(r, 1)] for r in P if len(r) >= minpts]
json.dump({"TH": conv(TH), "JP": conv(JP), "JP_ON_TH": conv(JP_ON_TH), "img": [img.width, img.height],
           "fuji": uv((138.7274, 35.3606)), "inthanon": uv((98.4867, 18.5886)), "tokyo": uv((139.69, 35.68)), "bkk": uv((100.50, 13.75)),
           "th_n": uv(n), "th_s": uv(s_)}, open("web/data.json", "w"))
print("img", img.size)

"""Tạo <tên>_mac_<chip>.update.json cạnh file zip (12/12/2026).
App Mac đọc file này trên bds-tools v2 để biết có bản mới: {"build","url","size","sha256"}.
Chạy: python tao_update_json.py fb_radar.py FB_Radar_mac_arm64.zip"""
import hashlib, json, os, re, sys

src, zp = sys.argv[1], sys.argv[2]
m = re.search(r'^BUILD_NO\s*=\s*"([\d.]+)"', open(src, encoding="utf-8").read(), re.M)
if not m:
    sys.exit(f"không thấy BUILD_NO trong {src}")
h = hashlib.sha256()
with open(zp, "rb") as f:
    for c in iter(lambda: f.read(1 << 20), b""):
        h.update(c)
info = {"build": m.group(1),
        "url": f"https://github.com/nguyenbinh1986/bds-tools/releases/download/v2/{os.path.basename(zp)}",
        "size": os.path.getsize(zp), "sha256": h.hexdigest()}
out = zp[:-4] + ".update.json"
json.dump(info, open(out, "w", encoding="utf-8"), indent=1)
print(out, info)

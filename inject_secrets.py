"""Ghép secret thật vào mã nguồn ngay trước khi đóng gói (chạy trên GitHub Actions).
Secret lấy từ biến môi trường, do GitHub Secrets cấp. KHÔNG in giá trị ra log.
Thiếu hoặc ghép hụt là dừng hẳn, để không bao giờ ra app hỏng.
"""
import os
import sys

FILES = {"fb_radar_plusplus.py": "PLUSPLUS", "fb_radar_plus.py": "PLUS", "fb_radar.py": "RADAR"}
loi = []

for fname, tag in FILES.items():
    s = open(fname, encoding="utf-8").read()
    vk = os.environ.get(f"LICENSE_VK_{tag}", "")
    rep = {
        "__VK_BYTES__": ",".join(str(b) for b in vk.encode()),
        "__TELE_TOKEN__": os.environ.get("TELE_TOKEN", ""),
        "__TELE_ID__": os.environ.get("TELE_ID", ""),
        "__APPS_SCRIPT_ID__": os.environ.get("APPS_SCRIPT_ID", ""),
    }
    for ph, val in rep.items():
        if ph not in s:
            loi.append(f"{fname}: không thấy chỗ trống {ph}")
            continue
        if not val:
            loi.append(f"{fname}: GitHub Secret cho {ph} đang trống")
            continue
        s = s.replace(ph, val)
    open(fname, "w", encoding="utf-8", newline="").write(s)

    con = [ph for ph in rep if ph in s]
    if con:
        loi.append(f"{fname}: ghép hụt {con}")

if loi:
    print("LỖI GHÉP SECRET:")
    for e in loi:
        print("  -", e)
    sys.exit(1)

# Kiểm tra lần cuối: file phải chạy được và khoá license phải đúng độ dài
import importlib.util  # noqa: E402

for fname, tag in FILES.items():
    spec = importlib.util.spec_from_file_location("m_" + tag, fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    if m._vk() != os.environ[f"LICENSE_VK_{tag}"]:
        sys.exit(f"{fname}: khoá license ghép vào KHÔNG khớp")
    if not m.ADMIN_TELE_TOKEN or "__" in m.ADMIN_TELE_TOKEN:
        sys.exit(f"{fname}: token Telegram chưa được ghép")

print("Đã ghép secret vào 2 file, kiểm tra khớp.")

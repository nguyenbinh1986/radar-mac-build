"""Thử TỰ CẬP NHẬT thật trên máy Mac của GitHub (12/12/2026), trước khi gửi zip cho khách:
chép app vừa build ra /tmp làm "bản cũ" → phát zip vừa build qua máy chủ web nội bộ với số bản 9999 →
gọi đúng hàm tu_cap_nhat_mac() của tool (tải, kiểm sha256, ditto, gỡ cờ cách ly, thay gói .app) →
mở bản mới 25 giây, phải chạy được. Sai bước nào là dừng build.
Chạy: python thu_tu_cap_nhat.py fb_radar.py FB_Radar FB_Radar_mac_arm64.zip"""
import hashlib, http.server, importlib.util, json, os, shutil, subprocess, sys, threading, time

src, name, zp = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
T = "/tmp/thu_cap_nhat"
shutil.rmtree(T, ignore_errors=True)
os.makedirs(os.path.join(T, "web"))
cha = os.path.join(T, "Applications")
os.makedirs(cha)
subprocess.run(["ditto", os.path.join("out", name + ".app"), os.path.join(cha, name + ".app")], check=True)
goi = os.path.join(cha, name + ".app")
exe = os.path.join(goi, "Contents", "MacOS", name)
open(os.path.join(goi, "Contents", "BAN_CU.txt"), "w").write("cu")          # dấu để biết đã thay gói

shutil.copy(zp, os.path.join(T, "web", "moi.zip"))
h = hashlib.sha256(open(zp, "rb").read()).hexdigest()
json.dump({"build": "9999.1.1.1", "url": "http://127.0.0.1:8765/moi.zip", "size": os.path.getsize(zp), "sha256": h},
          open(os.path.join(T, "web", "thu.update.json"), "w"))


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=os.path.join(T, "web"), **k)

    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8765), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
os.environ["RADAR_UPDATE_URL"] = "http://127.0.0.1:8765/thu.update.json"

sp = importlib.util.spec_from_file_location("tool", src)
M = importlib.util.module_from_spec(sp)
sp.loader.exec_module(M)
log = []
M._upd_log = lambda msg: (log.append(msg), print("  update.log:", msg))
r = M.tu_cap_nhat_mac(goi=goi, mo_lai=False)
srv.shutdown()
loi = []
if r != "ok":
    loi.append(f"tu_cap_nhat_mac trả {r!r}, không phải 'ok'")
if os.path.exists(os.path.join(goi, "Contents", "BAN_CU.txt")):
    loi.append("gói .app chưa được thay (vẫn còn dấu bản cũ)")
if not os.path.isfile(exe):
    loi.append("gói mới thiếu file chạy")
cu = [x for x in os.listdir(cha) if x.startswith(".")]
print("  thư mục app sau cập nhật:", os.listdir(cha) + cu)
xa = subprocess.run(["xattr", "-l", goi], capture_output=True, text=True).stdout
if "quarantine" in xa:
    loi.append("gói mới còn cờ cách ly com.apple.quarantine")
cs = subprocess.run(["codesign", "-v", exe], capture_output=True, text=True)
print("  codesign -v:", cs.returncode, (cs.stderr or "").strip()[:200])
if not loi:
    env = dict(os.environ, RADAR_NO_UPDATE="1")
    env.pop("RADAR_UPDATE_URL", None)
    p = subprocess.Popen([exe], stdout=open(os.path.join(T, "run.log"), "w"), stderr=subprocess.STDOUT, env=env)
    time.sleep(25)
    if p.poll() is not None:
        loi.append(f"bản mới mở lên rồi thoát (mã {p.returncode}): " + open(os.path.join(T, "run.log")).read()[-800:])
    else:
        p.kill()
        print("  ✔ bản mới (sau khi tự cập nhật) chạy được 25 giây")
    lg = open(os.path.join(T, "run.log")).read()
    if any(x in lg for x in ("Traceback", "ModuleNotFoundError", "ImportError")):
        loi.append("bản mới có lỗi khi mở: " + lg[-800:])
# lần mở sau: bản cũ cất tạm phải được xoá
os.environ["RADAR_UPDATE_URL"] = "http://127.0.0.1:1/khong_co.json"
M.tu_cap_nhat_mac(goi=goi, mo_lai=False)
if [x for x in os.listdir(cha) if x.startswith(".")]:
    loi.append("bản cũ cất tạm không được dọn ở lần mở sau")
if loi:
    print("✘ THỬ TỰ CẬP NHẬT HỎNG:")
    for x in loi:
        print("   -", x)
    sys.exit(1)
print("✔ Tự cập nhật trên Mac chạy đúng:", log[-1] if log else "")

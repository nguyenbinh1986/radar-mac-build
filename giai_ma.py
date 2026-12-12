# -*- coding: utf-8 -*-
"""Giải mã nguon.enc -> fb_radar*.py (chạy trên GitHub Actions, chìa ở secret MAC_SRC_KEY). Không in nội dung."""
import io, os, sys, zipfile
from cryptography.fernet import Fernet
k = os.environ.get("MAC_SRC_KEY", "").strip()
if not k:
    sys.exit("Thiếu secret MAC_SRC_KEY")
z = zipfile.ZipFile(io.BytesIO(Fernet(k.encode()).decrypt(open("nguon.enc", "rb").read())))
for n in z.namelist():
    open(n, "wb").write(z.read(n))
    print("đã giải mã", n, os.path.getsize(n), "byte")

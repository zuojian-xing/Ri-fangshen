import ctypes
from ctypes import wintypes
import struct, zlib, sys

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

width = user32.GetSystemMetrics(0)
height = user32.GetSystemMetrics(1)

hdc = user32.GetDC(0)
hdc_mem = gdi32.CreateCompatibleDC(hdc)
hbmp = gdi32.CreateCompatibleBitmap(hdc, width, height)
gdi32.SelectObject(hdc_mem, hbmp)
SRCCOPY = 0x00CC0020
ok = gdi32.BitBlt(hdc_mem, 0, 0, width, height, hdc, 0, 0, SRCCOPY)

class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]

bmi = BITMAPINFOHEADER()
bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
bmi.biWidth = width
bmi.biHeight = -height  # top-down
bmi.biPlanes = 1
bmi.biBitCount = 24
bmi.biCompression = 0
row_size = ((width * 3 + 3) // 4) * 4
bmi.biSizeImage = row_size * height

buf = ctypes.create_string_buffer(bmi.biSizeImage)
got = gdi32.GetDIBits(hdc_mem, hbmp, 0, height, buf, ctypes.byref(bmi), 0)

gdi32.DeleteObject(hbmp)
gdi32.DeleteDC(hdc_mem)
user32.ReleaseDC(0, hdc)

raw_data = buf.raw
rgb = bytearray()
for y in range(height):
    rgb.append(0)  # PNG filter type 0
    base = y * row_size
    row = raw_data[base:base + width * 3]
    for i in range(0, len(row), 3):
        b, g, r = row[i], row[i+1], row[i+2]
        rgb.extend((r, g, b))

def chunk(typ, data):
    return struct.pack('>I', len(data)) + typ + data + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)

png = b'\x89PNG\r\n\x1a\n'
png += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
png += chunk(b'IDAT', zlib.compress(bytes(rgb), 6))
png += chunk(b'IEND', b'')

path = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\Administrator\WorkBuddy\Claw\screenshot.png"
with open(path, 'wb') as f:
    f.write(png)

print("blt=%s got=%s size=%dx%d saved=%s" % (ok, got, width, height, path))

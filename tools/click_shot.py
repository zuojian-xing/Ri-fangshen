# -*- coding: utf-8 -*-
# 用法: python click_shot.py x y out.png  点击屏幕坐标后截图
import ctypes, time, sys, struct, zlib
from ctypes import wintypes
u = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
x=int(sys.argv[1]); y=int(sys.argv[2]); out=sys.argv[3]
u.SetCursorPos(x,y); time.sleep(0.2)
u.mouse_event(2,0,0,0,0); time.sleep(0.1); u.mouse_event(4,0,0,0,0)
time.sleep(1.0)
width = u.GetSystemMetrics(0); height = u.GetSystemMetrics(1)
hdc = u.GetDC(0); hdc_mem = gdi32.CreateCompatibleDC(hdc)
hbmp = gdi32.CreateCompatibleBitmap(hdc, width, height)
gdi32.SelectObject(hdc_mem, hbmp)
gdi32.BitBlt(hdc_mem,0,0,width,height,hdc,0,0,0x00CC0020)
class BIH(ctypes.Structure):
    _fields_=[("biSize",wintypes.DWORD),("biWidth",wintypes.LONG),("biHeight",wintypes.LONG),
        ("biPlanes",wintypes.WORD),("biBitCount",wintypes.WORD),("biCompression",wintypes.DWORD),
        ("biSizeImage",wintypes.DWORD),("biXPelsPerMeter",wintypes.LONG),("biYpelsPerMeter",wintypes.LONG),
        ("biClrUsed",wintypes.DWORD),("biClrImportant",wintypes.DWORD)]
bmi=BIH(); bmi.biSize=ctypes.sizeof(BIH); bmi.biWidth=width; bmi.biHeight=-height
bmi.biPlanes=1; bmi.biBitCount=24
row=((width*3+3)//4)*4; bmi.biSizeImage=row*height
buf=ctypes.create_string_buffer(bmi.biSizeImage)
gdi32.GetDIBits(hdc_mem,hbmp,0,height,buf,ctypes.byref(bmi),0)
gdi32.DeleteObject(hbmp); gdi32.DeleteDC(hdc_mem); u.ReleaseDC(0,hdc)
raw=buf.raw; rgb=bytearray()
for yy in range(height):
    rgb.append(0); base=yy*row; r0=raw[base:base+width*3]
    for i in range(0,len(r0),3):
        b,g,r=r0[i],r0[i+1],r0[i+2]; rgb.extend((r,g,b))
def chunk(tt,d): return struct.pack('>I',len(d))+tt+d+struct.pack('>I',zlib.crc32(tt+d)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,2,0,0,0))
png+=chunk(b'IDAT',zlib.compress(bytes(rgb),6))+chunk(b'IEND',b'')
open(out,'wb').write(png)
print("saved",out,"fg",hex(u.GetForegroundWindow()))

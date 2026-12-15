import struct, zlib, sys
src,dst,x1,y1,x2,y2,scale = sys.argv[1],sys.argv[2],*[int(a) for a in sys.argv[3:7]],int(sys.argv[7])
d=open(src,'rb').read(); pos=8; idat=b''
while pos<len(d):
    ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; c=d[pos+8:pos+8+ln]
    if typ==b'IHDR': w,h=struct.unpack('>II',c[:8])
    elif typ==b'IDAT': idat+=c
    pos+=12+ln
raw=zlib.decompress(idat); rowlen=1+w*3
def paeth(a,b,c):
    p=a+b-c; pa,pb,pc=abs(p-a),abs(p-b),abs(p-c)
    return a if pa<=pb and pa<=pc else (b if pb<=pc else c)
rows=[]; prev=bytearray(w*3); p=0
for y in range(h):
    ft=raw[p]; p+=1; line=bytearray(raw[p:p+w*3]); p+=w*3
    if ft==0: cur=line
    elif ft==1:
        cur=bytearray(line)
        for i in range(3,len(cur)): cur[i]=(cur[i]+cur[i-3])&0xff
    elif ft==2: cur=bytearray((line[i]+prev[i])&0xff for i in range(len(line)))
    elif ft==3:
        cur=bytearray(line)
        for i in range(len(cur)):
            a=cur[i-3] if i>=3 else 0; cur[i]=(cur[i]+((a+prev[i])>>1))&0xff
    else:
        cur=bytearray(line)
        for i in range(len(cur)):
            a=cur[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
            cur[i]=(cur[i]+paeth(a,b,c))&0xff
    rows.append(cur); prev=cur
cw=(x2-x1)*scale; chh=(y2-y1)*scale
out=bytearray()
for y in range(y1,y2):
    for _ in range(scale):
        out.append(0)
        for x in range(x1,x2):
            px=rows[y][x*3:x*3+3]
            for _ in range(scale): out.extend(px)
def ck(t,dd): return struct.pack('>I',len(dd))+t+dd+struct.pack('>I',zlib.crc32(t+dd)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',cw,chh,8,2,0,0,0))
png+=ck(b'IDAT',zlib.compress(bytes(out),6))+ck(b'IEND',b'')
open(dst,'wb').write(png); print('saved',dst,cw,chh)

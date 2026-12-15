import struct, zlib, sys

src = sys.argv[1]
dst = sys.argv[2]

data = open(src, 'rb').read()
assert data[:8] == b'\x89PNG\r\n\x1a\n'

pos = 8
idat = b''
width = height = 0
while pos < len(data):
    ln = struct.unpack('>I', data[pos:pos+4])[0]
    typ = data[pos+4:pos+8]
    chunk = data[pos+8:pos+8+ln]
    if typ == b'IHDR':
        width, height, bd, ct = struct.unpack('>IIBB', chunk[:10])
    elif typ == b'IDAT':
        idat += chunk
    pos += 12 + ln

raw = zlib.decompress(idat)
rowlen = 1 + width * 3
rows = []
prev = bytearray(width*3)
p = 0
for y in range(height):
    ft = raw[p]; p += 1
    line = bytearray(raw[p:p+width*3]); p += width*3
    if ft == 0:
        cur = line
    elif ft == 1:
        cur = bytearray(line)
        for i in range(3, len(cur)):
            cur[i] = (cur[i] + cur[i-3]) & 0xff
    elif ft == 2:
        cur = bytearray((line[i] + prev[i]) & 0xff for i in range(len(line)))
    elif ft == 3:
        cur = bytearray(line)
        for i in range(len(cur)):
            a = cur[i-3] if i >= 3 else 0
            cur[i] = (cur[i] + ((a + prev[i]) >> 1)) & 0xff
    elif ft == 4:
        cur = bytearray(line)
        for i in range(len(cur)):
            a = cur[i-3] if i >= 3 else 0
            b = prev[i]
            c = prev[i-3] if i >= 3 else 0
            pp = a + b - c
            pa, pb, pc = abs(pp-a), abs(pp-b), abs(pp-c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            cur[i] = (cur[i] + pr) & 0xff
    rows.append(cur)
    prev = cur

# draw grid: every 100px, red line; emphasize login area window region
for y in range(height):
    r = rows[y]
    if y % 100 == 0:
        for x in range(width):
            r[x*3] = 255; r[x*3+1] = 0; r[x*3+2] = 0
    else:
        for x in range(0, width, 100):
            for dx in range(3):
                if x+dx < width:
                    r[(x+dx)*3] = 255; r[(x+dx)*3+1] = 0; r[(x+dx)*3+2] = 0

out = bytearray()
for y in range(height):
    out.append(0)
    out.extend(rows[y])

def ch(t, d):
    return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)
png = b'\x89PNG\r\n\x1a\n'
png += ch(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
png += ch(b'IDAT', zlib.compress(bytes(out), 6))
png += ch(b'IEND', b'')
open(dst, 'wb').write(png)
print("grid saved", dst, width, height)

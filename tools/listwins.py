import ctypes

user32 = ctypes.windll.user32
WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

rows = []
def cb(hwnd, lparam):
    n = user32.GetWindowTextLengthW(hwnd)
    if n > 0:
        buf = ctypes.create_unicode_buffer(n + 1)
        user32.GetWindowTextW(hwnd, buf, n + 1)
        cls = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, cls, 256)
        vis = user32.IsWindowVisible(hwnd)
        rows.append((hwnd, buf.value, cls.value, vis))
    return True

user32.EnumWindows(WNDENUMPROC(cb), 0)
for h, t, c, v in rows:
    print("%s vis=%s cls=%-30s title=%r" % (hex(h), v, c, t))

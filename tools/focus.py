import ctypes, time

user32 = ctypes.windll.user32

# Find the Explorer / This PC window by class name CabinetWClass
found = []

WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

def callback(hwnd, lparam):
    if user32.IsWindowVisible(hwnd):
        length = user32.GetWindowTextLengthW(hwnd)
        if length > 0:
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            cls = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, cls, 256)
            title = buf.value
            classname = cls.value
            if classname == "CabinetWClass" or "此电脑" in title or "文件资源管理器" in title or "My Computer" in title:
                found.append((hwnd, title, classname))
    return True

user32.EnumWindows(WNDENUMPROC(callback), 0)

for hwnd, title, cls in found:
    print("FOUND", hex(hwnd), repr(title), cls)

if found:
    hwnd = found[-1][0]
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    user32.SetForegroundWindow(hwnd)
    user32.BringWindowToTop(hwnd)
    print("FOCUSED", hex(hwnd))
else:
    print("NO WINDOW FOUND")

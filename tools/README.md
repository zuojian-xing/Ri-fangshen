# Windows GUI 自动化小工具

一组在 Windows 上做界面操作、截图和坐标定位的 Python 小脚本。全部只用 Python 标准库（`ctypes`、`struct`、`zlib`、`zipfile` 等），不需要 pip 装任何东西，也不需要管理员权限。

共同前提：Windows + Python 3。坐标都是屏幕绝对像素值（可用 `shot.py` 截图配合 `grid.py` 网格来读坐标）。

| 脚本 | 用途 | 用法 |
| --- | --- | --- |
| `act.py` | 置前指定窗口，依次点击若干坐标，最后截图 | `python act.py <hwnd(十六进制)> x,y [x,y ...]`；不传坐标则只置前并截图 |
| `shot.py` | 全屏截图，纯 ctypes + GDI 实现 | `python shot.py [输出路径]`，默认写到工作区 `screenshot.png` |
| `click_shot.py` | 点击一个坐标后截图 | `python click_shot.py x y out.png` |
| `crop.py` | 裁剪 PNG 并整数倍放大，纯标准库实现 PNG 解码/编码 | `python crop.py src.png dst.png x1 y1 x2 y2 scale` |
| `grid.py` | 给截图叠加 100px 红色网格，方便目测坐标 | `python grid.py src.png dst.png` |
| `listwins.py` | 枚举所有窗口的句柄、标题、类名、可见性 | `python listwins.py` |
| `focus.py` | 找到资源管理器/此电脑窗口并置前 | `python focus.py` |
| `read_xlsx.py` | 直接解包 xlsx 读取单元格内容（无需 openpyxl） | `python read_xlsx.py file.xlsx`，最多打印 60 行 |

## 典型工作流

1. `python shot.py screenshot.png` 截当前屏幕
2. `python grid.py screenshot.png grid.png` 叠加网格，估出目标坐标
3. `python listwins.py` 找到目标窗口的 hwnd
4. `python act.py <hwnd> x,y x,y` 置前 + 点击 + 自动截图确认结果
5. 细节看不清就 `python crop.py screenshot.png zoom.png x1 y1 x2 y2 3` 放大局部

## 说明

- `act.py` 和 `shot.py` 的默认截图路径写死在原来的工作区目录，换机器时传输出路径或改这一行即可。
- 这些脚本最初是为某次界面自动化任务写的，留在仓库里当可复用的工具箱和云端副本；不含任何账号、密码或业务数据。

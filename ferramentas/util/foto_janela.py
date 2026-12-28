"""foto_janela.py saida.png [titulo] -> captura SÓ a janela (PrintWindow), sem foco e sem teclas/cliques."""
import sys, ctypes, ctypes.wintypes as W
from PIL import Image
u = ctypes.windll.user32; g = ctypes.windll.gdi32
tit = sys.argv[2] if len(sys.argv) > 2 else 'SEGA Binary Domain - PC'
hw = u.FindWindowW(None, tit)
if not hw:
    print('janela não encontrada'); sys.exit(1)
r = W.RECT(); u.GetClientRect(hw, ctypes.byref(r)); w, h = r.right, r.bottom
hdc = u.GetDC(hw); mdc = g.CreateCompatibleDC(hdc); bmp = g.CreateCompatibleBitmap(hdc, w, h); g.SelectObject(mdc, bmp)
ok = u.PrintWindow(hw, mdc, 3)          # PW_CLIENTONLY | PW_RENDERFULLCONTENT
class BIH(ctypes.Structure):
    _fields_ = [('biSize', W.DWORD), ('biWidth', W.LONG), ('biHeight', W.LONG), ('biPlanes', W.WORD), ('biBitCount', W.WORD),
                ('biCompression', W.DWORD), ('biSizeImage', W.DWORD), ('biXPelsPerMeter', W.LONG), ('biYPelsPerMeter', W.LONG),
                ('biClrUsed', W.DWORD), ('biClrImportant', W.DWORD)]
bi = BIH(ctypes.sizeof(BIH), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
buf = ctypes.create_string_buffer(w * h * 4)
g.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
Image.frombuffer('RGBA', (w, h), buf, 'raw', 'BGRA', 0, 1).convert('RGB').save(sys.argv[1])
g.DeleteObject(bmp); g.DeleteDC(mdc); u.ReleaseDC(hw, hdc)
print('ok', w, h, 'printwindow', ok)

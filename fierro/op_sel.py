#!/usr/bin/env python3
"""op_sel.py NUM  -> deja seleccionada en la lista superior de débitos de la OP (:7) la fila cuyo Número termina en NUM.
Imprime el texto OCR de la fila seleccionada. Sale 1 si no la encuentra."""
import subprocess, sys
from PIL import Image, ImageOps

CU = ["python3", "/home/oficina1/fierro-claude/cu.py", "-d", ":7"]
S = "/home/oficina1/fierro-claude/capturas"
Y0, Y1 = 274, 418


def cu(*a):
    subprocess.run(CU + list(a), capture_output=True, check=True)


def fila():
    import time; time.sleep(0.4)
    cu("shot", f"{S}/sel.png", "8", str(Y0), "1180", str(Y1))
    im = Image.open(f"{S}/sel.png").convert("RGB")
    ys = [y for y in range(im.height) if (lambda p: p[0] > 200 and p[1] < 130 and p[2] < 80)(im.getpixel((5, y)))]
    if not ys:
        return None
    row = im.crop((0, ys[0], im.width, ys[-1] + 1))
    row = ImageOps.invert(ImageOps.grayscale(row)).resize((row.width * 2, row.height * 2))
    row.save(f"{S}/row.png")
    return subprocess.run(["tesseract", f"{S}/row.png", "-", "--psm", "7"], capture_output=True, text=True).stdout.strip()


def main():
    num = sys.argv[1]
    cu("click", "100", "285")
    cu("key", "Home")
    prev = None; rep = 0
    for _ in range(200):
        t = fila() or ""
        if t.split(" ")[0].endswith(num):
            t2 = fila() or ""
            if t2.split(" ")[0].endswith(num):
                print(t2)
                return
        rep = rep + 1 if t == prev else 0
        if rep >= 3:
            break
        prev = t
        cu("key", "Down")
    print("NO ENCONTRADA", num, "| última:", prev)
    sys.exit(1)


main()

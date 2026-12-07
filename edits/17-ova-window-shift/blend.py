"""Blend the repaired arm area of an edited crop back into the full-resolution original.

usage: blend.py original.png crop.png edit.png out.png diag.png
The crop sits at (0, 850) in the original. Only pixels inside BOX (crop coordinates) whose
difference from the crop is significant are taken from the edit, with a feathered edge.
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

orig_p, crop_p, edit_p, out_p, diag_p = sys.argv[1:6]
OX, OY = 0, 850
BOX = (180, 200, 800, 760)  # x0, y0, x1, y1 around the removed arm, in crop coordinates

orig = Image.open(orig_p).convert("RGB")
crop = Image.open(crop_p).convert("RGB")
edit = Image.open(edit_p).convert("RGB").resize(crop.size, Image.LANCZOS)

a = np.asarray(crop, dtype=np.float32)
b = np.asarray(edit, dtype=np.float32)
diff = np.abs(a - b).mean(axis=2)
diff_img = Image.fromarray(np.clip(diff * 3, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
d = np.asarray(diff_img, dtype=np.float32)

mask = (d > 40).astype(np.uint8) * 255
box = np.zeros_like(mask)
x0, y0, x1, y1 = BOX
box[y0:y1, x0:x1] = 255
mask = np.minimum(mask, box)
m = Image.fromarray(mask).filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(14))
m = Image.fromarray(np.minimum(np.asarray(m), box))  # never leak outside the box
m = m.filter(ImageFilter.GaussianBlur(6))

patched = Image.composite(edit, crop, m)
out = orig.copy()
out.paste(patched, (OX, OY))
out.save(out_p, optimize=True)

diag = Image.merge("RGB", (m, diff_img, Image.new("L", crop.size, 0)))
diag.save(diag_p)
ys, xs = np.nonzero(np.asarray(m) > 8)
print("mask bbox (crop coords):", xs.min(), ys.min(), xs.max(), ys.max(), "coverage %.1f%%" % (100 * (np.asarray(m) > 128).mean()))

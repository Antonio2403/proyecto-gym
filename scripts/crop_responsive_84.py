# -*- coding: utf-8 -*-
"""Recorta capturas responsive 8.4 (quita el marco gris del emulador) y las reinserta."""
from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
CAP = ROOT / "docs" / "capturas_ui"
FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)

# (archivo, ancho Word en pulgadas)
SHOTS = [
    ("ui_21_responsive_pc.png", 5.8, "Figura 8.4-1. Inicio en viewport PC."),
    ("ui_22_responsive_tablet.png", 3.6, "Figura 8.4-2. Inicio en viewport tablet (menú hamburguesa)."),
    ("ui_23_responsive_movil_inicio.png", 2.6, "Figura 8.4-3. Inicio en viewport móvil."),
]


def content_bbox(im: Image.Image, bg_tol: int = 10):
    pix = im.load()
    w, h = im.size
    bg = pix[w - 5, 5]

    def is_bg(x, y):
        p = pix[x, y]
        return all(abs(p[i] - bg[i]) <= bg_tol for i in range(3))

    left = 0
    while left < w - 1 and all(is_bg(left, y) for y in range(0, h, 3)):
        left += 1
    right = w - 1
    while right > left and all(is_bg(right, y) for y in range(0, h, 3)):
        right -= 1
    top = 0
    while top < h - 1 and all(is_bg(x, top) for x in range(0, w, 3)):
        top += 1
    bottom = h - 1
    while bottom > top and all(is_bg(x, bottom) for x in range(0, w, 3)):
        bottom -= 1
    return left, top, right + 1, bottom + 1


def crop_file(name: str) -> Path:
    path = CAP / name
    im = Image.open(path).convert("RGB")
    box = content_bbox(im)
    cropped = im.crop(box)
    # respaldo una sola vez
    bak = CAP / (path.stem + "_full.png")
    if not bak.exists():
        shutil.copy2(path, bak)
    cropped.save(path, optimize=True)
    print(f"crop {name}: {im.size} -> {cropped.size}")
    return path


def set_run_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def find_heading(doc, text):
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == text:
            return i
    return None


def clear_until_next_heading(doc, start_idx, next_level_max=3):
    to_remove = []
    for i in range(start_idx + 1, len(doc.paragraphs)):
        p = doc.paragraphs[i]
        style = p.style.name if p.style else ""
        if style.startswith("Heading"):
            try:
                level = int(style.replace("Heading ", ""))
            except ValueError:
                break
            if level <= next_level_max:
                break
        to_remove.append(p)
    for p in to_remove:
        el = p._element
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)


def insert_after(paragraph, text="", size=12, bold=False, italic=False, color=None, bullet=False):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if bullet:
        try:
            np.style = "List Bullet"
        except Exception:
            pass
    if text:
        run = np.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def insert_image_after(paragraph, path: Path, width_inches: float):
    np = insert_after(paragraph, "")
    run = np.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    np.alignment = 1
    return np


def refill_84(doc_path: Path):
    doc = Document(str(doc_path))
    idx = find_heading(doc, "8.4. Pruebas responsive (móvil, tablet, PC)")
    if idx is None:
        raise SystemExit("No 8.4")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]
    cursor = insert_after(
        cursor,
        "Se ha comprobado la página de inicio en HelioHost a tres anchos: PC (~1366px), tablet (~768px) y móvil (~390px). "
        "Con Tailwind, el menú pasa a hamburguesa en pantallas pequeñas y el contenido se reorganiza sin perder usabilidad.",
    )
    for b in (
        "PC: navegación completa visible.",
        "Tablet / móvil: menú colapsado y layout en columna.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    for fname, width, cap in SHOTS:
        cursor = insert_image_after(cursor, CAP / fname, width)
        cursor = insert_after(cursor, cap, size=10, italic=True, color=GRAY)

    doc.save(str(doc_path))
    print("refilled", doc_path.name)


def main():
    for fname, _w, _c in SHOTS:
        crop_file(fname)
    try:
        refill_84(DOC)
        shutil.copy2(DOC, DOC_CU)
    except PermissionError:
        refill_84(DOC_CU)
        print("LOCKED ->", DOC_CU.name)


if __name__ == "__main__":
    main()

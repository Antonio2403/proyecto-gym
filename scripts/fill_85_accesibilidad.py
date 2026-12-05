# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path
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


def insert_image_after(paragraph, path: Path, width_inches=5.2):
    np = insert_after(paragraph, "")
    run = np.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    np.alignment = 1
    return np


def fill(doc_path: Path):
    for name in ("ui_24_a11y_botones_inicio.png", "ui_25_a11y_formulario_etiquetas.png"):
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "8.5. Accesibilidad (WCAG básica)")
    if idx is None:
        raise SystemExit("No se encuentra 8.5")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Se ha revisado la interfaz frente a criterios básicos de WCAG 2.1 (perceptible y operable). "
        "Las imágenes informativas llevan texto alternativo (alt); los botones y enlaces muestran texto visible "
        "(p. ej. «Ver planes», «Entrar»). Además: idioma de página (lang=\"es\"), etiquetas en formularios, "
        "aria-label en menú hamburguesa y cierres de modal, aria-current en la navegación activa, "
        "iconos decorativos con aria-hidden y foco visible en botones (outline naranja).",
    )
    for b in (
        "Imágenes: alt descriptivo en logo, hero y galería; vacíos solo en avatares decorativos junto al nombre.",
        "Controles: texto legible en CTAs y formularios; campos con <label>; botón «Mostrar contraseña» con etiqueta ARIA.",
        "Estructura: html lang=\"es\", landmarks (nav/section) y modales con aria-labelledby / aria-modal.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_image_after(cursor, CAP / "ui_24_a11y_botones_inicio.png")
    cursor = insert_after(
        cursor,
        "Figura 8.5-1. Botones y enlaces con texto visible en la página de inicio.",
        size=10,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, CAP / "ui_25_a11y_formulario_etiquetas.png")
    cursor = insert_after(
        cursor,
        "Figura 8.5-2. Formulario de acceso con etiquetas visibles y campos obligatorios marcados.",
        size=10,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 8.5 -> {doc_path.name}")


if __name__ == "__main__":
    try:
        fill(DOC)
        try:
            shutil.copy2(DOC, DOC_CU)
            print(f"Sync -> {DOC_CU.name}")
        except PermissionError:
            print(f"AVISO: no se pudo copiar a {DOC_CU.name}")
    except PermissionError:
        print(f"AVISO: {DOC.name} bloqueado; escribiendo en {DOC_CU.name}")
        fill(DOC_CU)

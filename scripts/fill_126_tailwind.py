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
    start_el = doc.paragraphs[start_idx]._element
    to_remove = []
    el = start_el.getnext()
    while el is not None:
        if el.tag == qn("w:p"):
            p = Paragraph(el, doc.paragraphs[start_idx]._parent)
            style = p.style.name if p.style else ""
            if style.startswith("Heading"):
                try:
                    level = int(style.replace("Heading ", ""))
                except ValueError:
                    break
                if level <= next_level_max:
                    break
            to_remove.append(el)
        elif el.tag == qn("w:tbl"):
            to_remove.append(el)
        else:
            to_remove.append(el)
        el = el.getnext()
    for node in to_remove:
        parent = node.getparent()
        if parent is not None:
            parent.remove(node)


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


def insert_image_after(paragraph, path: Path, width_inches=5.0):
    np = insert_after(paragraph, "")
    run = np.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    np.alignment = 1
    return np


def fill(doc_path: Path) -> None:
    for name in (
        "ui_21_responsive_pc.png",
        "ui_22_responsive_tablet.png",
        "ui_23_responsive_movil_inicio.png",
    ):
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "12.6. UI responsive / Tailwind build")
    if idx is None:
        raise SystemExit("No 12.6")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "La interfaz actual usa Tailwind CSS 4.3 (resources/css/tailwind.css → "
        "public/assets/css/tailwind.css). HelioHost no ejecuta Node: el CSS minificado "
        "se versiona en el repo tras npm run build:css. El responsive (§8.4) exige menú "
        "colapsable y layouts que no rompan en tablet/móvil.",
    )

    cursor = insert_after(
        cursor,
        "INC-06 — Build Tailwind en hosting sin Node y menú responsive",
        size=12,
        bold=True,
    )
    for b in (
        "Fecha / fase: migración de estilos a Tailwind y pruebas responsive en HelioHost.",
        "Síntoma / problema: (1) si solo se subían clases nuevas en vistas PHP sin recompilar, "
        "en producción faltaban estilos (Tailwind no genera CSS en runtime); (2) en anchos "
        "tablet/móvil el menú debía pasar a hamburguesa — fallos de colapso o solapamiento "
        "de enlaces (Issue #9).",
        "Impacto: medio — demo pública con UI rota o navegación ilegible en móvil.",
        "Causa: el pipeline de Tailwind es de build-time (npm run build:css). HelioHost no "
        "tiene npm. El navbar usa collapse + aria (Tailwind UI / gp-nav) y breakpoints lg:.",
        "Solución: compilar en local (o CI) y commitear public/assets/css/tailwind.css; "
        "ajustar navbar-toggler / collapse para tablet-móvil; verificar PC (~1366), tablet "
        "(~768) y móvil (~390) como en §8.4.",
        "Evidencia: package.json (build:css); README; capturas responsive; Issue #9 (§8.8).",
        "Prevención: tras cambiar clases Tailwind, siempre rebuild antes de desplegar; checklist "
        "visual en tres anchos.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(
        cursor,
        "Aprendizaje: Tailwind en PHP compartido exige disciplina de build. Versionar el CSS "
        "compilado desacopla el hosting del toolchain Node.",
        size=11,
        italic=True,
        color=GRAY,
    )

    figs = [
        ("ui_21_responsive_pc.png", "Figura 12.6-1. Inicio en viewport PC (navegación completa)."),
        ("ui_22_responsive_tablet.png", "Figura 12.6-2. Tablet: menú hamburguesa."),
        ("ui_23_responsive_movil_inicio.png", "Figura 12.6-3. Móvil: layout en columna."),
    ]
    for fname, cap in figs:
        cursor = insert_image_after(cursor, CAP / fname)
        cursor = insert_after(cursor, cap, size=10, italic=True, color=GRAY)

    doc.save(str(doc_path))
    print(f"OK 12.6 -> {doc_path.name}")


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

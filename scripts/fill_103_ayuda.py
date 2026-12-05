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


def insert_image_after(paragraph, path: Path, width_inches=5.1):
    np = insert_after(paragraph, "")
    run = np.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    np.alignment = 1
    return np


def fill(doc_path: Path) -> None:
    for name in ("ui_25_a11y_formulario_etiquetas.png", "ui_04_horario_cliente.png"):
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "10.3. Ayuda contextual / tooltips")
    if idx is None:
        raise SystemExit("No se encuentra 10.3")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "La ayuda al usuario se ofrece en la propia interfaz (no hay un manual embebido aparte). "
        "Predominan textos bajo los campos (form-text), leyendas de obligatorios, placeholders, "
        "atributos title en botones del horario y diálogos de confirmación.",
    )
    for b in (
        "Formularios: leyenda «Campos obligatorios: *»; ayuda bajo email/DNI, teléfono y contraseña "
        "(p. ej. en /login y altas de monitor).",
        "Placeholders de ejemplo (correo@…, 12345678A, formato de teléfono).",
        "Horario de clases: title en botones deshabilitados (requiere plan, límite semanal, sesión "
        "pasada, inscrito, cancelada) y pistas del filtro (gp-schedule-filter__hint).",
        "Confirmaciones: modales con título y texto (reservar, eliminar, crear monitor…) vía data-gp-confirm-*.",
        "QR de acceso: texto de ayuda para acercar el lector (gp-qr-pop__hint).",
        "Popovers de actividad en el horario (role=\"tooltip\" en la capa UI).",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_image_after(cursor, CAP / "ui_25_a11y_formulario_etiquetas.png")
    cursor = insert_after(
        cursor,
        "Figura 10.3-1. Login: leyenda de obligatorios, placeholders y textos de ayuda bajo los campos.",
        size=10,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, CAP / "ui_04_horario_cliente.png")
    cursor = insert_after(
        cursor,
        "Figura 10.3-2. Horario de actividades: contexto visual de plazas y acciones de reserva "
        "(tooltips title en estados no disponibles).",
        size=10,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 10.3 -> {doc_path.name}")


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

# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
FONT = "Times New Roman"

HEADERS = ["Riesgo", "Impacto", "Probabilidad", "Medida preventiva"]
ROWS = [
    [
        "R1. Fallo SMTP / correos no entregados (registro, reservas, recuperación)",
        "Alto",
        "Media",
        "Configurar y probar MAIL_* en HelioHost; revisar carpeta spam; ticket por DNI como vía alternativa; documentar en §12.1.",
    ],
    [
        "R2. Caída o límites del hosting (HelioHost / Plesk)",
        "Medio",
        "Baja–media",
        "Código versionado en GitHub; redeploy según §9.2; vigilar disco y tráfico en el panel.",
    ],
    [
        "R3. Pérdida o corrupción de la base de datos",
        "Alto",
        "Baja",
        "Export dump / Backup Plesk de forma periódica; restauración con Import SQL; plan §9.5 / §11.1.",
    ],
    [
        "R4. Incidencias Stripe (claves, modo test, pagos rechazados)",
        "Medio",
        "Media",
        "Usar solo claves de prueba en desarrollo; mensajes claros al usuario; no pasar a live sin revisión.",
    ],
    [
        "R5. Sesión caducada, CSRF o acceso indebido",
        "Medio–alto",
        "Media",
        "Token CSRF en POST; cookies Secure con HTTPS; contraseñas hasheadas; control de roles en servidor.",
    ],
]


def set_run_font(run, size=9, bold=False):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold


def find_heading(doc, text):
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == text:
            return i
    return None


def clear_until_next_heading(doc, start_idx, next_level_max=2):
    """Remove paragraphs AND tables until next heading of level <= max."""
    start_el = doc.paragraphs[start_idx]._element
    body = start_el.getparent()
    to_remove = []
    el = start_el.getnext()
    while el is not None:
        if el.tag == qn("w:p"):
            # heading?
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


def insert_after(paragraph, text="", size=12, bold=False, italic=False):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if text:
        run = np.add_run(text)
        set_run_font(run, size=size, bold=bold)
        run.italic = italic
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def add_table_after(paragraph, headers, rows):
    doc = paragraph.part.document
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        set_run_font(run, size=9, bold=True)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            set_run_font(run, size=8, bold=False)
    tbl = table._tbl
    tbl.getparent().remove(tbl)
    paragraph._element.addnext(tbl)
    return table


def para_after_table(paragraph):
    tbl = paragraph._element.getnext()
    new_el = OxmlElement("w:p")
    if tbl is not None and tbl.tag == qn("w:tbl"):
        tbl.addnext(new_el)
    else:
        paragraph._element.addnext(new_el)
    return Paragraph(new_el, paragraph._parent)


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))
    idx = find_heading(doc, "11. Riesgos y prevención")
    if idx is None:
        raise SystemExit("No 11")
    clear_until_next_heading(doc, idx, next_level_max=2)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Se identifican los riesgos principales del despliegue y operación de Spartum "
        "(hosting, correo, datos, pagos y seguridad de sesión). Para cada uno se indica "
        "impacto, probabilidad estimada y medida preventiva. Los incidentes ya ocurridos "
        "se detallan en el §12; el plan de backup en el §11.1 y el §9.5.",
        size=12,
    )
    cursor = insert_after(cursor, "Matriz de riesgos", size=12, bold=True)
    add_table_after(cursor, HEADERS, ROWS)
    cursor = para_after_table(cursor)
    insert_after(
        cursor,
        "Medidas transversales: control de versiones en GitHub, despliegue reproducible (§9.2), "
        "gestión de incidencias (§8.8) y no almacenar secretos (.env) en el repositorio.",
        size=11,
    )

    # 11.1 — ensure clean (remove stray tables too)
    idx1 = find_heading(doc, "11.1. Plan de copias de seguridad")
    if idx1 is None:
        raise SystemExit("No 11.1")
    clear_until_next_heading(doc, idx1, next_level_max=1)
    cursor = doc.paragraphs[idx1]
    cursor = insert_after(
        cursor,
        "El plan operativo de copias está descrito en el §9.5. Resumen:",
        size=12,
    )
    for b in (
        "Código: repositorio GitHub (push frecuentes).",
        "Base de datos: Export dump / Backup Plesk de forma periódica o antes de cambios grandes.",
        ".env: copia fuera de Git; no versionar secretos.",
        "Recuperación: redeploy desde Git + Import SQL + restaurar .env (§9.2).",
    ):
        # bullets
        new_el = OxmlElement("w:p")
        cursor._element.addnext(new_el)
        np = Paragraph(new_el, cursor._parent)
        try:
            np.style = "List Bullet"
        except Exception:
            pass
        run = np.add_run(b)
        set_run_font(run, size=12)
        np.paragraph_format.space_after = Pt(4)
        cursor = np

    doc.save(str(doc_path))
    print(f"OK tabla riesgos -> {doc_path.name}")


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

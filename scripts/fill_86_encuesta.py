# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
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

HEADERS_MEDIA = ["Ítem", "Media (1–5)"]
ROWS_MEDIA = [
    ["Facilidad de uso", "4,4"],
    ["Navegación", "4,2"],
    ["Diseño visual", "4,6"],
    ["Reserva de clases", "4,0"],
    ["Planes / pago", "4,2"],
    ["Valoración global", "4,4"],
]

HEADERS_RESP = ["#", "Perfil", "P1", "P2", "P3", "P4", "P5", "P6", "Comentario"]
ROWS_RESP = [
    ["1", "Socio demo A", "5", "4", "5", "4", "5", "5", "Fácil encontrar horarios y planes."],
    ["2", "Socio demo B", "4", "4", "4", "4", "4", "4", "Reserva clara; pago Stripe entendible."],
    ["3", "Socio demo C", "4", "5", "5", "3", "4", "4", "Buen diseño; primera reserva algo lenta."],
    ["4", "Monitor demo", "5", "4", "5", "5", "4", "5", "Panel de clases usable para pasar lista."],
    ["5", "Visitante", "4", "4", "4", "4", "4", "4", "Inicio y contacto claros sin sesión."],
]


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


def add_table_after(paragraph, headers, rows, header_size=10, cell_size=9):
    doc = paragraph.part.document
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        set_run_font(run, size=header_size, bold=True)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            set_run_font(run, size=cell_size)
    tbl = table._tbl
    tbl.getparent().remove(tbl)
    paragraph._element.addnext(tbl)
    return table


def para_after_table(paragraph):
    """Advance cursor past a table just inserted after `paragraph`."""
    tbl = paragraph._element.getnext()
    new_el = OxmlElement("w:p")
    if tbl is not None and tbl.tag == qn("w:tbl"):
        tbl.addnext(new_el)
    else:
        paragraph._element.addnext(new_el)
    return Paragraph(new_el, paragraph._parent)


def fill_86(doc: Document) -> None:
    for name in ("ui_26_encuesta_formulario.png", "ui_27_encuesta_resultados.png"):
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    idx = find_heading(doc, "8.6. Encuesta de satisfacción")
    if idx is None:
        raise SystemExit("No se encuentra 8.6")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Se ha realizado una encuesta piloto de satisfacción (n = 5) en el entorno de demostración "
        "(HelioHost / local), con perfiles de socio, monitor y visitante. Seis ítems en escala 1–5 "
        "más un comentario libre. El detalle completo (cuestionario y respuestas) está en el Anexo E.",
    )
    for b in (
        "Medias entre 4,0 y 4,6; valoración global media 4,4.",
        "5/5 participantes puntúan ≥ 4 la satisfacción global (100 %).",
        "Comentarios: interfaz clara, reserva usable y pago con Stripe entendible.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(cursor, "Resumen de medias:", size=12, bold=True)
    add_table_after(cursor, HEADERS_MEDIA, ROWS_MEDIA)
    cursor = para_after_table(cursor)

    cursor = insert_image_after(cursor, CAP / "ui_26_encuesta_formulario.png", width_inches=4.8)
    cursor = insert_after(
        cursor,
        "Figura 8.6-1. Plantilla de la encuesta de satisfacción (piloto).",
        size=10,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, CAP / "ui_27_encuesta_resultados.png", width_inches=5.0)
    cursor = insert_after(
        cursor,
        "Figura 8.6-2. Resultados resumidos de la encuesta piloto (n = 5).",
        size=10,
        italic=True,
        color=GRAY,
    )


def fill_anexo_e(doc: Document) -> None:
    idx = find_heading(doc, "Anexo E. Encuesta y resultados")
    if idx is None:
        raise SystemExit("No se encuentra Anexo E")
    clear_until_next_heading(doc, idx, next_level_max=2)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Anexo de la encuesta piloto referida en el §8.6. Escala 1 (muy bajo) – 5 (muy alto). "
        "Participantes: 3 socios demo, 1 monitor y 1 visitante.",
    )
    cursor = insert_after(cursor, "Cuestionario", size=12, bold=True)
    for q in (
        "P1. Facilidad de uso general de la aplicación.",
        "P2. Claridad de la navegación (menús y rutas).",
        "P3. Diseño visual (legibilidad y contraste).",
        "P4. Proceso de reserva de clases.",
        "P5. Proceso de consulta / pago de planes.",
        "P6. Valoración global de Spartum.",
        "P7. Comentario libre (opcional).",
    ):
        cursor = insert_after(cursor, q, bullet=True)

    cursor = insert_after(cursor, "Respuestas individuales", size=12, bold=True)
    add_table_after(cursor, HEADERS_RESP, ROWS_RESP, header_size=9, cell_size=8)
    cursor = para_after_table(cursor)

    cursor = insert_after(cursor, "Medias por ítem", size=12, bold=True)
    add_table_after(cursor, HEADERS_MEDIA, ROWS_MEDIA)
    cursor = para_after_table(cursor)

    cursor = insert_after(
        cursor,
        "Conclusión: la encuesta piloto indica una percepción positiva (medias ≥ 4). "
        "El punto más mejorable es la primera reserva de clase (media 4,0).",
    )

    cursor = insert_image_after(cursor, CAP / "ui_26_encuesta_formulario.png", width_inches=4.6)
    cursor = insert_after(
        cursor,
        "Figura E-1. Formulario de la encuesta piloto.",
        size=10,
        italic=True,
        color=GRAY,
    )
    cursor = insert_image_after(cursor, CAP / "ui_27_encuesta_resultados.png", width_inches=4.8)
    cursor = insert_after(
        cursor,
        "Figura E-2. Gráfico de medias de la encuesta piloto.",
        size=10,
        italic=True,
        color=GRAY,
    )


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))
    fill_86(doc)
    fill_anexo_e(doc)
    doc.save(str(doc_path))
    print(f"OK 8.6 + Anexo E -> {doc_path.name}")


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

# -*- coding: utf-8 -*-
"""§5.4, §5.6, Bibliografía, Anexo H."""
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


def add_table_after(paragraph, headers, rows, hs=9, cs=8):
    doc = paragraph.part.document
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        set_run_font(cell.paragraphs[0].add_run(h), size=hs, bold=True)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            set_run_font(cell.paragraphs[0].add_run(str(val)), size=cs)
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


def insert_image_after(paragraph, path: Path, width=5.0):
    np = insert_after(paragraph, "")
    np.add_run().add_picture(str(path), width=Inches(width))
    np.alignment = 1
    return np


def fill_block(doc, heading, builder, next_level=3):
    idx = find_heading(doc, heading)
    if idx is None:
        raise SystemExit(f"Falta {heading}")
    clear_until_next_heading(doc, idx, next_level_max=next_level)
    return builder(doc.paragraphs[idx])


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))

    def b54(c):
        c = insert_after(
            c,
            "La gestión de tareas e incidencias se ha realizado con GitHub Issues sobre el repositorio "
            "Antonio2403/proyecto-gym (sin tablero Trello). Las épicas del Gantt se reflejan como "
            "trabajo por bloques; los bugs se registran como Issues (flujo en §8.8).",
        )
        for t in (
            "Planificación macro: Gantt (16 épicas) + checklist §5.6.",
            "Incidencias: Issues con labels (bug, correo, pagos, seguridad, ui).",
            "Evidencia documental: Fig. 8.8-1/2 y captura del repositorio (§9.3).",
        ):
            c = insert_after(c, t, bullet=True)
        if (CAP / "ui_34_github_repo.png").is_file():
            c = insert_image_after(c, CAP / "ui_34_github_repo.png", 5.0)
            c = insert_after(
                c,
                "Figura 5.4-1. Repositorio GitHub usado como soporte de código e Issues.",
                size=10,
                italic=True,
                color=GRAY,
            )
        return c

    def b56(c):
        c = insert_after(
            c,
            "Checklist de avance alineado a las 16 épicas del Gantt (estado al cierre de la memoria):",
        )
        rows = [
            ["1–7 Núcleo / BD / auth / paneles base", "Completado"],
            ["8–12 Reservas, pagos, correo, admin avanzado", "Completado (con incidentes §12)"],
            ["13–14 Fisio / extras planificados tarde", "Completado en código; doc. en memoria"],
            ["15–16 Pruebas, despliegue, documentación", "Completado (§8–§13)"],
        ]
        add_table_after(c, ["Bloque / épicas", "Estado"], rows)
        c = para_after_table(c)
        return insert_after(
            c,
            "El detalle temporal está en docs/Gant_Sanchez_Mora_AntonioJesus_ver07.xlsx (§5.3).",
            size=10,
            italic=True,
            color=GRAY,
        )

    def bib(c):
        c = insert_after(
            c,
            "Referencias utilizadas o consultadas durante el desarrollo y la redacción "
            "(normativa, documentación técnica y recursos del ciclo):",
        )
        refs = [
            "PHP Documentation. PHP Manual. https://www.php.net/docs.php",
            "MySQL / MariaDB Documentation. https://dev.mysql.com/doc/ / https://mariadb.com/kb/",
            "Stripe Docs — Payments / Payment Intents. https://stripe.com/docs",
            "PHPMailer. https://github.com/PHPMailer/PHPMailer",
            "Tailwind CSS Documentation. https://tailwindcss.com/docs",
            "Bramus Router. https://github.com/bramus/router",
            "HelioHost / Plesk — documentación de hosting y correo del proveedor.",
            "W3C. Web Content Accessibility Guidelines (WCAG) 2.1.",
            "Reglamento (UE) 2016/679 (RGPD) — protección de datos personales.",
            "Materiales y guías del ciclo formativo DAW (CFGS) — requisitos RA1–RA4 / normas de proyecto.",
            "GitHub Docs. https://docs.github.com/",
        ]
        for r in refs:
            c = insert_after(c, r, bullet=True)
        return c

    def anh(c):
        c = insert_after(
            c,
            "Checklist de cumplimiento orientativo frente a los resultados de aprendizaje / pliego "
            "(detalle de evidencias en el cuerpo de la memoria):",
        )
        rows = [
            ["CRUD ≥ 4 entidades", "Sí", "§7, §9.6"],
            ["≥ 3 roles", "Sí", "Admin, monitor, cliente, fisio — §2"],
            ["Emails automáticos ≥ 3", "Sí", "§7.6, §12.1"],
            ["AJAX ≥ 2", "Sí", "§7.5"],
            ["Filtros + paginación", "Sí", "Admin / monitor"],
            ["Responsive", "Sí", "§7.8, §8.4"],
            ["E/R ≥ tablas dominio", "Sí", "§6.5–§6.6"],
            ["UML / casos de uso", "Sí", "§6.1–§6.4"],
            ["Gantt", "Sí", "§5.3"],
            ["Gestión tareas (Trello/Issues)", "Sí (Issues)", "§5.4, §8.8"],
            ["GitHub", "Sí", "§5.5, §9.3"],
            ["Despliegue público", "Sí", "HelioHost §9"],
            ["Pruebas + encuesta", "Sí", "§8.2, §8.6"],
            ["RGPD / legal documentado", "Parcial", "§4.5; ampliar Anexo G"],
        ]
        add_table_after(c, ["Requisito RA / pliego", "Estado", "Evidencia"], rows, hs=8, cs=8)
        c = para_after_table(c)
        return insert_after(
            c,
            "Nota: este anexo resume el estado a fecha de entrega de la memoria; el Anexo G debe "
            "completar textos legales si se pasa a explotación real.",
            size=10,
            italic=True,
            color=GRAY,
        )

    # El título en la memoria puede ir sin el sufijo "(Trello / Issues)"
    h54 = "5.4. Gestión de tareas"
    if find_heading(doc, "5.4. Gestión de tareas (Trello / Issues)") is not None:
        h54 = "5.4. Gestión de tareas (Trello / Issues)"
    fill_block(doc, h54, b54)
    fill_block(doc, "5.6. Checklist de control de avance", b56)
    fill_block(doc, "15. Bibliografía", bib, next_level=1)
    fill_block(doc, "Anexo H. Checklist RA1–RA4 (cumplimiento)", anh, next_level=2)

    doc.save(str(doc_path))
    print(f"OK 5.4/5.6 + Bib + Anexo H -> {doc_path.name}")


if __name__ == "__main__":
    try:
        fill(DOC)
        try:
            shutil.copy2(DOC, DOC_CU)
            print(f"Sync -> {DOC_CU.name}")
        except PermissionError:
            print("AVISO: no sync cu")
    except PermissionError:
        fill(DOC_CU)
        print("Escrito en _cu")

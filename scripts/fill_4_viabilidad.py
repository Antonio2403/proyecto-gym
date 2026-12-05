# -*- coding: utf-8 -*-
"""§4 Estudio de viabilidad."""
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


def fill_block(doc, heading, texts, next_level=3, table=None):
    idx = find_heading(doc, heading)
    if idx is None:
        raise SystemExit(f"Falta {heading}")
    clear_until_next_heading(doc, idx, next_level_max=next_level)
    cursor = doc.paragraphs[idx]
    for t in texts:
        if isinstance(t, dict):
            cursor = insert_after(cursor, **t)
        else:
            cursor = insert_after(cursor, t)
    if table:
        headers, rows = table
        add_table_after(cursor, headers, rows)
        cursor = para_after_table(cursor)
    return cursor


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))

    fill_block(doc, "4.1. Viabilidad técnica", [
        "Técnicamente viable: PHP 8.1+, MySQL, Apache y el stack Composer ya conocidos en DAW. "
        "HelioHost ofrece PHP 8.1.27, Git, Composer y BD MariaDB. La app es multi-dispositivo "
        "(responsive). Stripe y SMTP son servicios externos con APIs documentadas. Riesgo técnico "
        "principal: configuración de correo y rewrite (§12), mitigado y documentado.",
    ])

    fill_block(
        doc,
        "4.2. Viabilidad económica (tabla de costes)",
        [
            "Costes orientativos del entorno académico / demo (sin IVA ni cuotas Stripe live):",
        ],
        table=(
            ["Concepto", "Proveedor", "Coste orientativo"],
            [
                ["Hosting + correo", "HelioHost", "~5 € pago único (plan usado)"],
                ["Dominio", "Subdominio *.helioho.st", "Incluido en hosting"],
                ["Stripe", "Modo test", "0 € (sin cobros reales)"],
                ["Desarrollo", "Alumno DAW", "Tiempo de proyecto (no monetizado)"],
                ["GitHub", "Repo público/privado alumno", "0 € en plan free"],
            ],
        ),
    )
    # note after table - need reopen cursor: find heading and walk - simpler append via fill note
    idx = find_heading(doc, "4.2. Viabilidad económica (tabla de costes)")
    # find last para before 4.3
    # insert note by filling lightly - get paragraph after table by scanning
    p = doc.paragraphs[idx]
    # after clear+fill, last content is empty para after table; find 4.3 and insert before
    i43 = find_heading(doc, "4.3. Comparativa de al menos 2 proveedores de hosting")
    cursor = doc.paragraphs[i43 - 1] if i43 else p
    insert_after(
        cursor,
        "Conclusión económica: el coste de puesta en marcha es muy bajo para un TFG; "
        "en producción real habría que sumar dominio propio, Stripe live (comisiones) y posibles planes HelioHost superiores.",
        size=11,
        italic=True,
        color=GRAY,
    )

    fill_block(
        doc,
        "4.3. Comparativa de al menos 2 proveedores de hosting",
        ["Comparación resumida para alojar Spartum:"],
        table=(
            ["Criterio", "HelioHost", "Hosting compartido comercial (p. ej. SiteGround / similar)"],
            [
                ["Precio entrada", "Muy bajo / pago único reducido", "Cuota mensual/anual más alta"],
                ["PHP / MySQL", "Sí (8.1 en el proyecto)", "Sí, habitual"],
                ["Correo", "Incluido (requiere ajuste SMTP)", "Suele incluir buzones"],
                ["Panel", "Plesk", "cPanel / panel propio"],
                ["Ajuste a DAW", "Usado y documentado en §9/§12", "Válido, pero no era el entorno del proyecto"],
            ],
        ),
    )
    i44 = find_heading(doc, "4.4. Financiación / ayudas posibles")
    insert_after(
        doc.paragraphs[i44 - 1],
        "Se eligió HelioHost por coste, PHP adecuado y experiencia real de despliegue en el ciclo.",
        size=11,
        italic=True,
        color=GRAY,
    )

    fill_block(doc, "4.4. Financiación / ayudas posibles", [
        "Posibles vías (orientativas, sin tramitar en el proyecto):",
        {"text": "Recursos propios del promotor / alumno (caso actual).", "bullet": True},
        {"text": "Ayudas autonómicas o locales a emprendedores digitales / pymes (Andalucía) si se profesionalizara el negocio.", "bullet": True},
        {"text": "Programas de digitalización de autónomos (cuando existan convocatorias vigentes).", "bullet": True},
        "Para el TFG no se ha solicitado financiación externa: el coste de hosting es asumible.",
    ])

    fill_block(doc, "4.5. Viabilidad legal (RGPD, WCAG 2.1, PRL)", [
        "Legalmente viable con las cautelas habituales:",
        {"text": "RGPD: se tratan datos de socios (email, DNI, teléfono); hace falta política de privacidad, base jurídica y medidas técnicas (hashes, .env fuera de Git) — detalle en Anexo G.", "bullet": True},
        {"text": "Cookies: aviso/aceptación implementado en la web pública.", "bullet": True},
        {"text": "WCAG 2.1: revisión básica hecha (§8.5); no es certificación formal.", "bullet": True},
        {"text": "PRL: riesgo de oficina/desarrollo estándar (ergonomía, pantallas); sin maquinaria industrial.", "bullet": True},
    ])

    fill_block(doc, "4.6. Viabilidad operativa", [
        "Operativamente viable para un centro pequeño: roles claros, datos demo y manuales (§10). "
        "Requiere una persona admin para altas/planes y monitores formados en el panel. "
        "Backups y SMTP deben mantenerse (§9.5, §12.1). Escala limitada frente a una cadena, "
        "pero suficiente para el alcance del proyecto.",
    ])

    fill_block(doc, "4.7. Tendencias tecnológicas", [
        "El sector fitness empuja hacia apps de reservas, pagos online, clases colectivas y "
        "seguimiento del socio. Las smart gym y el uso de web responsive/PWA son tendencias "
        "claras. Spartum se alinea con reserva + pago + roles en web; líneas futuras (§13.3) "
        "incluyen live payments, exports y posible PWA.",
    ])

    fill_block(doc, "4.8. Alternativas de solución y selección", [
        "Alternativas consideradas:",
        {"text": "A) Suite comercial (Mindbody u otras): rápida pero cara y poco formativa.", "bullet": True},
        {"text": "B) Solo hojas de cálculo / WhatsApp: barata pero no escalable ni evaluable como DAW.", "bullet": True},
        {"text": "C) Desarrollo propio PHP MVC + HelioHost + Stripe test (elegida).", "bullet": True},
        "Se selecciona C por control del código, coste, alineación con el pliego y aprendizaje del ciclo.",
    ])

    fill_block(doc, "4.9. Conclusión de viabilidad", [
        "El proyecto se declara viable técnica, económica y operativamente para el alcance académico "
        "y de demo pública. Los riesgos (correo, hosting, datos) están identificados (§11) y "
        "parcialmente mitigados. La viabilidad legal requiere completar el Anexo G (textos RGPD) "
        "antes de un uso comercial real. En el contexto DAW, Spartum es una solución adecuada y ya demostrada en HelioHost.",
    ], next_level=2)

    doc.save(str(doc_path))
    print(f"OK §4 -> {doc_path.name}")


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

# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
FONT = "Times New Roman"


def set_run_font(run, size=12, bold=False, italic=False):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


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


def insert_after(paragraph, text="", size=12, bold=False, bullet=False):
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
        set_run_font(run, size=size, bold=bold)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def fill(doc_path: Path):
    doc = Document(str(doc_path))
    idx = find_heading(doc, "7.8. Diseño responsive (Tailwind)")
    if idx is None:
        raise SystemExit("No se encuentra 7.8")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    paragraphs = [
        "La interfaz de Spartum se ha diseñado para adaptarse a distintos tamaños de pantalla (móvil, tablet y escritorio). El objetivo es que socios, monitores, fisioterapeutas y administración puedan usar la aplicación con comodidad desde cualquier dispositivo, sin perder claridad ni funcionalidad.",
        "Para conseguirlo se ha empleado Tailwind CSS. Esta herramienta se ha trabajado durante el ciclo formativo de DAW y, además de encajar con los contenidos del grado, resulta una manera muy eficiente de implementar un diseño responsive: permite aplicar utilidades de espaciado, tipografía, color y breakpoints directamente en las vistas, manteniendo coherencia visual y reduciendo la necesidad de escribir hojas de estilo extensas y repetitivas.",
        "En la práctica, las plantillas PHP combinan clases utilitarias (por ejemplo sm:, md: y lg:) con componentes semánticos propios del tema (botones, formularios, tarjetas, tablas y navegación). El viewport está definido en los layouts y los paneles se reorganizan según el ancho disponible: menús colapsables en móvil, tablas con desplazamiento horizontal cuando hace falta y tipografías o márgenes ajustados por breakpoint.",
        "Además del CSS generado desde resources/css/tailwind.css, el proyecto complementa la presentación con estilos de marca en public/assets/css/app-theme.css y con scripts de interfaz que mejoran la usabilidad (navegación, modales, tablas dinámicas). Las imágenes también se preparan en formatos y tamaños responsivos para no sobrecargar conexiones móviles.",
        "En resumen, Tailwind no solo aporta estética moderna: facilita una maquetación responsive mantenible, alineada con lo aprendido en el grado y adecuada para una aplicación real con varios roles y paneles densos de información.",
    ]
    for text in paragraphs:
        cursor = insert_after(cursor, text)

    cursor = insert_after(cursor, "Aspectos responsive aplicados", bold=True)
    bullets = [
        "Meta viewport y layouts adaptables en frontend y panel admin/monitor.",
        "Breakpoints Tailwind (sm/md/lg) para reorganizar contenido según el dispositivo.",
        "Componentes reutilizables (botones, formularios, cards, tablas) con comportamiento coherente.",
        "Menús y paneles pensados para uso táctil en móvil y navegación completa en escritorio.",
        "Justificación tecnológica: herramienta vista en el grado y eficiente para un diseño responsive mantenible.",
    ]
    for b in bullets:
        cursor = insert_after(cursor, b, bullet=True)

    doc.save(str(doc_path))
    print(f"OK 7.8 -> {doc_path.name}")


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

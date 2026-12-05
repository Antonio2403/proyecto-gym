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


def clear_until_next_heading(doc, start_idx, next_level_max=2):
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


def insert_after(paragraph, text="", size=12, bold=False):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if text:
        run = np.add_run(text)
        set_run_font(run, size=size, bold=bold)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def fill(doc_path: Path):
    doc = Document(str(doc_path))
    idx = find_heading(doc, "7.1. Stack y justificación tecnológica")
    if idx is None:
        raise SystemExit("No se encuentra 7.1")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    paragraphs = [
        "La selección tecnológica de Spartum responde a dos criterios principales: por un lado, la adecuación técnica al tipo de aplicación desarrollada; por otro, el uso de herramientas y lenguajes trabajados durante el ciclo formativo de Desarrollo de Aplicaciones Web. De este modo, el proyecto se apoya en un stack conocido, realista y suficiente para construir una solución completa de gestión de gimnasio.",
        "En el lado servidor se ha utilizado PHP, ya que es el lenguaje base trabajado en el grado y encaja de forma natural en una aplicación web con patrón MVC, sesiones, formularios, rutas, control de acceso por roles y conexión con base de datos. Además, permite organizar la lógica del proyecto de manera clara mediante controladores, modelos, vistas y helpers propios.",
        "Para la persistencia de datos se ha empleado MySQL, también visto durante el ciclo, por ser una solución relacional adecuada para modelar entidades como usuarios, clientes, actividades, reservas, suscripciones, citas de fisioterapia, accesos al centro o faltas de asistencia. Su integración con PHP mediante PDO facilita además un acceso estructurado y seguro a los datos.",
        "En la parte cliente se ha utilizado JavaScript para añadir comportamiento dinámico en navegador, validaciones complementarias y procesos asíncronos mediante AJAX, evitando recargas completas en determinadas operaciones. Esta elección mejora la experiencia de uso y permite una interfaz más fluida sin abandonar tecnologías estándar de desarrollo web.",
        "La capa visual se ha construido con HTML, CSS y Tailwind CSS. Tailwind se ha elegido porque permite maquetar interfaces responsive con rapidez, mantener consistencia visual entre paneles y reutilizar estilos en vistas de administrador, monitor, fisioterapeuta y socio. De este modo se consigue una presentación moderna y adaptable a distintos tamaños de pantalla.",
        "Junto al stack principal se han incorporado herramientas complementarias coherentes con las necesidades del proyecto: PHPMailer y SMTP para el envío de correos automáticos, Stripe para la simulación de pagos online de suscripciones, Bramus Router para el enrutado de la aplicación y Composer para la gestión de dependencias. En conjunto, la tecnología elegida no solo se ajusta a los requisitos funcionales de Spartum, sino que también refleja los conocimientos adquiridos durante el grado y su aplicación en un caso realista de desarrollo web completo.",
    ]

    for text in paragraphs:
        cursor = insert_after(cursor, text)

    doc.save(str(doc_path))
    print(f"OK 7.1 -> {doc_path.name}")


fill(DOC)
shutil.copy2(DOC, DOC_CU)
print(f"Sync -> {DOC_CU.name}")

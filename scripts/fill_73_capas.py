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
    idx = find_heading(doc, "7.3. Capas: modelos, controladores y vistas")
    if idx is None:
        raise SystemExit("No se encuentra 7.3")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    paragraphs = [
        "La implementación de Spartum sigue una separación clara entre modelos, controladores y vistas, de acuerdo con el patrón MVC. Esta organización permite dividir la aplicación en capas con responsabilidades concretas y evitar que el acceso a datos, la lógica de negocio y la presentación queden mezclados en un mismo archivo.",
        "La capa de modelos se encarga de la persistencia y del tratamiento de los datos. En app/modelos/ se encuentran clases como usuario, cliente, actividades, inscripcion, cita, falta_asistencia o acceso_centro, que encapsulan consultas y operaciones sobre MySQL mediante PDO. Por ejemplo, el modelo Inscripcion calcula si un cliente ya está apuntado, cuenta plazas ocupadas, obtiene sesiones y registra nuevas reservas o cancelaciones.",
        "La capa de controladores actúa como intermediaria entre la petición HTTP, los modelos y la respuesta final. En app/controladores/ se encuentran clases como LoginControlador, InscripcionControlador, MonitorControlador, PagoControlador o FisioPanelControlador. Estos controladores validan la entrada, comprueban permisos, llaman a modelos o servicios y deciden si deben renderizar una vista o redirigir. Por ejemplo, InscripcionControlador recoge el id de la actividad, delega la reserva en ReservaActividadServicio y después redirige al usuario con un mensaje de éxito o error.",
        "La capa de vistas se ocupa exclusivamente de la presentación. En app/vistas/ se organizan pantallas públicas, paneles de socio, vistas de administración, monitor y fisioterapia, además de layouts y partials comunes. Estas vistas reciben datos preparados desde el controlador y los muestran en HTML con apoyo de Tailwind y scripts de interfaz. Un ejemplo es frontend/verMisActividades.php, que solo representa la tabla de inscripciones, mensajes y enlaces, sin incluir consultas SQL ni reglas de negocio.",
        "Junto al MVC principal, el proyecto incorpora servicios y helpers que refuerzan la separación por capas. Cuando un caso de uso requiere más pasos que una simple consulta o renderizado, la lógica se mueve a un servicio específico, como ReservaActividadServicio. De este modo, el controlador no asume demasiadas responsabilidades y la aplicación mantiene una estructura más limpia y reutilizable.",
    ]
    for text in paragraphs:
        cursor = insert_after(cursor, text)

    cursor = insert_after(cursor, "Resumen funcional de las capas", bold=True)
    bullets = [
        "Modelo: accede a base de datos, consulta, inserta, actualiza o elimina información.",
        "Controlador: recibe la petición, valida, aplica permisos y coordina el flujo.",
        "Vista: presenta los datos al usuario y compone la interfaz final.",
        "Servicio/helper: encapsula tareas transversales o lógica de negocio reutilizable.",
    ]
    for b in bullets:
        cursor = insert_after(cursor, b, bullet=True)

    cierre = (
        "Gracias a esta separación, Spartum resulta más fácil de mantener y ampliar: se pueden modificar "
        "consultas, reglas de negocio o pantallas con menor impacto sobre el resto del sistema."
    )
    cursor = insert_after(cursor, cierre)

    doc.save(str(doc_path))
    print(f"OK 7.3 -> {doc_path.name}")


fill(DOC)
shutil.copy2(DOC, DOC_CU)
print(f"Sync -> {DOC_CU.name}")

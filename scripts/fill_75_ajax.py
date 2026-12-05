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
    idx = find_heading(doc, "7.5. AJAX (≥2 procesos)")
    if idx is None:
        raise SystemExit("No se encuentra 7.5")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    paragraphs = [
        "Spartum incorpora varios procesos AJAX para mejorar la experiencia de usuario y evitar recargas completas en operaciones frecuentes. En lugar de obligar al navegador a solicitar de nuevo toda la página, determinados módulos intercambian datos JSON o respuestas parciales con el servidor mediante fetch(), actualizando únicamente la parte necesaria de la interfaz.",
        "Uno de los ejemplos más claros aparece en el panel de administración. El script public/assets/js/admin-datagrid.js consume endpoints como /admin/ajax/clientes, /admin/ajax/monitores, /admin/ajax/actividades, /admin/ajax/subscripciones, /admin/ajax/fisioterapeutas, /admin/ajax/feedback y /admin/ajax/solicitudes. Estos endpoints devuelven JSON paginado y filtrado desde AdminAjaxControlador, lo que permite buscar, paginar y refrescar tablas sin recargar la vista completa del panel.",
        "Un segundo caso real se encuentra en la solicitud de citas de fisioterapia. El fichero public/assets/js/fisio-citas-slots.js escucha los cambios de fisioterapeuta y fecha y lanza una petición asíncrona para consultar los huecos libres de 30 minutos. La respuesta se usa para poblar dinámicamente el selector de horas y para mostrar mensajes como «Sin huecos libres», «Centro cerrado ese día» o «Fuera de tu plan», mejorando la usabilidad del formulario.",
        "También se emplea AJAX en la gestión de sesión y estado del usuario. Desde public/assets/js/site-preferences.js se consulta periódicamente /sesion/estado para detectar cierres forzados o bloqueos de cuenta, y además se envía una petición POST a /sesion/cerrar-inactividad cuando se supera el tiempo máximo de inactividad. De esta forma, la sesión puede controlarse de forma más precisa sin exigir una navegación manual del usuario.",
        "Otro proceso asíncrono aparece en la aceptación del aviso de cookies. El componente de consentimiento almacena la preferencia en navegador y realiza una petición fetch() al endpoint /cookies/aceptar para registrar la decisión del usuario en el servidor sin recargar la página actual.",
        "Por último, el flujo de pago también utiliza AJAX en su fase inicial. En app/vistas/frontend/pago/pagar.php, al pulsar contratar un plan, se envía una petición POST a /pago/crear-intento con el identificador de la suscripción elegida. El servidor responde con el clientSecret de Stripe y, a partir de esa respuesta, se monta dinámicamente el Payment Element en pantalla, manteniendo una interacción fluida antes de la confirmación final del pago.",
        "En conjunto, estos procesos AJAX permiten que Spartum sea más ágil, especialmente en paneles de gestión, formularios dependientes y comprobaciones de estado, al mismo tiempo que mantienen la validación y la lógica crítica en servidor."
    ]
    for text in paragraphs:
        cursor = insert_after(cursor, text)

    cursor = insert_after(cursor, "Procesos AJAX reales identificados en el proyecto", bold=True)
    bullets = [
        "Tablas del panel admin con filtros, paginación y carga JSON desde /admin/ajax/...",
        "Carga dinámica de horas disponibles en citas de fisioterapia.",
        "Comprobación periódica del estado de sesión y cierre por inactividad.",
        "Aceptación del aviso de cookies sin recarga completa de la página.",
        "Creación asíncrona del intento de pago antes de montar Stripe Payment Element.",
    ]
    for b in bullets:
        cursor = insert_after(cursor, b, bullet=True)

    doc.save(str(doc_path))
    print(f"OK 7.5 -> {doc_path.name}")


fill(DOC)
shutil.copy2(DOC, DOC_CU)
print(f"Sync -> {DOC_CU.name}")

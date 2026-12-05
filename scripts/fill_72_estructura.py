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
    idx = find_heading(doc, "7.2. Estructura de carpetas del proyecto")
    if idx is None:
        raise SystemExit("No se encuentra 7.2")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    intro = (
        "Spartum se ha organizado con una estructura de carpetas orientada a separar responsabilidades "
        "y facilitar el mantenimiento. El proyecto diferencia claramente la lógica de negocio, la capa "
        "de presentación, los recursos públicos, la configuración común, la documentación y los scripts "
        "auxiliares de soporte y carga de datos."
    )
    cursor = insert_after(cursor, intro)

    items = [
        "Raíz del proyecto: contiene el punto de entrada principal (index.php), la configuración general, Composer, el router de desarrollo y los ficheros base del despliegue.",
        "app/controladores/: controladores MVC que reciben las peticiones, aplican permisos por rol y coordinan modelos, servicios y vistas.",
        "app/modelos/: clases de acceso a datos y entidades del dominio (usuarios, clientes, actividades, inscripciones, faltas, fisioterapia, suscripciones, etc.).",
        "app/vistas/: plantillas PHP de la interfaz, organizadas por contexto (frontend, admin, monitor, fisio, cliente) y por layouts/partials compartidos.",
        "app/servicios/: lógica de negocio concentrada en servicios específicos, como ReservaActividadServicio para la gestión de reservas y notificaciones asociadas.",
        "core/: clases base y utilidades globales del proyecto, como Controller, bootstrap de seguridad, autoload propio y helpers reutilizables.",
        "core/helpers/: funciones transversales para URL/base path, validación y CSRF, correo SMTP, SEO, media, pago y reglas auxiliares del sistema.",
        "routers/: definición centralizada de rutas web mediante Bramus Router.",
        "public/: recursos accesibles desde navegador, especialmente assets CSS, JavaScript, imágenes, iconos y subidas públicas controladas.",
        "public/assets/css/ y public/assets/js/: hojas de estilo, scripts de interfaz, validación, AJAX, tablas dinámicas y comportamiento visual del sitio.",
        "resources/: recursos fuente de maquetación, como estilos base de Tailwind antes de su uso final en public/.",
        "scripts/: utilidades de apoyo para importar datos demo, preparar base de datos, generar diagramas, actualizar la memoria y otras tareas de mantenimiento.",
        "docs/: memoria del proyecto, diagramas UML/E-R, capturas y documentación complementaria empleada en la entrega.",
        "vendor/: dependencias externas instaladas con Composer, necesarias para librerías como Dotenv, PHPMailer, Stripe o Bramus Router.",
    ]
    for item in items:
        cursor = insert_after(cursor, item, bullet=True)

    cierre = (
        "Esta organización permite que cada parte del sistema tenga un propósito definido: las rutas "
        "redirigen la petición, los controladores la orquestan, los modelos acceden a la base de datos, "
        "las vistas generan la salida HTML y los helpers/servicios encapsulan comportamiento reutilizable. "
        "Como resultado, el proyecto resulta más legible, escalable y sencillo de mantener."
    )
    cursor = insert_after(cursor, cierre)

    doc.save(str(doc_path))
    print(f"OK 7.2 -> {doc_path.name}")


fill(DOC)
shutil.copy2(DOC, DOC_CU)
print(f"Sync -> {DOC_CU.name}")

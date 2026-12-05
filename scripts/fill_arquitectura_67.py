# -*- coding: utf-8 -*-
"""§6.7 Arquitectura de la aplicación (MVC): texto a partir del código real."""
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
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
    if color:
        run.font.color.rgb = color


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


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))
    idx = find_heading(doc, "6.7. Arquitectura de la aplicación (MVC)")
    if idx is None:
        raise SystemExit("No se encuentra el encabezado 6.7")

    clear_until_next_heading(doc, idx, next_level_max=2)
    cursor = doc.paragraphs[idx]

    paras = [
        (
            "Spartum sigue una arquitectura MVC en PHP sin framework completo: el front controller "
            "es index.php, el enrutado lo resuelve Bramus Router (routers/web.php) y la lógica de "
            "negocio se reparte entre controladores, modelos, vistas, helpers y un servicio de dominio."
        ),
        ("Arranque (index.php)", True),
        (
            "Al recibir cada petición HTTP, la aplicación carga Composer y el autoload propio, "
            "lee la configuración con Dotenv (.env / env), configura la sesión (cookie segura, "
            "tiempo de inactividad) y envía cabeceras de seguridad. Después conecta con MySQL "
            "mediante BasedeDatos (PDO), aplica comprobaciones de sesión (bloqueo de cuenta, "
            "caducidad por inactividad) y ejecuta tareas ligeras de mantenimiento (p. ej. revisión "
            "del mínimo de asistencia de clases). Por último instancia el Router, registra las "
            "rutas y despacha la acción correspondiente."
        ),
        ("Enrutado y CSRF", True),
        (
            "Las rutas se declaran de forma centralizada con un helper controller($router, método, "
            "ruta, 'Controlador@accion'). Cada petición POST pasa primero por csrf_validate_request(): "
            "si el token no es válido se responde 419 (JSON) o se redirige a /404 (HTML). El 404 "
            "propio lo atiende ErrorControlador. Así se separan claramente la definición de URLs "
            "y la autorización de mutaciones."
        ),
        ("Controladores (capa C)", True),
        (
            "Los controladores viven en app/controladores/ y heredan de core/Controller.php. "
            "Esa clase base ofrece requireRole() para restringir por perfil (admin, monitor, "
            "cliente, fisio), renderFrontend() / renderAdmin() (layouts distintos) y redirecciones "
            "de seguridad (cambio de clave obligatorio, fisio fuera del portal de socio). "
            "Los controladores orquestan: validan entrada, llaman a modelos o al servicio de "
            "reserva, preparan datos y eligen la vista; no contienen SQL ni HTML de página."
        ),
        ("Modelos (capa M)", True),
        (
            "Los modelos en app/modelos/ encapsulan el acceso a datos con PDO (usuarios, clientes, "
            "actividades, inscripciones, suscripciones, accesos QR, faltas, fisioterapia, etc.). "
            "BasedeDatos centraliza la conexión y, fuera de producción, puede crear/migrar el "
            "esquema. La configuración de negocio editable (p. ej. rotación de contraseña o "
            "timeout de sesión) se lee con AdminConfig."
        ),
        ("Vistas (capa V)", True),
        (
            "Las vistas PHP en app/vistas/ se organizan por contexto: frontend (público y socio), "
            "admin, monitor y fisio, más layouts/partials compartidos (cabecera, pie, paneles de "
            "formulario). El HTML se estiliza con Tailwind y assets en public/. No hay lógica de "
            "persistencia en las vistas: reciben variables ya preparadas por el controlador."
        ),
        ("Helpers y servicios", True),
        (
            "En core/helpers/ se agrupan funciones transversales: urls y base path, validación de "
            "formularios y CSRF, SMTP/PHPMailer, notificaciones de actividad, mínimo de asistencia, "
            "medios, SEO y utilidades de grid. El caso de uso de reserva se concentra en "
            "app/servicios/ReservaActividadServicio.php (validar plaza, persistir inscripción y "
            "disparar el correo), de modo que el controlador no duplique esa secuencia."
        ),
        ("Flujo típico de una petición", True),
    ]

    for item in paras:
        if isinstance(item, tuple) and len(item) == 2 and item[1] is True:
            cursor = insert_after(cursor, item[0], size=12, bold=True)
        else:
            cursor = insert_after(cursor, item if isinstance(item, str) else item[0])

    bullets = [
        "El cliente solicita una URL (p. ej. POST /login o GET /usuario/actividades).",
        "Apache/.htaccess reescribe a index.php; Bramus resuelve la ruta y el método.",
        "Si es POST, se valida el CSRF; luego se instancia el controlador y se ejecuta la acción.",
        "El controlador consulta modelos / servicio, aplica permisos y renderiza la vista o redirige.",
        "La respuesta HTML/JSON vuelve al navegador; los assets estáticos se sirven desde public/.",
    ]
    for b in bullets:
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(
        cursor,
        "Esta separación facilita mantener roles, seguridad y evolucionar pantallas sin mezclar "
        "presentación y persistencia. El detalle de carpetas y stack se desarrolla en el apartado 7 "
        "(implementación).",
        size=12,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK §6.7 → {doc_path.name}")


def main():
    fill(DOC)
    try:
        shutil.copy2(DOC, DOC_CU)
        print(f"Sync → {DOC_CU.name}")
    except PermissionError:
        print(f"AVISO: no se pudo copiar a {DOC_CU.name} (¿abierto en Word?)")


if __name__ == "__main__":
    main()

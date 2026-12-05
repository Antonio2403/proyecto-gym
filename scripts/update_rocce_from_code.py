# -*- coding: utf-8 -*-
"""
Actualiza la documentación estructurada de Parque Rocce
según el código real en Proyecto aaron/parque_proyecto.
Mantiene el morado #650953. NO incluye secretos (.env, claves SMTP/BD).
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph

DOCX = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.docx")
ODT = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.odt")
PURPLE = RGBColor(0x65, 0x09, 0x53)
BLACK = RGBColor(0, 0, 0)
FONT = "Times New Roman"

# Clave = prefijo del título numerado (sin importar texto exacto)
UPDATES: dict[str, list[str | tuple[str, str]]] = {
    "1.": [
        "Parque Nacional Rocce es una aplicación web PHP para gestionar un parque nacional: "
        "información pública (actividades, lugares, fauna, flora), compra de entradas con Stripe, "
        "comentarios/reseñas, mapa, y paneles internos para administrador, trabajador e investigador.",
        "Tipo de organización: proyecto académico orientado a un parque gestionado de forma institucional "
        "(en el código el perfil Admin concentra la administración del sistema).",
        "Servicios principales visibles en la web pública:",
        ("bullet", "Consulta de actividades y lugares del parque."),
        ("bullet", "Catálogos de animales, plantas y minerales."),
        ("bullet", "Compra y cancelación de entradas (pago con Stripe en modo prueba)."),
        ("bullet", "Comentarios sobre actividades y reseñas de usuarios."),
        ("bullet", "Registro de senderos y aviso de emergencias."),
        ("bullet", "Mapa del parque editable desde administración."),
    ],
    "2.": [
        "Roles implementados en index.php mediante sesión ($_SESSION['usuario']):",
        ("bullet", "Usuario / ciudadano (cliente): navega, compra entradas, comenta y gestiona su perfil."),
        ("bullet", "Trabajador: panel operativo (entradas del día, actividades, avisos/reportes, asistencias)."),
        ("bullet", "Investigador: catálogos científicos (animales, plantas, minerales) y proyectos."),
        ("bullet", "Administrador (Admin): CRUD global, mapa, emergencias, usuarios, personal y contenidos."),
        "La detección de rol de trabajador/investigador se hace comprobando si el id de usuario "
        "existe en las tablas Trabajadores o Investigadores.",
    ],
    "3.": [
        "Funciones reales cubiertas por controladores y rutas (acción GET en index.php):",
        ("bullet", "Autenticación: alta, login, baja, cerrar sesión y edición de perfil/imagen."),
        ("bullet", "CRUD de lugares, actividades (habilitar/deshabilitar), animales, plantas y minerales."),
        ("bullet", "Temporada de especies (activar/desactivar temporada animal/planta)."),
        ("bullet", "Entradas: crear pago Stripe, guardar compra, cambiar estado y eliminar entrada."),
        ("bullet", "Comentarios y reseñas (crear/editar/eliminar)."),
        ("bullet", "Asistencias de entrada/salida para trabajadores e investigadores."),
        ("bullet", "Avisos/reportes entre personal y atención de avisos."),
        ("bullet", "Emergencias y registros de senderos."),
        ("bullet", "Proyectos de investigación (alta/edición/archivo y asignación a investigadores)."),
        ("bullet", "Mapa: visualizar y guardar posiciones de lugares/actividades."),
    ],
    "4.": [
        "Stack observado en el repositorio:",
        ("bullet", "Backend: PHP con front-controller en index.php (enrutado por ?accion=...)."),
        ("bullet", "Persistencia: MySQL/MariaDB vía mysqli (clase Conectar en db/db.php)."),
        ("bullet", "Frontend: vistas PHP + JavaScript (carpeta js/) e imágenes/iconos propios."),
        ("bullet", "Correo: PHPMailer (model/PHPMailer y model/correomodel.php)."),
        ("bullet", "Pagos: Stripe PHP SDK (stripe-php-master) + Elements en la vista de compra."),
        ("bullet", "Despliegue de referencia en el código: hosting InfinityFree (conexión remota en db.php)."),
        "Nota: en la memoria no se publican contraseñas ni claves secretas; deben vivir fuera del documento.",
    ],
    "5.": [
        "Estructura de carpetas del proyecto parque_proyecto:",
        ("bullet", "index.php — punto de entrada y switch de acciones."),
        ("bullet", "controller/ — controladores (usuario, trabajador, investigador, actividad, entrada, etc.)."),
        ("bullet", "model/ — modelos de datos + correomodel.php + PHPMailer."),
        ("bullet", "views/ — vistas por perfil: nousuario/, trabajador/, investigador/, administrador/."),
        ("bullet", "db/db.php — conexión y script de creación de tablas."),
        ("bullet", "js/, img/, icon/, mapa/, mail/, proyectos/ — assets y ficheros auxiliares."),
        ("bullet", "stripe-php-master/ — librería Stripe."),
    ],
    "6.": [
        "Entidades principales creadas/alteradas en db/db.php (esquema Parque_nacional):",
        ("bullet", "Usuarios (cuenta, correo, contraseña, imagen, token)."),
        ("bullet", "Trabajadores e Investigadores (1:1 con Usuarios)."),
        ("bullet", "Entradas (compra vinculada a usuario, fechas, importes)."),
        ("bullet", "Actividades y Lugares (relación actividad→lugar)."),
        ("bullet", "Comentarios (usuario + actividad) y Reseñas."),
        ("bullet", "Especies, Animales y Plantas (especialización) + Minerales."),
        ("bullet", "Asistencia (entrada/salida), avisos, emergencias, Registros (senderos)."),
        ("bullet", "Proyectos y Trabajan (N:M investigador–proyecto)."),
    ],
    "7.": [
        "Roles de negocio alineados al código:",
        ("bullet", "Admin: gestión completa y supervisión (emergencias, CRUDs, mapa, personal)."),
        ("bullet", "Trabajador: operación diaria (entradas, actividades, avisos, asistencias)."),
        ("bullet", "Investigador: catálogo científico y proyectos documentales."),
        ("bullet", "Usuario: consumo de información y compra de entradas."),
    ],
    "12.": [
        "Requisitos funcionales contrastados con el código:",
        ("bullet", "RF01 — Registro/login de usuarios y sesión por roles."),
        ("bullet", "RF02 — Catálogo público de actividades, lugares, fauna y flora."),
        ("bullet", "RF03 — Compra de entradas con Stripe y confirmación por correo."),
        ("bullet", "RF04 — Cancelación/eliminación de entrada con notificación."),
        ("bullet", "RF05 — Comentarios de actividades y reseñas."),
        ("bullet", "RF06 — CRUD administrativo de contenidos y personal."),
        ("bullet", "RF07 — Habilitar/deshabilitar actividades y temporada de especies."),
        ("bullet", "RF08 — Asistencias de personal (entrada/salida)."),
        ("bullet", "RF09 — Avisos/reportes y emergencias."),
        ("bullet", "RF10 — Proyectos de investigación con archivo asociado."),
        ("bullet", "RF11 — Mapa del parque (guardar/cargar)."),
        ("bullet", "RF12 — Registros de senderos iniciados por usuarios."),
    ],
    "19.": [
        "La base de datos se define en Conectar::crearbd() (db/db.php). "
        "En desarrollo puede usarse MySQL local; en el despliegue del código aparece InfinityFree.",
        "Tablas núcleo: Usuarios, Entradas, Actividades, Lugares, Comentarios, Reseñas, Especies, "
        "Animales, Plantas, Minerales, Trabajadores, Investigadores, Asistencia, avisos, "
        "Proyectos, Trabajan, Registros, emergencias.",
        "Relaciones destacadas: especialización Animal/Planta sobre Especies; N:M Trabajan; "
        "FKs de contenidos hacia Lugares; Entradas y Comentarios hacia Usuarios.",
    ],
    "22.1.": [
        "Configuración de BD (sin secretos): ajustar host, usuario, contraseña y nombre de BD en db/db.php "
        "o, preferiblemente, externalizar credenciales. Ejecutar crearbd() solo en instalación inicial.",
        "Comprobar charset utf8 y que existan las tablas listadas en el apartado de base de datos.",
    ],
    "22.2.": [
        "El front-controller es index.php: el DocumentRoot del hosting debe apuntar a la carpeta del proyecto.",
        "Subir controller/, model/, views/, db/, js/, img/, mapa/, stripe-php-master/ y assets necesarios.",
        "Verificar versión de PHP compatible con mysqli, sesiones y la librería Stripe incluida.",
    ],
    "22.3.": [
        "Los correos se envían con PHPMailer SMTP (model/correomodel.php), típicamente Gmail:587/STARTTLS.",
        "Hay que configurar usuario SMTP y credenciales de aplicación en el entorno de despliegue "
        "(no documentar contraseñas en la memoria).",
        "Plantillas implementadas: alta de usuario, confirmación de compra de entradas y "
        "notificación al eliminar/cancelar una entrada.",
    ],
    "26.": [
        "Guía de implantación alineada al repositorio:",
        ("bullet", "1. Copiar el proyecto al hosting o a htdocs local."),
        ("bullet", "2. Crear la base de datos e importar/ejecutar el esquema (crearbd o dump)."),
        ("bullet", "3. Configurar conexión en db/db.php (sin subir secretos al repositorio público)."),
        ("bullet", "4. Configurar PHPMailer SMTP para correos reales."),
        ("bullet", "5. Configurar claves Stripe de prueba para el Payment Element."),
        ("bullet", "6. Entrar como Admin (usuario semilla del script) y verificar CRUDs."),
        ("bullet", "7. Probar compra de entrada, comentarios, paneles trabajador/investigador y mapa."),
    ],
    "30.": [
        "Emails automáticos implementados en correo_model:",
        ("bullet", "1. Alta/registro de usuario (enviarcorreoalta)."),
        ("bullet", "2. Confirmación de compra de entradas (enviarcorreocomprarentrada)."),
        ("bullet", "3. Notificación al eliminar/cancelar entrada (enviarcorreoeliminarentrada)."),
        "Se utiliza SMTP (Gmail en el código de ejemplo) mediante PHPMailer.",
    ],
}


def set_run_font(run, *, size=12, bold=False, color=BLACK, italic=False):
    run.font.name = FONT
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def insert_after(paragraph: Paragraph, text: str, *, bullet=False) -> Paragraph:
    from docx.shared import Cm
    from docx.enum.text import WD_LINE_SPACING

    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    display = f"• {text}" if bullet else text
    if bullet:
        try:
            np.style = "List"
        except Exception:
            pass
        np.paragraph_format.left_indent = Cm(0.7)
        np.paragraph_format.first_line_indent = Cm(-0.35)
        np.paragraph_format.space_after = Pt(3)
    else:
        np.paragraph_format.space_after = Pt(8)
    np.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    np.paragraph_format.line_spacing = 1.15
    run = np.add_run(display)
    set_run_font(run, size=12, color=BLACK)
    return np


def clear_until_next_heading(heading: Paragraph):
    el = heading._element.getnext()
    while el is not None:
        if el.tag != qn("w:p"):
            # conservar tablas/imágenes
            if el.tag == qn("w:tbl"):
                break
            el = el.getnext()
            continue
        pPr = el.find(qn("w:pPr"))
        # outlineLvl indica heading
        if pPr is not None and pPr.find(qn("w:outlineLvl")) is not None:
            break
        # style Título/Heading
        style = ""
        if pPr is not None:
            ps = pPr.find(qn("w:pStyle"))
            if ps is not None:
                style = ps.get(qn("w:val")) or ""
        if style.startswith("Heading") or style.startswith("Título") or style.startswith("Titulo"):
            break
        texts = "".join(t.text or "" for t in el.iter(qn("w:t"))).strip()
        # si parece título numerado morado conservado como Standard+outline, detectar por outline already handled
        nxt = el.getnext()
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)
        el = nxt


def heading_number(text: str) -> str | None:
    """Devuelve '3.' o '22.1.' según el título numerado."""
    m = re.match(r"^(\d+)\.(\d+)\.\s+", text)
    if m:
        return f"{m.group(1)}.{m.group(2)}."
    m = re.match(r"^(\d+)\.\s+", text)
    if m:
        return f"{m.group(1)}."
    return None


def is_toc_entry(text: str) -> bool:
    # Entradas del índice de Word: suelen terminar en tabulador + número de página
    return bool(re.search(r"\t\d+\s*$", text)) or "pag." in text.lower()


def find_heading_by_prefix(doc: Document, prefix: str) -> Paragraph | None:
    """Busca el título cuyo número exacto coincide con prefix ('3.' / '22.1.')."""
    for p in doc.paragraphs:
        t = p.text.strip()
        if is_toc_entry(t):
            continue
        num = heading_number(t)
        if num != prefix:
            continue
        # Preferir outline/heading/morado
        st = p.style.name if p.style else ""
        pPr = p._element.find(qn("w:pPr"))
        has_ol = pPr is not None and pPr.find(qn("w:outlineLvl")) is not None
        purple = False
        for r in p.runs:
            try:
                if r.font.color and r.font.color.rgb and str(r.font.color.rgb).upper() == "650953":
                    purple = True
            except Exception:
                pass
        if has_ol or purple or st.startswith("Heading") or st.startswith("Título") or st.startswith("Titulo"):
            return p
        # si el texto es claramente apartado numerado largo, aceptar
        if len(t) < 120:
            return p
    return None


def fill_section(heading: Paragraph, blocks: list):
    clear_until_next_heading(heading)
    # insert reverse
    for block in reversed(blocks):
        if isinstance(block, tuple) and block[0] == "bullet":
            insert_after(heading, block[1], bullet=True)
        else:
            insert_after(heading, str(block), bullet=False)


def main():
    doc = Document(str(DOCX))
    updated = []
    missing = []
    for prefix, blocks in UPDATES.items():
        h = find_heading_by_prefix(doc, prefix)
        if h is None:
            missing.append(prefix)
            continue
        fill_section(h, blocks)
        updated.append(h.text.strip()[:60])

    doc.save(str(DOCX))
    print("Updated:", *updated, sep="\n- ")
    if missing:
        print("Missing:", missing)

    ps = f"""
$ErrorActionPreference='Stop'
$word=New-Object -ComObject Word.Application
$word.Visible=$false; $word.DisplayAlerts=0
$d=$word.Documents.Open('{DOCX}')
$d.Repaginate()
foreach($toc in $d.TablesOfContents){{$toc.Update()}}
$null=$d.Fields.Update()
$d.Save()
try{{$d.SaveAs([ref]'{ODT}',[ref]15); 'ODT_OK'}}catch{{$_.Exception.Message}}
$d.Close(); $word.Quit()
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(r.stdout.strip())


if __name__ == "__main__":
    main()

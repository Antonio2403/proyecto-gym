# -*- coding: utf-8 -*-
"""Resumen + §1 Presentación + §2 Actores."""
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


def add_table_after(paragraph, headers, rows, header_size=9, cell_size=8):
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
    tbl = paragraph._element.getnext()
    new_el = OxmlElement("w:p")
    if tbl is not None and tbl.tag == qn("w:tbl"):
        tbl.addnext(new_el)
    else:
        paragraph._element.addnext(new_el)
    return Paragraph(new_el, paragraph._parent)


def fill_block(doc, heading, items, next_level=3):
    idx = find_heading(doc, heading)
    if idx is None:
        raise SystemExit(f"Falta {heading}")
    clear_until_next_heading(doc, idx, next_level_max=next_level)
    cursor = doc.paragraphs[idx]
    for item in items:
        if isinstance(item, tuple) and item[0] == "table":
            _, headers, rows = item
            add_table_after(cursor, headers, rows)
            cursor = para_after_table(cursor)
        elif isinstance(item, dict):
            cursor = insert_after(cursor, **item)
        else:
            cursor = insert_after(cursor, item)
    return cursor


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))

    # ——— Resumen ———
    resumen = (
        "Spartum es una aplicación web para la gestión de un gimnasio de barrio en Lepe (Huelva). "
        "El proyecto, desarrollado como trabajo de ciclo formativo de grado superior DAW, digitaliza "
        "reservas de clases, suscripciones, roles de personal y atención de fisioterapia en un único "
        "sitio público, con marca e identidad propias. La solución se ha construido con PHP en "
        "arquitectura MVC, MySQL, Tailwind CSS, PHPMailer para el correo y Stripe en modo prueba "
        "para el cobro de planes. Está desplegada en HelioHost "
        "(https://antoniojesusmora.helioho.st) con datos de demostración y cuentas por rol. "
        "Los actores principales son el socio (cliente), el monitor, el administrador y el "
        "fisioterapeuta, además del visitante sin sesión. Entre las funciones destacadas figuran "
        "el registro con confirmación por email, la inscripción a actividades, el control de faltas, "
        "el acceso con QR, el contacto con respuesta del admin y la recuperación de cuenta. "
        "La memoria recoge el análisis y diseño (casos de uso, UML, modelo E/R), la implantación "
        "y el empaquetado, las pruebas de calidad, una encuesta piloto de satisfacción y los "
        "incidentes reales del desarrollo (SMTP, hosting, CSRF, Stripe y UI responsive). "
        "El resultado es una aplicación usable, demostrable ante tribunal y alineada con los "
        "requisitos del pliego del ciclo DAW."
    )
    # ~220 words in Spanish - count roughly
    fill_block(doc, "Resumen", [resumen], next_level=1)

    # ——— 1.1 ———
    fill_block(doc, "1.1. Introducción y justificación", [
        "Los centros deportivos pequeños suelen combinar WhatsApp, hojas de cálculo y cobros "
        "manuales. Eso genera errores de plaza, poca trazabilidad de pagos y dificultad para "
        "coordinar monitores y fisioterapia. Spartum nace para ofrecer una web propia, sencilla "
        "y desplegable, que concentre horarios, socios, planes y personal sin depender de una "
        "suite internacional cara o genérica.",
        "El proyecto justifica su interés académico (integrar DAW: servidor, BD, front, pagos y "
        "hosting) y de negocio (mejorar la operación de un gimnasio local con marca propia: Spartum).",
    ])

    # ——— 1.2 ———
    fill_block(doc, "1.2. Tipo de organización", [
        "Spartum se plantea como un centro deportivo privado de proximidad (gimnasio en Lepe), "
        "orientado a socios particulares. No es una cadena franquiciada ni un ayuntamiento: el "
        "modelo es empresa / negocio local con administración interna, monitores y, opcionalmente, "
        "servicio de fisioterapia asociada al plan.",
    ])

    # ——— 1.3 ———
    fill_block(doc, "1.3. Servicio / producto que ofrece Spartum", [
        "El producto es una aplicación web de gestión del gimnasio que ofrece:",
        {"text": "Información pública (inicio, quiénes somos, contacto, horario).", "bullet": True},
        {"text": "Alta de socios, login y gestión de cuenta.", "bullet": True},
        {"text": "Planes / suscripciones con pago online (Stripe).", "bullet": True},
        {"text": "Reserva y cancelación de clases colectivas.", "bullet": True},
        {"text": "Herramientas para monitores (clases, salas, materiales, faltas) y admin (CRUD, tickets, feedback).", "bullet": True},
        {"text": "Citas de fisioterapia para socios con plan que lo incluya.", "bullet": True},
    ])

    # ——— 1.4 ———
    fill_block(doc, "1.4. Necesidad del proyecto", [
        "La necesidad es digitalizar la operación diaria: plazas por sesión, control de suscripciones, "
        "comunicación por correo, cobro de planes y coordinación de roles (admin, monitor, fisio). "
        "Sin un sistema propio, el centro pierde tiempo, comete dobles reservas y no tiene un canal "
        "único para el socio. Spartum responde a esa necesidad con una web a medida, responsive y "
        "publicada en Internet.",
    ])

    # ——— 1.5 ———
    fill_block(doc, "1.5. Objetivos generales y específicos", [
        "Objetivo general: desarrollar e implantar una web de gestión de gimnasio operativa, "
        "segura a nivel básico y demostrable en hosting público.",
        "Objetivos específicos:",
        {"text": "Cubrir al menos tres roles con permisos distintos y CRUD de entidades clave.", "bullet": True},
        {"text": "Permitir registro, reserva de clases y contratación de plan con Stripe test.", "bullet": True},
        {"text": "Enviar correos automáticos (confirmación, reservas, contacto, etc.).", "bullet": True},
        {"text": "Desplegar en HelioHost y documentar pruebas, riesgos e incidentes.", "bullet": True},
        {"text": "Entregar código en GitHub con datos demo y manuales de uso/despliegue.", "bullet": True},
    ])

    # ——— 1.6 ———
    fill_block(doc, "1.6. Alcance", [
        "Incluye: web pública y paneles autenticados; BD MySQL; pagos test; correo SMTP; "
        "fisio básico; documentación de memoria (diseño, implantación, pruebas, conclusiones).",
        "No incluye (fuera de alcance actual): app nativa móvil, facturación fiscal completa, "
        "Stripe live/webhooks de producción, exportación CSV/PDF de informes, app de control "
        "de tornos física más allá del QR de acceso demo.",
    ])

    # ——— 1.7 ———
    fill_block(doc, "1.7. Estudio de aplicaciones similares", [
        "Se contrastan dos referencias habituales en el sector fitness con la aproximación Spartum:",
        ("table", ["Criterio", "Mindbody / suites comerciales", "Apps genéricas (p. ej. Virtuagym)", "Spartum"], [
            ["Enfoque", "Suite amplia, multi-centro", "Comunidad / entrenamiento", "Gimnasio local a medida"],
            ["Coste", "Suscripción elevada", "Freemium / planes", "Hosting bajo + desarrollo propio"],
            ["Personalización", "Limitada al producto", "Media", "Alta (código propio)"],
            ["Pagos / reservas", "Integrados", "Parcial", "Stripe + reservas propias"],
            ["Formación DAW", "Caja negra", "Caja negra", "MVC PHP visible y documentado"],
        ]),
        "Conclusión: las suites cubren mucho pero son caras y poco didácticas. Spartum prioriza "
        "control del código, coste contenido y ajuste al centro de Lepe.",
    ])

    # ——— 1.8 ———
    fill_block(doc, "1.8. Glosario breve", [
        ("table", ["Término", "Significado"], [
            ["Socio / cliente", "Usuario con rol cliente que reserva clases y puede tener plan."],
            ["Monitor", "Personal que imparte clases, gestiona salas/materiales y marca faltas."],
            ["Administrador", "Gestiona usuarios, planes, actividades, tickets y feedback."],
            ["Fisio", "Fisioterapeuta con panel de citas vinculadas a socios."],
            ["Sala", "Espacio físico del centro donde se programan actividades."],
            ["Suscripción / plan", "Tarifa con precio, duración y cupo de clases (y fisio opcional)."],
            ["Inscripción", "Reserva de un socio a una sesión de actividad."],
            ["Ticket", "Solicitud de recuperación de cuenta o reporte interno."],
            ["QR de acceso", "Código para registrar entrada al centro (demo)."],
        ]),
    ], next_level=2)

    # ——— 2.1 ———
    fill_block(doc, "2.1. Actores principales", [
        {"text": "Visitante: consulta la web pública (inicio, horarios, contacto) sin sesión.", "bullet": True},
        {"text": "Cliente / socio: reserva clases, paga plan, QR, fisio si aplica.", "bullet": True},
        {"text": "Monitor: mis clases, faltas, salas, materiales, solicitudes al admin.", "bullet": True},
        {"text": "Administrador: CRUD de clientes, monitores, planes, actividades, tickets, feedback.", "bullet": True},
        {"text": "Fisioterapeuta: confirma y gestiona citas de socios.", "bullet": True},
        {"text": "Sistema de correo / Stripe: actores externos que envían mail y procesan pagos.", "bullet": True},
    ])

    # ——— 2.2 ———
    fill_block(doc, "2.2. Permisos diferenciados por rol", [
        ("table", ["Capacidad", "Cliente", "Monitor", "Admin", "Fisio"], [
            ["Reservar clases / pagar plan", "Sí", "No", "No*", "No"],
            ["Pasar lista / faltas", "Ver propias", "Sí", "Sí (gestión)", "No"],
            ["CRUD salas / materiales", "No", "Sí", "No*", "No"],
            ["CRUD planes / actividades / usuarios", "No", "No", "Sí", "No"],
            ["Citas fisioterapia", "Solicitar", "No", "Alta fisios", "Confirmar"],
            ["Feedback / tickets recuperación", "Enviar / abrir", "Solicitudes", "Responder / cerrar", "No"],
        ]),
        {"text": "*El admin opera desde su panel; no usa el flujo de socio salvo cuentas de prueba.", "size": 10, "italic": True, "color": GRAY},
    ])

    # ——— 2.3 ———
    fill_block(doc, "2.3. Flujos típicos por actor", [
        {"text": "Cliente: registrarse → confirmar email → elegir plan (Stripe) → reservar clase → (opcional) fisio / QR.", "bullet": True},
        {"text": "Monitor: login → mis clases → marcar faltas → gestionar sala/material → abrir solicitud.", "bullet": True},
        {"text": "Admin: login → panel → mantener catálogos → aprobar solicitudes → responder feedback / tickets.", "bullet": True},
        {"text": "Fisio: login → ver citas → confirmar → consultar confirmadas.", "bullet": True},
    ], next_level=2)

    doc.save(str(doc_path))
    # word count resumen
    words = len(resumen.split())
    print(f"OK Resumen (~{words} palabras) + §1 + §2 -> {doc_path.name}")


if __name__ == "__main__":
    try:
        fill(DOC)
        try:
            shutil.copy2(DOC, DOC_CU)
            print(f"Sync -> {DOC_CU.name}")
        except PermissionError:
            print(f"AVISO: no sync {DOC_CU.name}")
    except PermissionError:
        print(f"AVISO: bloqueado; -> {DOC_CU.name}")
        fill(DOC_CU)

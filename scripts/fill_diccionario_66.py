# -*- coding: utf-8 -*-
"""§6.6 Diccionario de datos a partir del esquema MySQL real (spartum_full_demo.sql + database.php)."""
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph

DOC = Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_relleno.docx")
DOC_CU = Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_cu.docx")
FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)

HEADERS = ["Tabla", "Campo", "Tipo", "Nulo", "Clave", "Descripción"]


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


def insert_after(paragraph, text="", size=12, bold=False, italic=False, color=None):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if text:
        run = np.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def add_table_after(paragraph, rows):
    doc = paragraph.part.document
    table = doc.add_table(rows=1 + len(rows), cols=len(HEADERS))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(HEADERS):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        set_run_font(run, size=8, bold=True)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            set_run_font(run, size=7)
    tbl = table._tbl
    tbl.getparent().remove(tbl)
    paragraph._element.addnext(tbl)
    return table


def r(tabla, campo, tipo, nulo, clave, desc):
    return (tabla, campo, tipo, nulo, clave, desc)


# Filas del diccionario (esquema real)
ROWS_USUARIOS = [
    r("usuarios", "id", "INT AI", "NO", "PK", "Identificador interno del usuario"),
    r("usuarios", "DNI", "VARCHAR(9)", "NO", "UQ", "DNI/NIE único; CHECK formato"),
    r("usuarios", "nombre", "VARCHAR(100)", "NO", "", "Nombre de pila"),
    r("usuarios", "apellido1", "VARCHAR(100)", "NO", "", "Primer apellido"),
    r("usuarios", "apellido2", "VARCHAR(100)", "SÍ", "", "Segundo apellido"),
    r("usuarios", "email", "VARCHAR(255)", "NO", "UQ", "Correo de login; CHECK formato"),
    r("usuarios", "clave", "VARCHAR(255)", "NO", "", "Hash bcrypt de la contraseña"),
    r("usuarios", "telefono", "VARCHAR(20)", "SÍ", "", "Teléfono de contacto"),
    r("usuarios", "email_confirmado", "TINYINT(1)", "NO", "", "0=pendiente; 1=cuenta activa"),
    r("usuarios", "token_confirmacion", "VARCHAR(64)", "SÍ", "IDX", "Token de alta por email"),
    r("usuarios", "bloqueo_tipo", "ENUM(N,T,P)", "NO", "", "N=no; T=temporal; P=permanente"),
    r("usuarios", "bloqueado_hasta", "DATETIME", "SÍ", "", "Fin de bloqueo temporal"),
    r("administradores", "id", "INT AI", "NO", "PK", "PK del rol administrador"),
    r("administradores", "usuario_id", "INT", "SÍ", "FK/UQ 1:1", "→ usuarios.id"),
    r("administradores", "nivel_acceso", "VARCHAR(50)", "SÍ", "", "Nivel/permiso administrativo"),
    r("monitores", "id", "INT AI", "NO", "PK", "PK del rol monitor"),
    r("monitores", "usuario_id", "INT", "SÍ", "FK/UQ 1:1", "→ usuarios.id"),
    r("monitores", "especialidad", "VARCHAR(100)", "SÍ", "", "Especialidad del monitor"),
    r("clientes", "id", "INT AI", "NO", "PK", "PK del rol cliente/socio"),
    r("clientes", "usuario_id", "INT", "SÍ", "FK/UQ 1:1", "→ usuarios.id"),
    r("clientes", "metodo_pago", "VARCHAR(50)", "SÍ", "", "Método de pago preferente"),
    r("fisioterapeutas", "id", "INT AI", "NO", "PK", "PK del fisioterapeuta"),
    r("fisioterapeutas", "usuario_id", "INT", "SÍ", "FK/UQ", "→ usuarios.id (login fisio)"),
    r("fisioterapeutas", "nombre", "VARCHAR(100)", "SÍ", "", "Nombre visible en agenda"),
    r("fisioterapeutas", "especialidad", "VARCHAR(100)", "SÍ", "", "Especialidad clínica"),
]

ROWS_NEGOCIO = [
    r("subscripciones", "id", "INT AI", "NO", "PK", "Plan del catálogo"),
    r("subscripciones", "nombre", "VARCHAR(100)", "SÍ", "", "Nombre comercial del plan"),
    r("subscripciones", "precio", "DECIMAL(10,2)", "SÍ", "", "Precio en euros; CHECK ≥0"),
    r("subscripciones", "duracion", "INT", "SÍ", "", "Duración en días"),
    r("subscripciones", "numero_clases", "INT", "SÍ", "", "Cupo semanal de reservas"),
    r("subscripciones", "fisio", "ENUM(S,N)", "NO", "", "Incluye fisioterapia"),
    r("subscripciones", "estado", "ENUM(A,I)", "NO", "", "A=activo en catálogo; I=inactivo"),
    r("cliente_subscripcion", "id", "INT AI", "NO", "PK", "Contratación de un plan"),
    r("cliente_subscripcion", "cliente_id", "INT", "SÍ", "FK", "→ clientes.id"),
    r("cliente_subscripcion", "subscripcion_id", "INT", "SÍ", "FK", "→ subscripciones.id"),
    r("cliente_subscripcion", "fecha_inicio", "DATETIME", "SÍ", "", "Inicio de vigencia"),
    r("cliente_subscripcion", "fecha_fin", "DATETIME", "SÍ", "", "Fin de vigencia"),
    r("cliente_subscripcion", "estado", "ENUM(A,C)", "NO", "", "A=activa; C=cancelada/caducada"),
    r("salas", "id", "INT AI", "NO", "PK", "Sala del centro"),
    r("salas", "nombre", "VARCHAR(100)", "SÍ", "", "Nombre de la sala"),
    r("salas", "capacidad", "INT", "SÍ", "", "Aforo máximo"),
    r("materiales", "id", "INT AI", "NO", "PK", "Material (entidad débil)"),
    r("materiales", "sala_id", "INT", "NO", "FK", "→ salas.id (ON DELETE CASCADE)"),
    r("materiales", "nombre", "VARCHAR(100)", "SÍ", "", "Nombre del material"),
    r("materiales", "estado", "ENUM(B,M)", "SÍ", "", "B=bien; M=mal/roto"),
    r("actividades", "id", "INT AI", "NO", "PK", "Clase / actividad"),
    r("actividades", "nombre", "VARCHAR(100)", "SÍ", "", "Nombre de la actividad"),
    r("actividades", "monitor_id", "INT", "SÍ", "FK", "→ monitores.id"),
    r("actividades", "sala_id", "INT", "SÍ", "FK", "→ salas.id"),
    r("actividades", "plazas", "INT", "NO", "", "Aforo de la sesión"),
    r("actividades", "recurrente", "TINYINT(1)", "NO", "", "1=se repite semanalmente"),
    r("actividad_dias", "actividad_id", "INT", "NO", "PK/FK", "→ actividades.id (N:M días)"),
    r("actividad_dias", "dia_semana", "ENUM(L..D)", "NO", "PK", "Día de la semana"),
    r("inscripciones", "id", "INT AI", "NO", "PK", "Reserva de plaza"),
    r("inscripciones", "cliente_id", "INT", "SÍ", "FK", "→ clientes.id"),
    r("inscripciones", "actividad_id", "INT", "SÍ", "FK", "→ actividades.id"),
    r("inscripciones", "fecha_ocurrencia", "DATE", "SÍ", "UQ*", "Fecha concreta de la sesión"),
    r("inscripciones", "asistio", "ENUM(S,N)", "NO", "", "Marca de asistencia"),
    r("comentarios", "id", "INT AI", "NO", "PK", "Comentario de sesión"),
    r("comentarios", "cliente_id", "INT", "SÍ", "FK", "→ clientes.id"),
    r("comentarios", "actividad_id", "INT", "SÍ", "FK", "→ actividades.id"),
    r("comentarios", "texto", "TEXT", "SÍ", "", "Contenido del comentario"),
    r("citas", "id", "INT AI", "NO", "PK", "Cita de fisioterapia"),
    r("citas", "cliente_id", "INT", "SÍ", "FK", "→ clientes.id"),
    r("citas", "fisio_id", "INT", "SÍ", "FK", "→ fisioterapeutas.id"),
    r("citas", "fecha", "DATETIME", "SÍ", "", "Fecha/hora de la cita"),
    r("citas", "estado", "ENUM(S,C,A,CA)", "SÍ", "", "Solicitada/Confirmada/Atendida/Cancelada"),
]

ROWS_EXTRA = [
    r("acceso_centro", "id", "INT AI", "NO", "PK", "Pase QR de acceso"),
    r("acceso_centro", "usuario_id", "INT", "NO", "FK/IDX", "Usuario que genera el QR"),
    r("acceso_centro", "tipo", "ENUM(entrada,salida)", "NO", "", "Alterna entrada/salida"),
    r("acceso_centro", "token", "CHAR(32)", "NO", "UQ", "Token del código QR"),
    r("acceso_centro", "creado_en", "DATETIME", "NO", "", "Momento de generación"),
    r("falta_asistencia", "id", "INT AI", "NO", "PK", "Falta marcada por monitor"),
    r("falta_asistencia", "cliente_id", "INT", "NO", "FK/UQ*", "→ clientes.id"),
    r("falta_asistencia", "actividad_id", "INT", "NO", "FK/UQ*", "→ actividades.id"),
    r("falta_asistencia", "fecha", "DATE", "NO", "UQ*", "Sesión en la que falta"),
    r("falta_asistencia", "monitor_id", "INT", "NO", "FK/IDX", "Monitor que registra"),
    r("solicitudes", "id", "INT AI", "NO", "PK", "Solicitud monitor→admin"),
    r("solicitudes", "monitor_id", "INT", "SÍ", "FK", "→ monitores.id"),
    r("solicitudes", "admin_id", "INT", "SÍ", "FK", "→ administradores.id"),
    r("solicitudes", "estado", "ENUM(P,A,R)", "NO", "", "Pendiente/Aprobada/Rechazada"),
    r("recuperacion_cuenta_ticket", "id", "INT AI", "NO", "PK", "Ticket email/recepción"),
    r("recuperacion_cuenta_ticket", "usuario_id", "INT", "NO", "FK", "→ usuarios.id"),
    r("recuperacion_cuenta_ticket", "tipo", "ENUM(...)", "NO", "", "correo/contrasena/reactivacion…"),
    r("recuperacion_cuenta_ticket", "codigo", "VARCHAR(16)", "NO", "", "Código de verificación"),
    r("recuperacion_cuenta_ticket", "acceso_token", "VARCHAR(64)", "NO", "UQ", "Token de acceso al ticket"),
    r("recuperacion_cuenta_ticket", "estado", "ENUM(...)", "NO", "", "pendiente/usado/cancelado/…"),
    r("feedback", "id", "INT AI", "NO", "PK", "Mensaje de contacto web"),
    r("feedback", "email", "VARCHAR(255)", "NO", "", "Email del remitente"),
    r("feedback", "mensaje", "TEXT", "NO", "", "Cuerpo del mensaje"),
    r("admin_config", "clave", "VARCHAR(64)", "NO", "PK", "Parámetro de configuración"),
    r("admin_config", "valor", "TEXT", "SÍ", "", "Valor del parámetro"),
    r("actividad_sesion_cancelada", "actividad_id+fecha", "INT+DATE", "NO", "PK", "Sesión anulada por mínimo"),
]


def main():
    doc = Document(str(DOC))
    idx = find_heading(doc, "6.6. Diccionario de datos")
    if idx is None:
        raise SystemExit("MISSING 6.6")
    clear_until_next_heading(doc, idx, next_level_max=2)
    anchor = doc.paragraphs[idx]

    # Insertar en orden inverso: último bloque primero
    # Estructura final deseada: intro, t1 title, t1, t2 title, t2, t3 title, t3, nota
    blocks = []

    def add_text(t, **kw):
        blocks.append(("text", t, kw))

    def add_table(rows):
        blocks.append(("table", rows, {}))

    add_text(
        "El diccionario de datos describe los atributos principales del esquema MySQL de Spartum "
        "(fuente: scripts/spartum_full_demo.sql y migraciones de BasedeDatos / database.php). "
        "Para cada campo se indica tipo, nulabilidad, claves y significado de negocio."
    )
    add_text("6.6.1 Usuarios y roles", bold=True, size=12)
    add_table(ROWS_USUARIOS)
    add_text("6.6.2 Planes, instalaciones, actividades y reservas", bold=True, size=12)
    add_table(ROWS_NEGOCIO)
    add_text("6.6.3 Acceso QR, faltas, solicitudes y soporte", bold=True, size=12)
    add_table(ROWS_EXTRA)
    add_text(
        "Notas: UQ* = forma parte de UNIQUE compuesta (p. ej. cliente+actividad+fecha). "
        "AI = AUTO_INCREMENT. Los ENUM se resumen; el valor exacto está en el SQL. "
        "La entidad materiales depende de salas (débil / ON DELETE CASCADE). "
        "La jerarquía de roles es 1:1 usuarios↔administradores|monitores|clientes (y fisio opcional).",
        size=10,
        italic=True,
        color=GRAY,
    )

    cursor = anchor
    # Construir hacia delante
    pending_tables = []
    for kind, payload, kw in blocks:
        if kind == "text":
            cursor = insert_after(cursor, payload, **kw)
        else:
            add_table_after(cursor, payload)
            # tras insertar tabla, el ancla para el siguiente texto debe ser el párrafo
            # que queda después de la tabla: usamos el último párrafo del doc que
            # acabamos de dejar como cursor y buscamos el siguiente hermano...
            # Más simple: re-find heading and walk to end of section content.
            # Tras add_table_after, cursor sigue siendo el párrafo anterior a la tabla.
            # El siguiente insert_after(cursor) metería ANTES de la tabla. Hay que
            # avanzar cursor al elemento siguiente a la tabla.
            # Truco: crear un párrafo vacío después de la tabla.
            tbl = cursor._element.getnext()  # debería ser w:tbl
            new_el = OxmlElement("w:p")
            if tbl is not None and tbl.tag == qn("w:tbl"):
                tbl.addnext(new_el)
            else:
                cursor._element.addnext(new_el)
            cursor = Paragraph(new_el, cursor._parent)

    try:
        doc.save(str(DOC))
        print("Saved", DOC)
        shutil.copy2(DOC, DOC_CU)
        print("Synced", DOC_CU)
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED ->", DOC_CU)


if __name__ == "__main__":
    main()

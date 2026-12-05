# -*- coding: utf-8 -*-
"""Rellena §6.1 Casos de uso y Anexo A en la memoria."""
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

DOC = Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_relleno.docx")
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


def insert_after(paragraph, text, size=12, bold=False, italic=False, color=None, bullet=False):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if bullet:
        try:
            np.style = "List Bullet"
        except Exception:
            pass
    run = np.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def fill(doc, heading, lines, next_level_max=2):
    idx = find_heading(doc, heading)
    if idx is None:
        print("MISSING", heading)
        return None
    clear_until_next_heading(doc, idx, next_level_max=next_level_max)
    anchor = doc.paragraphs[idx]
    last = anchor
    for item in reversed(lines):
        if isinstance(item, dict):
            kwargs = {k: v for k, v in item.items() if k != "t"}
            last = insert_after(anchor, item.get("t", ""), **kwargs)
        else:
            last = insert_after(anchor, item)
    return doc.paragraphs[idx]


def add_table_after_para(paragraph, headers, rows):
    # Create table at end then move after paragraph
    doc = paragraph.part.document
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        set_run_font(run, size=9, bold=True)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            set_run_font(run, size=8)
    tbl = table._tbl
    tbl.getparent().remove(tbl)
    paragraph._element.addnext(tbl)
    return table


def cu_block(lines_out, titulo, actor, descripcion, principal, alternativo, pre, post):
    lines_out.append({"t": titulo, "bold": True, "size": 12})
    lines_out.append({"t": f"Actor/es: {actor}", "size": 11})
    lines_out.append({"t": f"Descripción: {descripcion}", "size": 11})
    lines_out.append({"t": "Flujo principal:", "bold": True, "size": 11})
    for s in principal:
        lines_out.append({"t": s, "bullet": True, "size": 11})
    lines_out.append({"t": "Flujo alternativo / errores:", "bold": True, "size": 11})
    for s in alternativo:
        lines_out.append({"t": s, "bullet": True, "size": 11})
    lines_out.append({"t": f"Precondición: {pre}", "size": 11})
    lines_out.append({"t": f"Postcondición: {post}", "size": 11})


doc = Document(str(DOC))

# ---- 6.1 ----
lines = [
    "Se identifican los casos de uso a partir de los actores (cliente, monitor, administrador, fisioterapeuta y sistema de correo) y de los flujos implementados en Spartum. A continuación se presenta el catálogo (≥10) y el detalle de tres casos críticos: registro con confirmación, reserva de clase y contratación/pago de plan con Stripe. El resto se amplía en el Anexo A.",
    {"t": "6.1.1 Catálogo de casos de uso", "bold": True, "size": 12},
    "Tabla resumen (prioridad: C = crítico para el negocio / operación diaria):",
]

fill(doc, "6.1. Casos de uso (≥10; ≥3 críticos detallados)", lines)

# table after the last inserted content under 6.1
idx = find_heading(doc, "6.1. Casos de uso (≥10; ≥3 críticos detallados)")
last = doc.paragraphs[idx]
for i in range(idx + 1, len(doc.paragraphs)):
    p = doc.paragraphs[i]
    style = p.style.name if p.style else ""
    if style.startswith("Heading"):
        break
    last = p

add_table_after_para(
    last,
    ["ID", "Caso de uso", "Actor principal", "Prioridad"],
    [
        ("CU01", "Registrarse y confirmar cuenta por email", "Cliente", "C"),
        ("CU02", "Iniciar / cerrar sesión", "Todos", "C"),
        ("CU03", "Contratar plan y pagar con Stripe", "Cliente", "C"),
        ("CU04", "Reservar plaza en una clase", "Cliente", "C"),
        ("CU05", "Cancelar reserva", "Cliente", "Media"),
        ("CU06", "Generar QR de acceso al centro", "Cliente", "Media"),
        ("CU07", "Solicitar / gestionar cita de fisioterapia", "Cliente / Fisio", "Media"),
        ("CU08", "Recuperar cuenta (email o ticket recepción)", "Cliente / Admin", "C"),
        ("CU09", "Marcar falta de asistencia", "Monitor", "Media"),
        ("CU10", "CRUD de actividades y horario", "Admin", "C"),
        ("CU11", "Crear y aprobar solicitud de monitor", "Monitor / Admin", "Media"),
        ("CU12", "Gestionar salas y materiales", "Monitor", "Media"),
        ("CU13", "Responder feedback de contacto", "Admin", "Baja"),
        ("CU14", "Darse de baja / reactivar cuenta", "Cliente / Admin", "Media"),
    ],
)

# find table's following - insert more text after table by finding heading 6.1 again and appending before 6.2
# After adding table, re-find 6.1 block end and insert detail paragraphs before 6.2
idx62 = find_heading(doc, "6.2. Diagrama de casos de uso")
if idx62 is None:
    raise SystemExit("no 6.2")

# Insert detail content just before 6.2 by using paragraph before 6.2 as anchor with insert_before semantics
# We'll insert_after on the paragraph immediately preceding 6.2, building in reverse.

anchor62 = doc.paragraphs[idx62]
# Get previous sibling paragraph - use insert before 6.2 by adding to element before
# Trick: insert_after on a temp - actually insert before heading by using heading and insert with reverse order into element before

detail = []
detail.append({"t": "6.1.2 Casos de uso críticos (detalle)", "bold": True, "size": 12})

cu_block(
    detail,
    "CU01 — Registrarse y confirmar cuenta por email",
    "Cliente (visitante no autenticado); Sistema de correo (SMTP)",
    "Permite a un nuevo socio crear cuenta con DNI/email/contraseña, recibir un correo de confirmación y activar el acceso antes del primer login.",
    [
        "El usuario accede a la pantalla de registro / alta.",
        "Introduce DNI/NIE, datos personales, email, teléfono y contraseña (política de complejidad).",
        "El sistema valida en frontend y backend (formato DNI, email, clave fuerte, unicidad).",
        "Se crea el usuario + fila de cliente; email_confirmado=0 y se genera token de confirmación.",
        "El sistema envía correo SMTP con enlace de confirmación (UsuarioControlador + mail_smtp.php).",
        "El usuario abre el enlace (/confirmar-cuenta?token=…).",
        "El sistema marca la cuenta como confirmada y permite el login posterior.",
    ],
    [
        "Datos inválidos o DNI/email ya existentes → mensaje de error y no se crea la cuenta.",
        "Fallo SMTP → se informa del problema de envío (incidente documentado en §12.1).",
        "Token inexistente/caducado → error y redirección a login.",
        "Intento de login sin confirmar → rechazo con aviso de revisar el correo.",
    ],
    "El visitante no tiene sesión activa; el servicio SMTP está configurado.",
    "Existe un usuario cliente con email confirmado (o pendiente si aún no ha pulsado el enlace) y queda registro auditable del alta.",
)

cu_block(
    detail,
    "CU04 — Reservar plaza en una clase",
    "Cliente",
    "El socio con plan activo reserva plaza en una sesión concreta (actividad + fecha), respetando aforo, cupo semanal del plan y reglas de cancelación por mínimo.",
    [
        "El cliente autenticado entra en /usuario/actividades y elige actividad y fecha de sesión.",
        "Confirma la inscripción (POST /usuario/inscripciones/apuntarse).",
        "ReservaActividadServicio comprueba: sesión válida, plan activo, cupo semanal, no duplicado, plazas libres, sesión no cancelada por mínimo, horario futuro.",
        "Se inserta la inscripción en BD.",
        "Se envía correo de «Confirmación de reserva».",
        "Se muestra mensaje de éxito y se puede consultar la sesión/comentarios.",
    ],
    [
        "Sin plan activo / pago al día → error orientando a contratar plan.",
        "Sesión llena, ya inscrito, fecha inválida o clase ya empezada → mensaje informativo/error.",
        "Sesión cancelada por no alcanzar el mínimo (≥5) → no permite reservar.",
        "Fallo al enviar correo → la reserva puede quedar hecha; el error se registra en log.",
    ],
    "Cliente autenticado con rol cliente, email confirmado y suscripción activa.",
    "Nueva fila en inscripciones; plazas ocupadas actualizadas; correo de confirmación intentado.",
)

cu_block(
    detail,
    "CU03 — Contratar plan y pagar con Stripe",
    "Cliente; pasarela Stripe (sistema externo)",
    "Permite contratar un plan del catálogo pagando de forma segura sin que Spartum almacene datos de tarjeta.",
    [
        "El cliente autenticado accede a /pago y visualiza el catálogo de suscripciones activas (y ofertas vigentes).",
        "Selecciona un plan y confirma el pago.",
        "El frontend llama a POST /pago/crear-intento (JSON) con subscripcion_id.",
        "PagoControlador verifica rol cliente y que no exista ya un plan activo.",
        "Se crea un PaymentIntent / sesión de pago con la API Stripe (clave secreta en .env).",
        "El cliente completa el pago en la UI Stripe.",
        "Tras éxito (/pago/exito) se registra cliente_subscripcion activa y, si procede, método de pago asociado.",
    ],
    [
        "No autenticado o no es cliente → error JSON / redirección a login.",
        "Ya tiene plan activo → no permite contratar otro hasta vencimiento/gestión en centro.",
        "Plan inexistente, inactivo u oferta caducada → error.",
        "Pago cancelado (/pago/cancelado) → no se activa suscripción.",
        "Clave Stripe mal configurada → fallo controlado en servidor.",
    ],
    "Cliente con sesión válida y sin suscripción activa concurrente.",
    "Queda una cliente_subscripcion en estado activo ligada al plan pagado; el cobro queda en Stripe.",
)

detail.append(
    {
        "t": "Los casos CU02, CU05–CU14 se documentan con el mismo formato en el Anexo A. El diagrama de casos de uso global se incluye en §6.2.",
        "italic": True,
        "size": 11,
        "color": GRAY,
    }
)

# Insert detail blocks before 6.2 (reverse order)
for item in reversed(detail):
    if isinstance(item, dict):
        kwargs = {k: v for k, v in item.items() if k != "t"}
        # insert before 6.2: add previous sibling
        new_el = OxmlElement("w:p")
        anchor62._element.addprevious(new_el)
        np = Paragraph(new_el, anchor62._parent)
        if kwargs.get("bullet"):
            try:
                np.style = "List Bullet"
            except Exception:
                pass
        run = np.add_run(item.get("t", ""))
        set_run_font(
            run,
            size=kwargs.get("size", 12),
            bold=kwargs.get("bold", False),
            italic=kwargs.get("italic", False),
            color=kwargs.get("color"),
        )
        np.paragraph_format.space_after = Pt(4)
        np.paragraph_format.line_spacing = 1.15
    else:
        new_el = OxmlElement("w:p")
        anchor62._element.addprevious(new_el)
        np = Paragraph(new_el, anchor62._parent)
        run = np.add_run(item)
        set_run_font(run, size=12)
        np.paragraph_format.space_after = Pt(4)

# ---- Anexo A ----
anexo = []
anexo.append(
    "Ampliación de casos de uso no detallados en §6.1.2. Misma plantilla: actor, descripción, flujo principal, alternativo, pre/post."
)

cu_block(
    anexo,
    "CU02 — Iniciar / cerrar sesión",
    "Admin, Monitor, Cliente o Fisioterapeuta",
    "Autenticación por email o DNI + contraseña; asignación de rol en sesión y redirección al panel correspondiente. Logout destruye la sesión.",
    [
        "El usuario abre /login e introduce identificador y clave.",
        "El sistema valida credenciales (password_verify) y estado de bloqueo.",
        "Si es cliente, exige email confirmado.",
        "Se regenera el id de sesión y se guarda usuario_id, email, nombre y rol (admin > monitor > fisio > cliente).",
        "Redirección a /inicioAdmin, /inicioMonitor, /fisio o /inicioUsuario.",
        "Logout limpia $_SESSION y la cookie de sesión.",
    ],
    [
        "Credenciales incorrectas; cuenta baneada (P) o de baja (T); email no confirmado; timeout por inactividad posterior.",
        "Si la contraseña es débil o ha caducado la rotación, puede forzar cambio de clave.",
    ],
    "Usuario existente en BD.",
    "Sesión autenticada con rol correcto, o sesión destruida tras logout.",
)

cu_block(
    anexo,
    "CU05 — Cancelar reserva",
    "Cliente",
    "Elimina una inscripción propia futura/gestionable desde mis inscripciones.",
    [
        "El cliente entra en mis inscripciones.",
        "Selecciona cancelar sobre una inscripción.",
        "El servicio comprueba plan activo y ownership; borra/anula la inscripción.",
    ],
    ["Sin plan activo o inscripción ajena/ inválida → error."],
    "Cliente con sesión y reserva existente.",
    "La plaza queda liberada.",
)

cu_block(
    anexo,
    "CU06 — Generar QR de acceso al centro",
    "Cliente",
    "Genera un token QR de entrada o salida según el último acceso registrado (acceso_centro).",
    [
        "El cliente abre el panel de acceso (/usuario/acceso).",
        "Solicita generar código.",
        "El sistema calcula tipo (entrada/salida), crea token de 32 hex y lo muestra/enlaza.",
    ],
    ["Sin sesión cliente → redirige a login."],
    "Cliente autenticado.",
    "Nueva fila en acceso_centro con token único.",
)

cu_block(
    anexo,
    "CU07 — Solicitar / gestionar cita de fisioterapia",
    "Cliente (plan con fisio=S); Fisioterapeuta",
    "El socio solicita cita; el fisio confirma o gestiona desde su panel.",
    [
        "Cliente con plan fisio elige fisio/fecha/hora disponible (AJAX horas).",
        "Se crea cita en estado pendiente/solicitada.",
        "El fisio ve la cita en /fisio/citas y la confirma.",
    ],
    ["Sin plan fisio; hueco ocupado; cancelación por el cliente."],
    "Cliente con suscripción que incluye fisioterapia; fisio con usuario vinculado.",
    "Cita registrada y, tras confirmación, visible como confirmada.",
)

cu_block(
    anexo,
    "CU08 — Recuperar cuenta (email o ticket recepción)",
    "Cliente; Administrador (recepción)",
    "Permite restablecer acceso olvidando email/contraseña mediante enlace SMTP o ticket con código en recepción.",
    [
        "El usuario elige recuperación por email o flujo por DNI/teléfono → ticket.",
        "Si email: se envía enlace de restablecimiento con token caducable.",
        "Si ticket: recepción/admin puede enviar correo con código o cerrar ticket.",
        "El usuario define nueva contraseña en /restablecer-contrasena.",
    ],
    ["SMTP fallido; código incorrecto/intentos agotados; ticket caducado."],
    "Usuario existente; SMTP operativo para la vía email.",
    "Contraseña actualizada o ticket resuelto/cerrado.",
)

cu_block(
    anexo,
    "CU09 — Marcar falta de asistencia",
    "Monitor",
    "Registra que un cliente no asistió a una sesión (falta_asistencia).",
    [
        "El monitor consulta sus clases / listado de inscritos.",
        "Marca falta para cliente+actividad+fecha.",
        "El sistema guarda el registro (único por sesión) asociado al monitor.",
    ],
    ["Sesión/cliente no válidos; falta ya registrada."],
    "Monitor autenticado e inscripción existente en esa sesión.",
    "Fila en falta_asistencia; visible en historial del cliente.",
)

cu_block(
    anexo,
    "CU10 — CRUD de actividades y horario",
    "Administrador",
    "Alta, edición y baja de actividades (monitor, sala, plazas, días, recurrente).",
    [
        "Admin entra en gestionar actividades.",
        "Crea/edita campos y días (actividad_dias).",
        "Si cambia horario relevante, pueden anularse reservas y notificarse por email.",
    ],
    ["Validación de fechas; conflictos; fallo de notificación."],
    "Admin autenticado; monitores/salas existentes si se asignan.",
    "Catálogo de actividades actualizado.",
)

cu_block(
    anexo,
    "CU11 — Crear y aprobar solicitud de monitor",
    "Monitor; Administrador",
    "El monitor crea una solicitud; el admin la aprueba o rechaza.",
    [
        "Monitor rellena tipo/descripción y envía (estado P).",
        "Admin revisa en verSolicitudes y aprueba/rechaza (A/R) con fecha de revisión.",
    ],
    ["Sin permisos; solicitud ya revisada."],
    "Monitor y admin autenticados.",
    "Solicitud con estado final y trazabilidad.",
)

cu_block(
    anexo,
    "CU12 — Gestionar salas y materiales",
    "Monitor",
    "CRUD de salas (nombre, color, capacidad) y materiales dependientes de cada sala.",
    [
        "Monitor lista salas; crea/edita/elimina.",
        "Entra en materiales de una sala y gestiona inventario (estado B/M).",
    ],
    ["Eliminar sala con dependencias; datos inválidos."],
    "Monitor autenticado.",
    "Inventario coherente con el modelo salas→materiales.",
)

cu_block(
    anexo,
    "CU13 — Responder feedback de contacto",
    "Administrador; visitante (origen del mensaje)",
    "El admin responde un mensaje de contacto y el sistema envía la respuesta por email al remitente.",
    [
        "Visitante envía formulario /contacto.",
        "Admin abre el mensaje y escribe respuesta.",
        "Se envía correo SMTP con la respuesta y se confirma en pantalla.",
    ],
    ["SMTP fallido; email inválido."],
    "Existe feedback pendiente; SMTP configurado.",
    "Remitente recibe respuesta por correo.",
)

cu_block(
    anexo,
    "CU14 — Darse de baja / reactivar cuenta",
    "Cliente; Admin (reactivación vía ticket)",
    "El cliente solicita baja; la cuenta queda bloqueada. La reactivación puede hacerse con código de ticket.",
    [
        "Cliente confirma baja en /darse-de-baja.",
        "El sistema aplica bloqueo T/P según flujo.",
        "Para reactivar, se usa ticket/código y verificación.",
    ],
    ["Cuenta ya bloqueada; código inválido."],
    "Cliente autenticado (baja) o con ticket válido (reactivación).",
    "Estado de bloqueo actualizado; sesión invalidada si procede.",
)

fill(doc, "Anexo A. Casos de uso detallados", anexo, next_level_max=2)

# Also brief 6.2 pointer
fill(
    doc,
    "6.2. Diagrama de casos de uso",
    [
        "El diagrama de casos de uso agrupa los CU01–CU14 por actor (Cliente, Monitor, Administrador, Fisioterapeuta) y sus relaciones include/extend más relevantes (p. ej. reservar include comprobar plan activo; recuperar cuenta extend email o ticket).",
        "Se incluirá la captura/diagrama UML en el Anexo B. Mientras tanto, el catálogo de §6.1.1 sirve como inventario completo de interacciones.",
        {"t": "[Pendiente: pegar imagen del diagrama UML de casos de uso exportado desde la herramienta de modelado.]", "italic": True, "color": GRAY, "size": 11},
    ],
)

out = DOC
try:
    doc.save(str(out))
    print("OK", out)
except PermissionError:
    alt = DOC.with_name("Memoria_Spartum_cu.docx")
    doc.save(str(alt))
    print("OK alt", alt)

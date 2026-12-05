# -*- coding: utf-8 -*-
"""Genera E/R preciso e actualiza la memoria con datos del autor."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOCS = ROOT / "docs"
DOC = DOCS / "Memoria_Spartum_relleno.docx"
# Si el relleno no existe, partir del original
if not DOC.exists():
    DOC = DOCS / "Memoria_Spartum.docx"
ER_PNG = DOCS / "diagrama_ER_Spartum.png"
GEN_JPG = Path(r"C:\Users\anton\.cursor\projects\c-xampp-htdocs-proyecto-gym\assets\spartum_er_diagrama.jpg")

FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)
ASK = RGBColor(0xB4, 0x5F, 0x06)


# ---------- ER diagram (Pillow) ----------
def make_er():
    W, H = 2200, 1500
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    try:
        font_t = ImageFont.truetype("arial.ttf", 18)
        font_s = ImageFont.truetype("arial.ttf", 13)
        font_h = ImageFont.truetype("arialbd.ttf", 22)
    except OSError:
        font_t = ImageFont.load_default()
        font_s = font_t
        font_h = font_t

    boxes = {
        "usuarios": (900, 40, ["id PK", "DNI UQ", "email UQ", "clave", "bloqueo_*", "email_confirmado"]),
        "administradores": (200, 40, ["id PK", "usuario_id FK 1:1", "nivel_acceso"]),
        "monitores": (1600, 40, ["id PK", "usuario_id FK 1:1", "especialidad"]),
        "clientes": (200, 280, ["id PK", "usuario_id FK 1:1", "metodo_pago"]),
        "fisioterapeutas": (1600, 280, ["id PK", "usuario_id FK", "nombre", "especialidad"]),
        "acceso_centro": (900, 280, ["id PK", "usuario_id FK", "tipo E/S", "token QR UQ", "creado_en"]),
        "recuperacion_cuenta_ticket": (520, 280, ["id PK", "usuario_id FK", "tipo", "codigo", "token", "estado"]),
        "subscripciones": (1600, 520, ["id PK", "nombre", "precio", "n_clases", "fisio S/N"]),
        "cliente_subscripcion": (900, 520, ["id PK", "cliente_id FK", "subscripcion_id FK", "estado"]),
        "salas": (200, 760, ["id PK", "nombre", "color", "capacidad"]),
        "materiales": (40, 1000, ["id PK", "sala_id FK", "nombre", "estado"]),
        "actividades": (900, 760, ["id PK", "monitor_id FK", "sala_id FK", "plazas", "recurrente"]),
        "actividad_dias": (900, 1000, ["actividad_id FK", "dia_semana", "PK compuesta N:M"]),
        "inscripciones": (1300, 1000, ["id PK", "cliente_id", "actividad_id", "fecha_ocurrencia", "asistio"]),
        "falta_asistencia": (1700, 1000, ["id PK", "cliente_id", "actividad_id", "fecha", "monitor_id"]),
        "comentarios": (500, 1000, ["id PK", "cliente_id", "actividad_id", "texto"]),
        "citas": (1600, 760, ["id PK", "cliente_id FK", "fisio_id FK", "fecha", "estado"]),
        "solicitudes": (40, 760, ["id PK", "monitor_id", "admin_id", "estado P/A/R"]),
        "feedback": (40, 520, ["id PK", "nombre", "email", "asunto", "mensaje"]),
        "actividad_sesion_cancelada": (500, 1240, ["actividad_id+fecha PK", "inscritos", "minimo"]),
        "admin_config": (1300, 1240, ["clave PK", "valor"]),
    }

    highlight = {"acceso_centro", "falta_asistencia"}
    centers = {}

    def draw_box(name, x, y, fields):
        pad = 8
        line_h = 18
        title_h = 28
        bw = 280
        bh = title_h + pad + line_h * len(fields) + pad
        border = (196, 92, 38) if name in highlight else (40, 40, 40)
        fill = (255, 248, 240) if name in highlight else (245, 245, 245)
        draw.rounded_rectangle([x, y, x + bw, y + bh], radius=8, outline=border, width=3, fill=fill)
        draw.rectangle([x, y, x + bw, y + title_h], fill=border)
        draw.text((x + 10, y + 4), name, fill="white", font=font_t)
        for i, f in enumerate(fields):
            draw.text((x + 10, y + title_h + pad + i * line_h), f, fill=(20, 20, 20), font=font_s)
        centers[name] = (x + bw // 2, y + bh // 2)
        return centers[name]

    for name, (x, y, fields) in boxes.items():
        draw_box(name, x, y, fields)

    def link(a, b, label, color=(80, 80, 80)):
        if a not in centers or b not in centers:
            return
        x1, y1 = centers[a]
        x2, y2 = centers[b]
        draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
        mx, my = (x1 + x2) // 2, (y1 + y2) // 2
        draw.text((mx + 4, my - 10), label, fill=color, font=font_s)

    # relaciones principales
    link("usuarios", "administradores", "1:1")
    link("usuarios", "monitores", "1:1")
    link("usuarios", "clientes", "1:1")
    link("usuarios", "fisioterapeutas", "1:1/0..1")
    link("usuarios", "acceso_centro", "1:N  QR")
    link("usuarios", "recuperacion_cuenta_ticket", "1:N")
    link("clientes", "cliente_subscripcion", "1:N")
    link("subscripciones", "cliente_subscripcion", "1:N")
    link("clientes", "inscripciones", "1:N")
    link("actividades", "inscripciones", "1:N")
    link("actividades", "actividad_dias", "1:N")
    link("actividades", "comentarios", "1:N")
    link("actividades", "falta_asistencia", "1:N")
    link("clientes", "falta_asistencia", "1:N")
    link("monitores", "falta_asistencia", "1:N")
    link("monitores", "actividades", "1:N")
    link("salas", "actividades", "1:N")
    link("salas", "materiales", "1:N debil")
    link("clientes", "citas", "1:N")
    link("fisioterapeutas", "citas", "1:N")
    link("monitores", "solicitudes", "1:N")
    link("administradores", "solicitudes", "1:N")
    link("actividades", "actividad_sesion_cancelada", "1:N")

    draw.text((40, 20), "Spartum — Modelo Entidad-Relacion (esquema real)", fill=(30, 30, 30), font=font_h)
    draw.text((40, H - 40), "Naranja: tablas nuevas destacadas (QR acceso_centro, falta_asistencia). Cardinalidades orientativas.", fill=(100, 100, 100), font=font_s)
    img.save(ER_PNG, "PNG")
    print("ER ->", ER_PNG)


# ---------- Word helpers ----------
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
    np.paragraph_format.space_after = Pt(6)
    np.paragraph_format.line_spacing = 1.15
    return np


def fill(doc, heading, lines, next_level_max=2):
    idx = find_heading(doc, heading)
    if idx is None:
        print("MISSING", heading)
        return
    clear_until_next_heading(doc, idx, next_level_max=next_level_max)
    anchor = doc.paragraphs[idx]
    for item in reversed(lines):
        if isinstance(item, dict):
            kwargs = {k: v for k, v in item.items() if k != "t"}
            insert_after(anchor, item.get("t", ""), **kwargs)
        else:
            insert_after(anchor, item)


def insert_image_after_heading(doc, heading, image_path, width_in=6.3):
    idx = find_heading(doc, heading)
    if idx is None or not Path(image_path).exists():
        return
    # find last para of section
    last = doc.paragraphs[idx]
    for i in range(idx + 1, len(doc.paragraphs)):
        p = doc.paragraphs[i]
        style = p.style.name if p.style else ""
        if style.startswith("Heading"):
            break
        last = p
    new_el = OxmlElement("w:p")
    last._element.addnext(new_el)
    np = Paragraph(new_el, last._parent)
    run = np.add_run()
    run.add_picture(str(image_path), width=Inches(width_in))
    np.paragraph_format.space_after = Pt(8)


def replace_exact(doc, old, new):
    for p in doc.paragraphs:
        if p.text.strip() == old:
            align = p.alignment
            for r in p.runs:
                r.text = ""
            if p.runs:
                p.runs[0].text = new
                set_run_font(p.runs[0], size=12)
            else:
                run = p.add_run(new)
                set_run_font(run, size=12)
            p.alignment = align


make_er()
# copy AI image as complementary visual if present
if GEN_JPG.exists():
    dest = DOCS / "diagrama_ER_Spartum_visual.jpg"
    dest.write_bytes(GEN_JPG.read_bytes())
    print("visual ER ->", dest)

doc = Document(str(DOC))

# Portada
replace_exact(doc, "Autor: Antonio Jesús Sánchez Mora", "Autor: Antonio Jesús Sánchez Mora")
replace_exact(doc, "Centro: [Nombre del centro]", "Centro: IES La Arboleda (Lepe, Huelva)")
replace_exact(doc, "URL despliegue: [dominio]", "URL despliegue: https://antoniojesusmora.helioho.st")
replace_exact(doc, "Repositorio: [GitHub]", "Repositorio: https://github.com/Antonio2403/proyecto-gym.git")
replace_exact(doc, "Gestión de tareas: [Trello]", "Gestión de tareas: [Trello — pendiente URL si aplica]")

# Also try generic placeholders still present
replace_exact(doc, "Autor: [Nombre y apellidos]", "Autor: Antonio Jesús Sánchez Mora")

fill(doc, "1.1. Introducción y justificación", [
    "Spartum es una aplicación web orientada a la gestión integral de un gimnasio o centro deportivo. El sistema centraliza en una sola plataforma la administración de socios, planes de suscripción, horarios de actividades, reservas, monitores, salas, materiales, fisioterapia, control de acceso mediante códigos QR y comunicación por correo electrónico.",
    "En muchos centros la gestión cotidiana sigue repartida entre hojas de cálculo, mensajería informal y herramientas desconectadas entre sí. Eso provoca errores de plazas, falta de trazabilidad en bajas o recuperaciones de cuenta, y una experiencia irregular para el socio.",
    "La elección del dominio no es casual: el autor practica deporte con regularidad y acude al gimnasio, de modo que conoce el entorno real (horarios, reservas, cuotas, trato con monitores). El proyecto combina esa motivación personal —el deporte como hábito y vía de superación— con los conocimientos técnicos del ciclo DAW para digitalizar procesos que, en la práctica, suelen ser manuales o fragmentados.",
    "La solución resultante es una web responsive multirol, desplegada en internet, con flujos automatizados (confirmación de registro, reservas, cancelaciones por mínimo de asistencia, tickets de recuperación, pagos con Stripe y avisos por email).",
])

fill(doc, "1.2. Tipo de organización", [
    "El contexto del sistema es una empresa privada del sector deportivo / fitness. Spartum modela un gimnasio ficticio ubicado en Lepe (Huelva), en el mismo entorno geográfico del centro educativo IES La Arboleda.",
    "La organización ofrece clases dirigidas, planes de cuota mensual/periodicos y, en planes concretos, servicio de fisioterapia. Los actores internos son administración, monitores y fisioterapeutas; el cliente final es el socio registrado.",
    "No se trata de una administración pública ni de una ONG, sino de un negocio B2C de servicios deportivos.",
])

fill(doc, "1.7. Estudio de aplicaciones similares", [
    "Para situar Spartum en el mercado se comparan dos referencias: Synergym (cadena/app conocida por el autor en el ámbito fitness) y Trainingym (software de gestión para centros deportivos).",
    {"t": "Synergym", "bold": True},
    "Orientada a la experiencia del socio en una red de gimnasios: reservas de clases, acceso a instalaciones y seguimiento de la actividad desde app/web. Destaca la usabilidad para el usuario final y la integración con el día a día del centro. Como producto de cadena, no es un panel genérico «para montar tu propio gym», sino una plataforma cerrada al ecosistema Synergym.",
    {"t": "Trainingym", "bold": True},
    "Software de gestión para centros: control de socios, cuotas, reservas, comunicación y operación del club. Cubre muchos módulos profesionales (CRM, accesos, agenda). Su alcance comercial es amplio y suele requerir contratación/licencia; la personalización profunda queda limitada al proveedor.",
    {"t": "Conclusión / aportación de Spartum", "bold": True},
    "Spartum no pretende competir en escala comercial, sino demostrar un desarrollo a medida académico: roles admin/monitor/cliente/fisio, CRUD propios, pagos Stripe, tickets de recuperación en recepción, QR de entrada/salida, faltas de asistencia, cancelación automática por mínimo y correos SMTP propios en HelioHost. Frente a Synergym aporta control total del código y del modelo de datos; frente a Trainingym, una solución más acotada pero completamente documentada y desplegable por el propio desarrollador.",
])

fill(doc, "4.1. Viabilidad técnica", [
    "Tecnológicamente el proyecto es viable con el stack DAW habitual: PHP ≥ 8.1, MySQL, Tailwind, Composer (Bramus Router, PHPMailer, Stripe, phpdotenv).",
    "El despliegue real en HelioHost (https://antoniojesusmora.helioho.st) demuestra que la aplicación funciona en internet y es accesible desde distintos dispositivos. El propio hosting actúa también como servidor de correo SMTP, requisito clave para registro, reservas y recuperación de cuenta.",
    "El código incluye migraciones idempotentes (database.php), lo que facilita instalar o actualizar el esquema en el servidor sin scripts manuales frágiles.",
])

fill(doc, "4.2. Viabilidad económica (tabla de costes)", [
    "Costes aproximados del despliegue utilizado:",
    {"t": "Hosting HelioHost: pago único de unos 5 € (plan económico). Incluye alojamiento web y servicio de correo.", "bullet": True},
    {"t": "Dominio/subdominio: antoniojesusmora.helioho.st (incluido en el servicio HelioHost).", "bullet": True},
    {"t": "Stripe: sin coste fijo de desarrollo; comisiones solo sobre pagos reales (en pruebas se usa modo test).", "bullet": True},
    {"t": "Desarrollo: recurso propio del alumno (sin nómina externa).", "bullet": True},
    "Conclusión económica: el coste de puesta en marcha es muy bajo frente al valor funcional demostrado, lo que hace el proyecto viable para un centro pequeño o como prototipo comercializable.",
])

fill(doc, "4.3. Comparativa de al menos 2 proveedores de hosting", [
    {"t": "HelioHost (elegido): coste muy reducido (~5 € pago único en la modalidad usada), incluye correo, suficiente para un proyecto DAW y demos públicas. Limitación: menos control root y, en el caso del correo, dependencias de configuración del proveedor (véase §12.1).", "bullet": True},
    {"t": "Alternativa típica (p. ej. Hostinger / hosting compartido comercial ~3–8 €/mes): más paneles «guiados» y soporte comercial continuo, pero coste recurrente anual superior. Útil si se necesita más rendimiento o dominios propios premium.", "bullet": True},
    "Se selecciona HelioHost por adecuación al presupuesto académico, presencia pública y correo integrado.",
])

fill(doc, "4.4. Financiación / ayudas posibles", [
    "Aunque el coste actual es mínimo, una evolución profesional podría financiarse con: recursos propios del centro deportivo; ayudas autonómicas/estatales a digitalización de pymes; o fondos europeos de transformación digital para pequeños negocios. Con ~5 € de hosting el proyecto ya es autosostenible en fase prototipo.",
])

fill(doc, "4.5. Viabilidad legal (RGPD, WCAG 2.1, PRL)", [
    "El sistema trata datos personales (DNI, email, teléfono, historial de reservas/faltas). Debe informarse al socio (política de privacidad), recabar consentimiento de cookies y aplicar medidas de seguridad (hash de contraseñas, CSRF, control de roles). Se contempla accesibilidad web (WCAG 2.1) en diseño responsive y pruebas multi-dispositivo, y se referencia PRL en el uso habitual de pantallas/puestos de trabajo del personal del centro. El detalle se amplía en el Anexo G.",
])

fill(doc, "4.7. Tendencias tecnológicas", [
    "Spartum se alinea con tendencias de digitalización del fitness: reservas online, pagos electrónicos, acceso con códigos QR, notificaciones por email y paneles multirol. Enfoque web responsive (móvil-first en la práctica del socio) frente a depender solo de app nativa.",
])

fill(doc, "4.8. Alternativas de solución y selección", [
    {"t": "A) Seguir con procesos manuales / Excel: coste bajo pero errores y poca trazabilidad.", "bullet": True},
    {"t": "B) Contratar SaaS (Synergym/Trainingym u otros): rápido, pero dependencia de licencia y menos control académico del código.", "bullet": True},
    {"t": "C) Desarrollar Spartum a medida (elegida): control total, cumple RA del módulo, despliegue propio y documentación completa.", "bullet": True},
])

fill(doc, "4.9. Conclusión de viabilidad", [
    "El proyecto es viable técnica, económica, operativa y legalmente a escala de prototipo/centro pequeño. Evidencias: repositorio GitHub activo, aplicación publicada en HelioHost y cobertura funcional amplia (roles, CRUD, Stripe, QR, faltas, correos).",
])

fill(doc, "5.5. Control de versiones en GitHub", [
    "Repositorio: https://github.com/Antonio2403/proyecto-gym.git",
    "Se utiliza GitHub para control de versiones del código fuente, con commits frecuentes a lo largo del desarrollo. La organización por ramas y revisiones se describe como parte de la metodología de trabajo del proyecto.",
])

fill(doc, "6.5. Modelo entidad-relación", [
    "El esquema se genera y evoluciona en app/modelos/database.php (creación inicial + ensureSchemaUpgrades idempotente). Incluye, entre otras, las tablas de faltas de asistencia y de acceso por QR, incorporadas en fases posteriores del desarrollo.",
    {"t": "Núcleo de usuarios/roles: usuarios, administradores, monitores, clientes, fisioterapeutas (1:1 / 0..1).", "bullet": True},
    {"t": "Operación del gym: salas, materiales (dependiente de sala), actividades, actividad_dias (N:M días), inscripciones, comentarios, solicitudes.", "bullet": True},
    {"t": "Comercial: subscripciones, cliente_subscripcion; citas de fisioterapia.", "bullet": True},
    {"t": "Nuevas / destacadas: acceso_centro (token QR entrada/salida), falta_asistencia (cliente–actividad–fecha–monitor), actividad_sesion_cancelada, recuperacion_cuenta_ticket, admin_config, feedback.", "bullet": True},
    "El modelo cumple ≥8 tablas, relaciones 1:N, N:M, 1:1, entidad débil/dependiente (materiales) y jerarquía de roles sobre usuarios, con normalización orientada a 3FN.",
    "Diagrama E/R generado a partir del esquema real (archivo docs/diagrama_ER_Spartum.png):",
])
insert_image_after_heading(doc, "6.5. Modelo entidad-relación", ER_PNG)

fill(doc, "7.9. Configuración SMTP, base de datos y hosting (sin secretos)", [
    "Hosting: HelioHost — URL pública https://antoniojesusmora.helioho.st",
    "Correo: el mismo proveedor actúa como servidor SMTP. Variables de entorno MAIL_HOST, MAIL_PORT, MAIL_USERNAME, MAIL_PASSWORD, MAIL_ENCRYPTION, MAIL_FROM_* (valores secretos no se incluyen en la memoria).",
    "Base de datos: MySQL del hosting; credenciales en .env/env (excluidas de Git). Al conectar, BasedeDatos asegura tablas y upgrades.",
    "Código de envío: core/helpers/mail_smtp.php (PHPMailer).",
])

fill(doc, "9.6. Cumplimiento del pliego (app pública, CRUD, roles)", [
    "Aplicación desplegada en dominio/subdominio público HelioHost. CRUD implementados (clientes, monitores, planes, actividades, salas/materiales, fisioterapeutas, etc.). Roles admin, monitor, cliente y fisioterapeuta operativos. Repositorio: https://github.com/Antonio2403/proyecto-gym.git",
])

fill(doc, "12.1. Correos / SMTP", [
    {"t": "INC-01 — Rebote de correos con Gmail y configuración SMTP en HelioHost", "bold": True},
    {"t": "Fecha / fase: desarrollo e integración de notificaciones (registro, reservas, recuperación, etc.).", "bullet": True},
    {"t": "Síntoma: los mensajes no llegaban correctamente; Gmail rebotaba o rechazaba el envío cuando la configuración SMTP/archivos de correo del hosting no estaban preparados.", "bullet": True},
    {"t": "Impacto: bloqueaba requisitos críticos (confirmación de cuenta, recuperación, avisos de reserva/cancelación) y la demostración pública del sistema.", "bullet": True},
    {"t": "Causa raíz: en HelioHost la configuración de correo requiere ajustes a nivel de servidor/archivos del proveedor. El alumno no tenía permisos para completar esa configuración por sí mismo.", "bullet": True},
    {"t": "Intentos fallidos: probar envío asumiendo solo variables MAIL_* en la aplicación, sin el respaldo de configuración del host; uso de escenarios que acababan en rechazo por Gmail.", "bullet": True},
    {"t": "Solución aplicada: contactar con los administradores de HelioHost para que configuraran los archivos/servicios de correo necesarios. Tras su intervención, PHPMailer (mail_smtp.php) pudo enviar usando el SMTP del propio hosting (que además justifica el pago único del plan).", "bullet": True},
    {"t": "Archivos / configs (sin secretos): core/helpers/mail_smtp.php; variables MAIL_* en .env; panel/ajustes de correo HelioHost gestionados por administración del proveedor.", "bullet": True},
    {"t": "Prevención futura: documentar en el manual de despliegue el requisito de SMTP operativo antes de probar registros; validar con un correo de prueba; preferir proveedores que permitan configurar SPF/DKIM o solicitar soporte temprano.", "bullet": True},
    "Aprendizaje: en producción el envío de email no es solo código PHPMailer; depende de permisos y reputación del servidor. Para un proyecto DAW, HelioHost resolvió hosting+correo, pero exigió coordinación con el soporte del proveedor.",
])

fill(doc, "11. Riesgos y prevención", [
    "Principales riesgos identificados durante el proyecto:",
], next_level_max=1)

# Fix riesgos table area - fill 11 content via subsections already exist
fill(doc, "11.1. Plan de copias de seguridad", [
    "Copia periódica de la base de datos MySQL del hosting (export SQL) y del código en GitHub. Ante caída del servicio HelioHost, el repositorio permite redesplegar en otro proveedor; los secretos (.env) se custodian fuera de Git.",
])

# Update riesgos intro by clearing heading 11 only partially - already did next_level_max=1 which may wipe 11.1
# Re-fill 11.1 again after
fill(doc, "11. Riesgos y prevención", [
    {"t": "R1 — Fallo SMTP / rechazo por Gmail: impacto alto en registro y recuperación. Mitigación: SMTP HelioHost configurado por admins + pruebas de envío (véase §12.1).", "bullet": True},
    {"t": "R2 — Caída o límites del hosting: impacto medio. Mitigación: código en GitHub, esquema autoinstalable, posibilidad de migrar.", "bullet": True},
    {"t": "R3 — Pérdida de datos: impacto alto. Mitigación: backups SQL periódicos + control de versiones del código.", "bullet": True},
    {"t": "R4 — Incidencias Stripe (claves/test): impacto medio. Mitigación: modo test en desarrollo y claves solo en .env.", "bullet": True},
], next_level_max=2)

fill(doc, "11.1. Plan de copias de seguridad", [
    "Copia periódica de la base de datos MySQL del hosting (export SQL) y del código en GitHub. Ante caída del servicio HelioHost, el repositorio permite redesplegar en otro proveedor; los secretos (.env) se custodian fuera de Git.",
])

out = DOCS / "Memoria_Spartum_relleno.docx"
try:
    doc.save(str(out))
    print("OK doc", out)
except PermissionError:
    out2 = DOCS / "Memoria_Spartum_actualizada.docx"
    doc.save(str(out2))
    print("OK doc (alt)", out2)

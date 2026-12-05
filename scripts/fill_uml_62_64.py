# -*- coding: utf-8 -*-
"""Genera diagramas UML (§6.2 casos de uso, §6.4 dos secuencias) y actualiza la memoria."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOCS = ROOT / "docs"
DOC = DOCS / "Memoria_Spartum_relleno.docx"
DOC_CU = DOCS / "Memoria_Spartum_cu.docx"

UC_PNG = DOCS / "diagrama_casos_uso_Spartum.png"
SEQ_RESERVA = DOCS / "secuencia_CU04_reserva.png"
SEQ_PAGO = DOCS / "secuencia_CU03_pago_stripe.png"

FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)


def fonts(sizes=(14, 12, 16)):
    out = []
    for s in sizes:
        try:
            out.append(ImageFont.truetype("arial.ttf", s))
        except OSError:
            out.append(ImageFont.load_default())
    return out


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


def insert_image_after(paragraph, path: Path, width_inches=6.3):
    np = insert_after(paragraph, "")
    run = np.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    np.alignment = 1  # center
    return np


# ---------- 6.2 Use case diagram ----------
def make_use_case_diagram():
    W, H = 1600, 1180
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s, f_h = fonts((13, 11, 18))

    draw.text((40, 20), "Spartum — Diagrama de casos de uso", fill=(30, 30, 30), font=f_h)

    # System boundary
    sys_box = (320, 70, 1280, 1000)
    draw.rounded_rectangle(sys_box, radius=12, outline=(40, 40, 40), width=2)
    draw.text((sys_box[0] + 16, sys_box[1] + 10), "Spartum", fill=(40, 40, 40), font=f_t)

    def stick(cx, cy, label, side="left"):
        # head
        r = 14
        draw.ellipse([cx - r, cy - 50, cx + r, cy - 50 + 2 * r], outline=(40, 40, 40), width=2)
        # body
        draw.line([cx, cy - 50 + 2 * r, cx, cy + 20], fill=(40, 40, 40), width=2)
        # arms
        draw.line([cx - 22, cy - 10, cx + 22, cy - 10], fill=(40, 40, 40), width=2)
        # legs
        draw.line([cx, cy + 20, cx - 18, cy + 50], fill=(40, 40, 40), width=2)
        draw.line([cx, cy + 20, cx + 18, cy + 50], fill=(40, 40, 40), width=2)
        tw = draw.textlength(label, font=f_t)
        if side == "left":
            draw.text((cx - tw / 2, cy + 58), label, fill=(20, 20, 20), font=f_t)
        else:
            draw.text((cx - tw / 2, cy + 58), label, fill=(20, 20, 20), font=f_t)
        return (cx, cy)

    actors = {
        "Cliente": stick(120, 220, "Cliente"),
        "Monitor": stick(120, 480, "Monitor"),
        "Admin": stick(120, 740, "Administrador"),
        "Fisio": stick(1480, 320, "Fisioterapeuta", "right"),
        "SMTP": stick(1480, 560, "SMTP / correo", "right"),
        "Stripe": stick(1480, 800, "Stripe", "right"),
    }

    def oval(cx, cy, text, critical=False):
        # estimate size
        lines = text.split("\n")
        max_w = max(draw.textlength(l, font=f_s) for l in lines)
        ow = int(max(max_w + 36, 160))
        oh = 28 + 16 * len(lines)
        x0, y0 = cx - ow // 2, cy - oh // 2
        fill = (255, 240, 230) if critical else (245, 245, 245)
        outline = (196, 92, 38) if critical else (50, 50, 50)
        draw.ellipse([x0, y0, x0 + ow, y0 + oh], outline=outline, width=2, fill=fill)
        ty = y0 + (oh - 14 * len(lines)) // 2
        for i, l in enumerate(lines):
            tw = draw.textlength(l, font=f_s)
            draw.text((cx - tw / 2, ty + i * 14), l, fill=(20, 20, 20), font=f_s)
        return (cx, cy)

    def link(actor_key, uc_xy, include=False):
        ax, ay = actors[actor_key]
        # connect from actor torso to oval edge
        x1 = ax + (25 if actor_key in ("Cliente", "Monitor", "Admin") else -25)
        y1 = ay
        x2, y2 = uc_xy
        if include:
            # dashed <<include>>
            # simple dash
            steps = 20
            for i in range(steps):
                if i % 2 == 0:
                    xa = x1 + (x2 - x1) * i / steps
                    ya = y1 + (y2 - y1) * i / steps
                    xb = x1 + (x2 - x1) * (i + 0.8) / steps
                    yb = y1 + (y2 - y1) * (i + 0.8) / steps
                    draw.line([xa, ya, xb, yb], fill=(100, 100, 100), width=1)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 10
            draw.text((mx - 20, my), "<<include>>", fill=(100, 100, 100), font=f_s)
        else:
            draw.line([x1, y1, x2, y2], fill=(60, 60, 60), width=1)

    # Use cases positions (columns inside boundary)
    uc = {}
    uc["CU01"] = oval(520, 160, "CU01 Registrarse\ny confirmar email", True)
    uc["CU02"] = oval(520, 260, "CU02 Login / logout")
    uc["CU03"] = oval(520, 370, "CU03 Contratar plan\ny pagar Stripe", True)
    uc["CU04"] = oval(520, 490, "CU04 Reservar plaza\nen clase", True)
    uc["CU05"] = oval(520, 590, "CU05 Cancelar reserva")
    uc["CU06"] = oval(520, 690, "CU06 QR acceso centro")
    uc["CU08"] = oval(520, 800, "CU08 Recuperar cuenta")
    uc["CU14"] = oval(520, 880, "CU14 Baja / reactivar")

    uc["CU09"] = oval(820, 180, "CU09 Marcar falta\nasistencia")
    uc["CU11"] = oval(820, 320, "CU11 Solicitud\nmonitor")
    uc["CU12"] = oval(820, 460, "CU12 Salas y\nmateriales")
    uc["CU10"] = oval(820, 620, "CU10 CRUD\nactividades")
    uc["CU13"] = oval(820, 780, "CU13 Feedback\ncontacto")

    uc["CU07"] = oval(1100, 300, "CU07 Cita\nfisioterapia")

    # Associations
    for k in ["CU01", "CU02", "CU03", "CU04", "CU05", "CU06", "CU08", "CU14", "CU07"]:
        link("Cliente", uc[k])
    for k in ["CU09", "CU11", "CU12", "CU02"]:
        link("Monitor", uc[k])
    for k in ["CU10", "CU11", "CU13", "CU08", "CU14", "CU02"]:
        link("Admin", uc[k])
    link("Fisio", uc["CU07"])
    link("SMTP", uc["CU01"])
    link("SMTP", uc["CU04"])
    link("SMTP", uc["CU08"])
    link("Stripe", uc["CU03"])

    # Legend (fuera del sistema)
    draw.rounded_rectangle([320, 1020, 780, 1060], radius=4, outline=(196, 92, 38), width=2, fill=(255, 240, 230))
    draw.text((340, 1030), "Naranja = casos críticos (CU01, CU03, CU04)", fill=(80, 40, 20), font=f_s)

    img.save(UC_PNG)
    print("Wrote", UC_PNG)


# ---------- Sequence helpers ----------
def make_sequence(path: Path, title: str, actors: list[str], messages: list[tuple]):
    """
    messages: list of (from_idx, to_idx, label, kind)
      kind: 'sync' | 'return' | 'note'
    """
    n = len(actors)
    margin_x = 80
    top = 90
    col_w = 180
    W = margin_x * 2 + col_w * (n - 1) + 40
    # estimate height
    step_h = 42
    H = top + 80 + step_h * (len(messages) + 2) + 40
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s, f_h = fonts((12, 11, 16))

    draw.text((24, 18), title, fill=(25, 25, 25), font=f_h)

    xs = [margin_x + i * col_w for i in range(n)]
    # actor boxes
    box_h = 36
    for i, name in enumerate(actors):
        tw = draw.textlength(name, font=f_t)
        bw = max(tw + 20, 90)
        x0 = xs[i] - bw // 2
        draw.rounded_rectangle([x0, top, x0 + bw, top + box_h], radius=4, outline=(40, 40, 40), width=2, fill=(245, 245, 245))
        draw.text((xs[i] - tw / 2, top + 10), name, fill=(20, 20, 20), font=f_t)
        # lifeline
        y_end = H - 30
        draw.line([xs[i], top + box_h, xs[i], y_end], fill=(160, 160, 160), width=1)

    y = top + box_h + 30
    for msg in messages:
        kind = msg[3] if len(msg) > 3 else "sync"
        if kind == "note":
            text = msg[2]
            # full-width note bar
            draw.rounded_rectangle([40, y - 8, W - 40, y + 22], radius=4, outline=(180, 140, 80), width=1, fill=(255, 250, 235))
            draw.text((50, y - 2), text, fill=(90, 60, 20), font=f_s)
            y += step_h
            continue

        a, b, label = msg[0], msg[1], msg[2]
        x1, x2 = xs[a], xs[b]
        color = (80, 80, 80) if kind == "return" else (30, 30, 30)
        # dashed for return
        if kind == "return":
            steps = 16
            for i in range(steps):
                if i % 2 == 0:
                    xa = x1 + (x2 - x1) * i / steps
                    xb = x1 + (x2 - x1) * min(i + 0.7, steps) / steps
                    draw.line([xa, y, xb, y], fill=color, width=1)
        else:
            draw.line([x1, y, x2, y], fill=color, width=2)
        # arrow head
        if x2 >= x1:
            draw.polygon([(x2, y), (x2 - 8, y - 4), (x2 - 8, y + 4)], fill=color)
        else:
            draw.polygon([(x2, y), (x2 + 8, y - 4), (x2 + 8, y + 4)], fill=color)
        # label
        mx = (x1 + x2) / 2
        tw = draw.textlength(label, font=f_s)
        draw.text((mx - tw / 2, y - 16), label, fill=color, font=f_s)
        y += step_h

    img.save(path)
    print("Wrote", path)


def make_seq_reserva():
    # Cliente, Browser, InscripcionCtrl, ReservaServicio, Modelos/BD, SMTP
    actors = ["Cliente", "Navegador", "InscripcionCtrl", "ReservaServicio", "BD / Modelos", "SMTP"]
    messages = [
        (0, 1, "Elige actividad + fecha y confirma", "sync"),
        (1, 2, "POST /usuario/inscripciones/apuntarse", "sync"),
        (2, 3, "reservar(usuarioId, actividadId, fecha)", "sync"),
        (3, 4, "¿Plan activo? ¿Sesión válida? ¿Cupo? ¿Plazas?", "sync"),
        (4, 3, "OK validaciones", "return"),
        (3, 4, "Inscripcion::inscribir(...)", "sync"),
        (4, 3, "inscripción creada", "return"),
        (3, 5, "gp_mail_send «Confirmación de reserva»", "sync"),
        (5, 3, "enviado / log si falla", "return"),
        (3, 2, "{estado: success, ruta comentarios}", "return"),
        (2, 1, "Redirect + flash éxito", "sync"),
        (1, 0, "Muestra confirmación / sesión", "return"),
        (0, 0, "Alt: sin plan, cupo semanal, sesión llena o cancelada por mínimo → error", "note"),
    ]
    make_sequence(SEQ_RESERVA, "Secuencia CU04 — Reservar plaza en una clase", actors, messages)


def make_seq_pago():
    actors = ["Cliente", "Navegador", "PagoControlador", "Stripe API", "BD"]
    messages = [
        (0, 1, "Elige plan en /pago y pulsa pagar", "sync"),
        (1, 2, "POST crearIntentoPago {subscripcion_id}", "sync"),
        (2, 4, "Comprueba sesión cliente + sin plan activo", "sync"),
        (4, 2, "OK / error si ya tiene plan", "return"),
        (2, 4, "Lee subscripción activa del catálogo", "sync"),
        (4, 2, "precio, nombre…", "return"),
        (2, 3, "PaymentIntent::create(amount EUR, metadata)", "sync"),
        (3, 2, "client_secret", "return"),
        (2, 1, "JSON {clientSecret}", "return"),
        (1, 3, "Stripe.js confirma pago (tarjeta)", "sync"),
        (3, 1, "redirect success?payment_intent=…", "return"),
        (1, 2, "GET /pago/exito?payment_intent=…", "sync"),
        (2, 3, "PaymentIntent::retrieve + verificar succeeded", "sync"),
        (3, 2, "intent OK + payment_method", "return"),
        (2, 4, "ClienteSubscripcion::activar plan", "sync"),
        (4, 2, "suscripción activa", "return"),
        (2, 1, "Vista éxito / plan activo", "sync"),
        (1, 0, "Confirmación de contratación", "return"),
        (0, 0, "Alt: PaymentIntent fallido o cancelado → /pago/cancelado sin activar plan", "note"),
    ]
    make_sequence(SEQ_PAGO, "Secuencia CU03 — Contratar plan y pagar con Stripe", actors, messages)


# ---------- Word fill ----------
def fill_doc(doc: Document):
    # 6.2
    lines62 = [
        "El diagrama de casos de uso agrupa los CU01–CU14 por actor (Cliente, Monitor, Administrador, Fisioterapeuta) y los sistemas externos (SMTP y Stripe). Los óvalos en naranja destacan los casos críticos ya detallados en §6.1.2.",
        "Figura. Diagrama UML de casos de uso de Spartum:",
    ]
    fill_section_with_images(
        doc,
        "6.2. Diagrama de casos de uso",
        lines62,
        [(UC_PNG, 6.4)],
        after_imgs=[
            "Fuente: elaborado a partir del catálogo de §6.1.1 y de las rutas implementadas en routers/web.php. Copia también en Anexo B.",
        ],
    )

    # 6.4 — solo 2 secuencias grandes
    lines64 = [
        "Se documentan únicamente las dos funcionalidades de mayor peso en el negocio: la reserva de plaza (CU04) y la contratación/pago con Stripe (CU03). El resto de flujos se describe en los casos de uso (§6.1 / Anexo A) sin diagrama de secuencia adicional.",
        "6.4.1 Secuencia — CU04 Reservar plaza en una clase",
        "Participan el cliente, el navegador, InscripcionControlador, ReservaActividadServicio, los modelos/BD y el envío SMTP de confirmación. Se validan plan activo, sesión, cupo semanal y aforo antes de persistir la inscripción.",
    ]
    fill_section_with_images(
        doc,
        "6.4. Diagramas de secuencia (≥2)",
        lines64,
        [(SEQ_RESERVA, 6.5)],
        after_imgs=[
            "6.4.2 Secuencia — CU03 Contratar plan y pagar con Stripe",
            "El cliente inicia un PaymentIntent vía PagoControlador; Stripe.js confirma el pago en el navegador; en /pago/exito se verifica el intent y se activa ClienteSubscripcion.",
        ],
        more_images=[(SEQ_PAGO, 6.5)],
        after_more=[
            "Ambos diagramas se reproducen en el Anexo B.",
        ],
    )


def fill_section_with_images(
    doc,
    heading,
    lines,
    images,
    after_imgs=None,
    more_images=None,
    after_more=None,
    next_level_max=2,
):
    idx = find_heading(doc, heading)
    if idx is None:
        raise SystemExit(f"MISSING {heading}")
    clear_until_next_heading(doc, idx, next_level_max=next_level_max)
    anchor = doc.paragraphs[idx]
    # Insert in reverse so order is preserved with addnext
    tail = []
    for item in lines:
        if isinstance(item, dict):
            tail.append(item)
        else:
            # detect subsection titles
            if item.startswith("6.4."):
                tail.append({"t": item, "bold": True, "size": 12})
            else:
                tail.append({"t": item, "size": 12})

    # Build final content list in document order, then insert reversed
    content = list(tail)
    # We'll insert text first (reversed), then images need careful handling
    # Simpler approach: insert all text reversed, then walk forward to add images at markers

    last = anchor
    # Insert everything in document order by reversing the full plan
    plan = []
    for item in content:
        plan.append(("text", item))
    for img, w in images:
        plan.append(("img", (img, w)))
    if after_imgs:
        for t in after_imgs:
            if t.startswith("6.4."):
                plan.append(("text", {"t": t, "bold": True, "size": 12}))
            else:
                plan.append(("text", {"t": t, "size": 12}))
    if more_images:
        for img, w in more_images:
            plan.append(("img", (img, w)))
    if after_more:
        for t in after_more:
            plan.append(("text", {"t": t, "size": 12}))

    cursor = anchor
    for kind, payload in plan:
        if kind == "text":
            kwargs = {k: v for k, v in payload.items() if k != "t"}
            cursor = insert_after(cursor, payload.get("t", ""), **kwargs)
        else:
            img, w = payload
            cursor = insert_image_after(cursor, img, width_inches=w)

    return doc.paragraphs[idx]


def main():
    make_use_case_diagram()
    make_seq_reserva()
    make_seq_pago()

    doc = Document(str(DOC))
    fill_doc(doc)
    doc.save(str(DOC))
    print("Saved", DOC)

    # sync cu
    import shutil

    shutil.copy2(DOC, DOC_CU)
    print("Synced", DOC_CU)


if __name__ == "__main__":
    main()

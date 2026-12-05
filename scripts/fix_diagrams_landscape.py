# -*- coding: utf-8 -*-
"""Regenera diagramas UML/E-R en apaisado y los reinserta a ancho completo en la memoria."""
from __future__ import annotations

import copy
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Inches, Cm, Twips
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOCS = ROOT / "docs"
DOC = DOCS / "Memoria_Spartum_relleno.docx"
DOC_CU = DOCS / "Memoria_Spartum_cu.docx"

UC_PNG = DOCS / "diagrama_casos_uso_Spartum.png"
ER_PNG = DOCS / "diagrama_ER_Spartum.png"
SEQ_RESERVA = DOCS / "secuencia_CU04_reserva.png"
SEQ_PAGO = DOCS / "secuencia_CU03_pago_stripe.png"

FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)

# Ancho útil A4 apaisado (márgenes ~1.5 cm)
LANDSCAPE_IMG_WIDTH_IN = 10.6


def fonts(*sizes):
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


def insert_image_after(paragraph, path: Path, width_inches: float):
    np = insert_after(paragraph, "")
    run = np.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    np.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return np


def add_section_break_after(paragraph, *, landscape: bool):
    """Inserta un salto de sección (página nueva) tras el párrafo y configura orientación."""
    # Crear párrafo vacío que llevará el sectPr del salto
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)

    # Copiar sectPr del cuerpo (última sección) como base
    body = paragraph.part.element.body
    sect_pr_list = body.xpath("./w:sectPr")
    if not sect_pr_list:
        raise RuntimeError("No sectPr in body")
    base = copy.deepcopy(sect_pr_list[0])

    # Tipo de salto: siguiente página
    for child in list(base):
        if child.tag == qn("w:type"):
            base.remove(child)
    typ = OxmlElement("w:type")
    typ.set(qn("w:val"), "nextPage")
    base.insert(0, typ)

    # Orientación / tamaño página A4
    # A4: 11906 x 16838 twips
    pgSz = base.find(qn("w:pgSz"))
    if pgSz is None:
        pgSz = OxmlElement("w:pgSz")
        base.append(pgSz)
    if landscape:
        pgSz.set(qn("w:orient"), "landscape")
        pgSz.set(qn("w:w"), "16838")
        pgSz.set(qn("w:h"), "11906")
    else:
        if qn("w:orient") in pgSz.attrib:
            del pgSz.attrib[qn("w:orient")]
        pgSz.set(qn("w:w"), "11906")
        pgSz.set(qn("w:h"), "16838")

    # Márgenes algo más estrechos en apaisado para ganar ancho
    pgMar = base.find(qn("w:pgMar"))
    if pgMar is None:
        pgMar = OxmlElement("w:pgMar")
        base.append(pgMar)
    if landscape:
        pgMar.set(qn("w:top"), "567")      # 1 cm
        pgMar.set(qn("w:bottom"), "567")
        pgMar.set(qn("w:left"), "567")
        pgMar.set(qn("w:right"), "567")
        pgMar.set(qn("w:header"), "708")
        pgMar.set(qn("w:footer"), "708")
        pgMar.set(qn("w:gutter"), "0")
    else:
        # márgenes normales ~2.5 cm laterales típicos si existen; si no, 2 cm
        pgMar.set(qn("w:top"), "1134")
        pgMar.set(qn("w:bottom"), "1134")
        pgMar.set(qn("w:left"), "1134")
        pgMar.set(qn("w:right"), "1134")
        pgMar.set(qn("w:header"), "708")
        pgMar.set(qn("w:footer"), "708")
        pgMar.set(qn("w:gutter"), "0")

    pPr = new_el.get_or_add_pPr()
    # quitar sectPr previo en el párrafo si hubiera
    for old in pPr.xpath("./w:sectPr"):
        pPr.remove(old)
    pPr.append(base)
    return np


# ===================== DIAGRAMAS =====================

def crop_whitespace(img: Image.Image, pad: int = 20) -> Image.Image:
    """Recorta márgenes blancos sobrantes manteniendo un padding mínimo."""
    bg = (255, 255, 255)
    pix = img.load()
    w, h = img.size
    top = left = 0
    right, bottom = w - 1, h - 1

    def row_empty(y):
        for x in range(w):
            if pix[x, y][:3] != bg:
                return False
        return True

    def col_empty(x):
        for y in range(h):
            if pix[x, y][:3] != bg:
                return False
        return True

    while top < bottom and row_empty(top):
        top += 1
    while bottom > top and row_empty(bottom):
        bottom -= 1
    while left < right and col_empty(left):
        left += 1
    while right > left and col_empty(right):
        right -= 1

    left = max(0, left - pad)
    top = max(0, top - pad)
    right = min(w - 1, right + pad)
    bottom = min(h - 1, bottom + pad)
    return img.crop((left, top, right + 1, bottom + 1))


def make_use_case_diagram():
    """Apaisado: rejilla uniforme 4×4, actores a la altura de su fila."""
    W, H = 2280, 980
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s, f_h = fonts(14, 12, 20)

    draw.text((24, 12), "Spartum — Diagrama de casos de uso", fill=(30, 30, 30), font=f_h)

    sys_box = (190, 50, 2090, 920)
    draw.rounded_rectangle(sys_box, radius=12, outline=(40, 40, 40), width=3)
    draw.text((sys_box[0] + 12, sys_box[1] + 6), "Spartum", fill=(40, 40, 40), font=f_t)

    def stick(cx, cy, label):
        r = 13
        draw.ellipse([cx - r, cy - 44, cx + r, cy - 44 + 2 * r], outline=(40, 40, 40), width=2)
        draw.line([cx, cy - 44 + 2 * r, cx, cy + 14], fill=(40, 40, 40), width=2)
        draw.line([cx - 18, cy - 6, cx + 18, cy - 6], fill=(40, 40, 40), width=2)
        draw.line([cx, cy + 14, cx - 14, cy + 38], fill=(40, 40, 40), width=2)
        draw.line([cx, cy + 14, cx + 14, cy + 38], fill=(40, 40, 40), width=2)
        tw = draw.textlength(label, font=f_t)
        draw.text((cx - tw / 2, cy + 44), label, fill=(20, 20, 20), font=f_t)
        return (cx, cy)

    # Filas Y uniformes
    y1, y2, y3, y4 = 150, 340, 540, 760
    actors = {
        "Cliente": stick(90, y1 + 30, "Cliente"),
        "Monitor": stick(90, y3, "Monitor"),
        "Admin": stick(90, y4, "Administrador"),
        "SMTP": stick(2190, y1, "SMTP / correo"),
        "Stripe": stick(2190, y2, "Stripe"),
        "Fisio": stick(2190, y3 + 30, "Fisioterapeuta"),
    }

    ovals = {}

    def oval(cx, cy, text, critical=False):
        lines = text.split("\n")
        max_w = max(draw.textlength(l, font=f_s) for l in lines)
        ow = int(max(max_w + 32, 150))
        oh = 26 + 14 * len(lines)
        x0, y0 = cx - ow // 2, cy - oh // 2
        fill = (255, 240, 230) if critical else (245, 245, 245)
        outline = (196, 92, 38) if critical else (50, 50, 50)
        draw.ellipse([x0, y0, x0 + ow, y0 + oh], outline=outline, width=2, fill=fill)
        ty = y0 + (oh - 12 * len(lines)) // 2
        for i, l in enumerate(lines):
            tw = draw.textlength(l, font=f_s)
            draw.text((cx - tw / 2, ty + i * 12), l, fill=(20, 20, 20), font=f_s)
        return (cx, cy, ow, oh)

    def link(actor_key, uc_id):
        ax, ay = actors[actor_key]
        cx, cy, ow, oh = ovals[uc_id]
        left = actor_key in ("Cliente", "Monitor", "Admin")
        x1 = ax + (20 if left else -20)
        x2 = cx - ow // 2 if left else cx + ow // 2
        draw.line([x1, ay, x2, cy], fill=(100, 100, 100), width=1)

    # Columnas más juntas; fila admin centrada (sin hueco a la derecha)
    c1, c2, c3, c4 = 400, 760, 1140, 1560
    specs = [
        ("CU01", c1, y1, "CU01 Registrarse\ny confirmar email", True),
        ("CU02", c2, y1, "CU02 Login / logout", False),
        ("CU05", c3, y1, "CU05 Cancelar reserva", False),
        ("CU04", c4, y1, "CU04 Reservar plaza\nen clase", True),
        ("CU08", c1, y2, "CU08 Recuperar cuenta", False),
        ("CU06", c2, y2, "CU06 QR acceso centro", False),
        ("CU14", c3, y2, "CU14 Baja / reactivar", False),
        ("CU03", c4, y2, "CU03 Contratar plan\ny pagar Stripe", True),
        ("CU09", c1, y3, "CU09 Marcar falta\nasistencia", False),
        ("CU11", c2, y3, "CU11 Solicitud\nmonitor", False),
        ("CU12", c3, y3, "CU12 Salas y\nmateriales", False),
        ("CU07", c4, y3, "CU07 Cita\nfisioterapia", False),
        ("CU10", c2, y4, "CU10 CRUD\nactividades", False),
        ("CU13", c3, y4, "CU13 Feedback\ncontacto", False),
    ]
    for uid, x, y, txt, crit in specs:
        ovals[uid] = oval(x, y, txt, crit)

    for k in ["CU01", "CU02", "CU03", "CU04", "CU05", "CU06", "CU08", "CU14", "CU07"]:
        link("Cliente", k)
    for k in ["CU09", "CU11", "CU12"]:
        link("Monitor", k)
    link("Monitor", "CU02")
    for k in ["CU10", "CU13", "CU08", "CU14"]:
        link("Admin", k)
    link("Admin", "CU02")
    link("Admin", "CU11")
    link("Fisio", "CU07")
    link("SMTP", "CU01")
    link("SMTP", "CU04")
    link("SMTP", "CU08")
    link("Stripe", "CU03")

    draw.rounded_rectangle([220, 860, 820, 905], radius=5, outline=(196, 92, 38), width=2, fill=(255, 240, 230))
    draw.text((236, 872), "Naranja = casos críticos (CU01, CU03, CU04)", fill=(80, 40, 20), font=f_s)

    img = crop_whitespace(img, pad=24)
    img.save(UC_PNG)
    print("UC ->", UC_PNG)


def make_er():
    """E/R en rejilla 6×4 compacta; enlaces solo entre vecinos (menos cruces)."""
    W, H = 2320, 1120
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s, f_h = fonts(13, 11, 19)

    draw.text((20, 10), "Spartum — Modelo Entidad-Relación", fill=(30, 30, 30), font=f_h)

    BW = 280
    # 6 columnas × 4 filas (paso 310×250)
    xs = [20, 340, 660, 980, 1300, 1620]
    ys = [48, 300, 560, 820]

    boxes_spec = [
        ("administradores", xs[0], ys[0], ["id PK", "usuario_id FK 1:1", "nivel_acceso"]),
        ("usuarios", xs[1], ys[0], ["id PK", "DNI UQ", "email UQ", "clave", "bloqueo_*", "email_confirmado"]),
        ("monitores", xs[2], ys[0], ["id PK", "usuario_id FK 1:1", "especialidad"]),
        ("clientes", xs[3], ys[0], ["id PK", "usuario_id FK 1:1", "metodo_pago"]),
        ("fisioterapeutas", xs[4], ys[0], ["id PK", "usuario_id FK", "nombre", "especialidad"]),
        ("acceso_centro", xs[5], ys[0], ["id PK", "usuario_id FK", "tipo E/S", "token QR UQ", "creado_en"]),
        ("solicitudes", xs[0], ys[1], ["id PK", "monitor_id", "admin_id", "estado P/A/R"]),
        ("recuperacion_cuenta_ticket", xs[1], ys[1], ["id PK", "usuario_id FK", "tipo", "codigo", "token", "estado"]),
        ("subscripciones", xs[2], ys[1], ["id PK", "nombre", "precio", "n_clases", "fisio S/N"]),
        ("cliente_subscripcion", xs[3], ys[1], ["id PK", "cliente_id FK", "subscripcion_id FK", "estado"]),
        ("citas", xs[4], ys[1], ["id PK", "cliente_id FK", "fisio_id FK", "fecha", "estado"]),
        ("admin_config", xs[5], ys[1], ["clave PK", "valor"]),
        ("salas", xs[0], ys[2], ["id PK", "nombre", "color", "capacidad"]),
        ("materiales", xs[1], ys[2], ["id PK", "sala_id FK", "nombre", "estado"]),
        ("actividades", xs[2], ys[2], ["id PK", "monitor_id FK", "sala_id FK", "plazas", "recurrente"]),
        ("actividad_dias", xs[3], ys[2], ["actividad_id FK", "dia_semana", "PK compuesta N:M"]),
        ("actividad_sesion_cancelada", xs[4], ys[2], ["actividad_id+fecha PK", "inscritos", "minimo"]),
        ("feedback", xs[5], ys[2], ["id PK", "nombre", "email", "asunto", "mensaje"]),
        ("comentarios", xs[2], ys[3], ["id PK", "cliente_id", "actividad_id", "texto"]),
        ("inscripciones", xs[3], ys[3], ["id PK", "cliente_id", "actividad_id", "fecha_ocurrencia", "asistio"]),
        ("falta_asistencia", xs[4], ys[3], ["id PK", "cliente_id", "actividad_id", "fecha", "monitor_id"]),
    ]

    highlight = {"acceso_centro", "falta_asistencia"}
    rects = {}

    for name, x, y, fields in boxes_spec:
        pad = 5
        line_h = 14
        title_h = 22
        bw = BW
        bh = title_h + pad + line_h * len(fields) + pad
        border = (196, 92, 38) if name in highlight else (40, 40, 40)
        fill = (255, 248, 240) if name in highlight else (245, 245, 245)
        draw.rounded_rectangle([x, y, x + bw, y + bh], radius=5, outline=border, width=2, fill=fill)
        draw.rectangle([x, y, x + bw, y + title_h], fill=border)
        title = name if draw.textlength(name, font=f_t) < bw - 10 else name[:18] + "…"
        draw.text((x + 6, y + 2), title, fill="white", font=f_t)
        for i, f in enumerate(fields):
            draw.text((x + 6, y + title_h + pad + i * line_h), f, fill=(20, 20, 20), font=f_s)
        rects[name] = (x, y, bw, bh, x + bw // 2, y + bh // 2)

    def edge_points(a, b):
        ax, ay, aw, ah, acx, acy = rects[a]
        bx, by, bw, bh, bcx, bcy = rects[b]
        dx, dy = bcx - acx, bcy - acy
        if abs(dx) >= abs(dy):
            if dx >= 0:
                return (ax + aw, acy), (bx, bcy)
            return (ax, acy), (bx + bw, bcy)
        if dy >= 0:
            return (acx, ay + ah), (bcx, by)
        return (acx, ay), (bcx, by + bh)

    def link(a, b, label, color=(75, 75, 75)):
        if a not in rects or b not in rects:
            return
        (x1, y1), (x2, y2) = edge_points(a, b)
        if abs(x1 - x2) < 6 or abs(y1 - y2) < 6:
            draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
            mx, my = (x1 + x2) // 2, (y1 + y2) // 2
        else:
            mid_x = (x1 + x2) // 2
            draw.line([(x1, y1), (mid_x, y1), (mid_x, y2), (x2, y2)], fill=color, width=2)
            mx, my = mid_x, (y1 + y2) // 2
        if label:
            tw = draw.textlength(label, font=f_s)
            draw.rectangle([mx - tw / 2 - 2, my - 8, mx + tw / 2 + 2, my + 7], fill="white")
            draw.text((mx - tw / 2, my - 6), label, fill=color, font=f_s)

    # Solo vecinos / clusters (FK largos se leen en los atributos)
    link("usuarios", "administradores", "1:1")
    link("usuarios", "monitores", "1:1")
    link("usuarios", "clientes", "1:1")
    link("usuarios", "fisioterapeutas", "1:1")
    link("usuarios", "acceso_centro", "1:N QR")
    link("usuarios", "recuperacion_cuenta_ticket", "1:N")
    link("administradores", "solicitudes", "1:N")
    link("monitores", "solicitudes", "1:N")
    link("clientes", "cliente_subscripcion", "1:N")
    link("subscripciones", "cliente_subscripcion", "1:N")
    link("fisioterapeutas", "citas", "1:N")
    link("clientes", "citas", "1:N")
    link("salas", "materiales", "1:N débil")
    link("salas", "actividades", "1:N")
    link("monitores", "actividades", "1:N")
    link("actividades", "actividad_dias", "1:N")
    link("actividades", "actividad_sesion_cancelada", "1:N")
    link("actividades", "inscripciones", "1:N")
    link("actividades", "comentarios", "1:N")
    link("actividades", "falta_asistencia", "1:N")

    # Leyenda pegada bajo la última fila de cajas
    draw.text(
        (20, ys[3] + 200),
        "Naranja: QR (acceso_centro) y falta_asistencia. Cardinalidades orientativas; FK también en atributos.",
        fill=(100, 100, 100),
        font=f_s,
    )
    img = crop_whitespace(img, pad=20)
    img.save(ER_PNG)
    print("ER ->", ER_PNG)


def make_sequence(path: Path, title: str, actors: list[str], messages: list[tuple]):
    """Columnas compactas (sin forzar 2400px de hueco vacío)."""
    n = len(actors)
    top = 78
    col_w = 195  # fijo y corto
    step_h = 40
    H = top + 70 + step_h * (len(messages) + 1) + 24
    content_w = 80 * 2 + col_w * (n - 1)
    # Aspecto apaisado suave (~1.6:1) sin estirar en exceso
    W = max(content_w, int(H * 1.6))
    block = col_w * (n - 1)
    start = (W - block) // 2
    xs = [start + i * col_w for i in range(n)]

    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s, f_h = fonts(13, 11, 17)

    draw.text((20, 14), title, fill=(25, 25, 25), font=f_h)
    box_h = 36
    for i, name in enumerate(actors):
        tw = draw.textlength(name, font=f_t)
        bw = max(tw + 18, 88)
        x0 = xs[i] - bw // 2
        draw.rounded_rectangle([x0, top, x0 + bw, top + box_h], radius=4, outline=(40, 40, 40), width=2, fill=(245, 245, 245))
        draw.text((xs[i] - tw / 2, top + 9), name, fill=(20, 20, 20), font=f_t)
        draw.line([xs[i], top + box_h, xs[i], H - 22], fill=(160, 160, 160), width=1)

    y = top + box_h + 28
    for msg in messages:
        kind = msg[3] if len(msg) > 3 else "sync"
        if kind == "note":
            text = msg[2]
            draw.rounded_rectangle([30, y - 6, W - 30, y + 22], radius=4, outline=(180, 140, 80), width=1, fill=(255, 250, 235))
            draw.text((40, y), text, fill=(90, 60, 20), font=f_s)
            y += step_h
            continue
        a, b, label = msg[0], msg[1], msg[2]
        x1, x2 = xs[a], xs[b]
        color = (80, 80, 80) if kind == "return" else (30, 30, 30)
        if kind == "return":
            steps = 14
            for i in range(steps):
                if i % 2 == 0:
                    xa = x1 + (x2 - x1) * i / steps
                    xb = x1 + (x2 - x1) * min(i + 0.7, steps) / steps
                    draw.line([xa, y, xb, y], fill=color, width=1)
        else:
            draw.line([x1, y, x2, y], fill=color, width=2)
        if x2 >= x1:
            draw.polygon([(x2, y), (x2 - 8, y - 4), (x2 - 8, y + 4)], fill=color)
        else:
            draw.polygon([(x2, y), (x2 + 8, y - 4), (x2 + 8, y + 4)], fill=color)
        mx = (x1 + x2) / 2
        tw = draw.textlength(label, font=f_s)
        # fondo blanco bajo etiqueta para legibilidad
        draw.rectangle([mx - tw / 2 - 2, y - 15, mx + tw / 2 + 2, y - 2], fill="white")
        draw.text((mx - tw / 2, y - 15), label, fill=color, font=f_s)
        y += step_h

    img = crop_whitespace(img, pad=18)
    img.save(path)
    print("SEQ ->", path, f"({img.size[0]}x{img.size[1]})")


def make_seq_reserva():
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


# ===================== WORD =====================

def fill_landscape_section(doc, heading, intro_lines, images_with_captions, outro_lines=None):
    """
    Estructura:
      [heading] intro (retrato implícito de la sección previa)
      salto → LANDSCAPE
      imágenes a ancho completo
      salto → PORTRAIT
      outro / siguiente heading queda en portrait
    """
    idx = find_heading(doc, heading)
    if idx is None:
        raise SystemExit(f"MISSING {heading}")
    clear_until_next_heading(doc, idx, next_level_max=2)
    cursor = doc.paragraphs[idx]

    for line in intro_lines:
        if isinstance(line, dict):
            kwargs = {k: v for k, v in line.items() if k != "t"}
            cursor = insert_after(cursor, line.get("t", ""), **kwargs)
        else:
            cursor = insert_after(cursor, line, size=12)

    # Cierra la sección actual en retrato (intro + todo lo anterior).
    # El contenido siguiente (imágenes) formará la sección apaisada.
    cursor = add_section_break_after(cursor, landscape=False)

    for item in images_with_captions:
        path = item["path"]
        caption = item.get("caption")
        width = item.get("width", LANDSCAPE_IMG_WIDTH_IN)
        if caption:
            cursor = insert_after(cursor, caption, size=11, italic=True, color=GRAY)
        cursor = insert_image_after(cursor, path, width)

    # Cierra la sección de diagramas como apaisada; el outro vuelve a retrato.
    cursor = add_section_break_after(cursor, landscape=True)

    if outro_lines:
        for line in outro_lines:
            if isinstance(line, dict):
                kwargs = {k: v for k, v in line.items() if k != "t"}
                cursor = insert_after(cursor, line.get("t", ""), **kwargs)
            else:
                cursor = insert_after(cursor, line, size=12)


def update_word():
    doc = Document(str(DOC))

    fill_landscape_section(
        doc,
        "6.2. Diagrama de casos de uso",
        [
            "El diagrama de casos de uso agrupa los CU01–CU14 por actor (Cliente, Monitor, Administrador, Fisioterapeuta) y los sistemas externos (SMTP y Stripe). Los óvalos en naranja destacan los casos críticos de §6.1.2.",
            "La figura se muestra en página apaisada a ancho completo para facilitar la lectura de asociaciones.",
        ],
        [
            {
                "path": UC_PNG,
                "caption": "Figura. Diagrama UML de casos de uso de Spartum (orientación horizontal).",
                "width": LANDSCAPE_IMG_WIDTH_IN,
            }
        ],
        [
            "Fuente: catálogo de §6.1.1 y rutas de routers/web.php. Copia también en Anexo B.",
        ],
    )

    fill_landscape_section(
        doc,
        "6.4. Diagramas de secuencia (≥2)",
        [
            "Se documentan únicamente las dos funcionalidades de mayor peso: reserva de plaza (CU04) y contratación/pago con Stripe (CU03). Las figuras se muestran en página apaisada a ancho completo.",
        ],
        [
            {
                "path": SEQ_RESERVA,
                "caption": "Figura 6.4.1 — Secuencia CU04 Reservar plaza en una clase.",
                "width": LANDSCAPE_IMG_WIDTH_IN,
            },
            {
                "path": SEQ_PAGO,
                "caption": "Figura 6.4.2 — Secuencia CU03 Contratar plan y pagar con Stripe.",
                "width": LANDSCAPE_IMG_WIDTH_IN,
            },
        ],
        [
            "En CU04 se validan plan activo, sesión, cupo semanal y aforo antes de persistir la inscripción y enviar el correo. En CU03 el flujo cubre PaymentIntent, confirmación en Stripe.js y activación del plan en /pago/exito. Copia en Anexo B.",
        ],
    )

    fill_landscape_section(
        doc,
        "6.5. Modelo entidad-relación",
        [
            "El modelo E/R refleja el esquema MySQL real de Spartum (≥8 entidades, relaciones 1:1 entre usuario y roles, 1:N predominantes, N:M vía actividad_dias/inscripciones, entidad débil materiales→salas). Se presenta en página apaisada.",
        ],
        [
            {
                "path": ER_PNG,
                "caption": "Figura. Modelo entidad-relación de Spartum (orientación horizontal).",
                "width": LANDSCAPE_IMG_WIDTH_IN,
            }
        ],
        [
            "En naranja: acceso_centro (QR) y falta_asistencia. Cumple 3FN en el diseño de tablas de negocio. Detalle de atributos en §6.6.",
        ],
    )

    try:
        doc.save(str(DOC))
        print("Saved", DOC)
    except PermissionError:
        alt = DOCS / "Memoria_Spartum_cu.docx"
        doc.save(str(alt))
        print("LOCKED relleno -> saved", alt)
        return alt

    shutil.copy2(DOC, DOC_CU)
    print("Synced", DOC_CU)
    return DOC


def main():
    make_use_case_diagram()
    make_er()
    make_seq_reserva()
    make_seq_pago()
    update_word()


if __name__ == "__main__":
    main()

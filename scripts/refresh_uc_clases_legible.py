# -*- coding: utf-8 -*-
"""Casos de uso: tipografía más grande. Clases: layout más compacto y texto mayor. Sustituye imágenes en el Word."""
from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches
from docx.oxml.ns import qn

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOCS = ROOT / "docs"
DOC = DOCS / "Memoria_Spartum_relleno.docx"
DOC_CU = DOCS / "Memoria_Spartum_cu.docx"
UC_PNG = DOCS / "diagrama_casos_uso_Spartum.png"
CLASS_PNG = DOCS / "diagrama_clases_Spartum.png"
WIDTH_IN = 10.6


def fonts(*sizes):
    out = []
    for s in sizes:
        try:
            out.append(ImageFont.truetype("arial.ttf", s))
        except OSError:
            out.append(ImageFont.load_default())
    return out


def crop_whitespace(img: Image.Image, pad: int = 16) -> Image.Image:
    bg = (255, 255, 255)
    pix = img.load()
    w, h = img.size

    def row_empty(y):
        return all(pix[x, y][:3] == bg for x in range(w))

    def col_empty(x):
        return all(pix[x, y][:3] == bg for y in range(h))

    top, left, right, bottom = 0, 0, w - 1, h - 1
    while top < bottom and row_empty(top):
        top += 1
    while bottom > top and row_empty(bottom):
        bottom -= 1
    while left < right and col_empty(left):
        left += 1
    while right > left and col_empty(right):
        right -= 1
    return img.crop(
        (max(0, left - pad), max(0, top - pad), min(w, right + 1 + pad), min(h, bottom + 1 + pad))
    )


# ===================== CASOS DE USO (letra grande) =====================

def make_use_case():
    # Lienzo más estrecho + tipografía grande → al ponerla a ancho de página se lee mejor
    W, H = 1700, 980
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s, f_h = fonts(22, 18, 28)

    draw.text((14, 8), "Spartum — Diagrama de casos de uso", fill=(30, 30, 30), font=f_h)

    sys_box = (175, 50, 1520, 900)
    draw.rounded_rectangle(sys_box, radius=10, outline=(40, 40, 40), width=3)
    draw.text((sys_box[0] + 12, sys_box[1] + 6), "Spartum", fill=(40, 40, 40), font=f_t)

    def stick(cx, cy, label):
        r = 15
        draw.ellipse([cx - r, cy - 48, cx + r, cy - 48 + 2 * r], outline=(40, 40, 40), width=2)
        draw.line([cx, cy - 48 + 2 * r, cx, cy + 16], fill=(40, 40, 40), width=2)
        draw.line([cx - 20, cy - 6, cx + 20, cy - 6], fill=(40, 40, 40), width=2)
        draw.line([cx, cy + 16, cx - 14, cy + 40], fill=(40, 40, 40), width=2)
        draw.line([cx, cy + 16, cx + 14, cy + 40], fill=(40, 40, 40), width=2)
        tw = draw.textlength(label, font=f_t)
        draw.text((cx - tw / 2, cy + 46), label, fill=(20, 20, 20), font=f_t)
        return (cx, cy)

    y1, y2, y3, y4 = 155, 340, 540, 740
    actors = {
        "Cliente": stick(85, y1 + 15, "Cliente"),
        "Monitor": stick(85, y3, "Monitor"),
        "Admin": stick(85, y4, "Administrador"),
        "SMTP": stick(1615, y1, "SMTP"),
        "Stripe": stick(1615, y2, "Stripe"),
        "Fisio": stick(1615, y3 + 15, "Fisio"),
    }

    ovals = {}

    def oval(cx, cy, text, critical=False):
        lines = text.split("\n")
        max_w = max(draw.textlength(l, font=f_s) for l in lines)
        ow = int(max(max_w + 36, 175))
        oh = 32 + 20 * len(lines)
        x0, y0 = cx - ow // 2, cy - oh // 2
        fill = (255, 240, 230) if critical else (245, 245, 245)
        outline = (196, 92, 38) if critical else (50, 50, 50)
        draw.ellipse([x0, y0, x0 + ow, y0 + oh], outline=outline, width=3, fill=fill)
        ty = y0 + (oh - 18 * len(lines)) // 2
        for i, l in enumerate(lines):
            tw = draw.textlength(l, font=f_s)
            draw.text((cx - tw / 2, ty + i * 18), l, fill=(20, 20, 20), font=f_s)
        return (cx, cy, ow, oh)

    def link(actor_key, uc_id):
        ax, ay = actors[actor_key]
        cx, cy, ow, oh = ovals[uc_id]
        left = actor_key in ("Cliente", "Monitor", "Admin")
        x1 = ax + (20 if left else -20)
        x2 = cx - ow // 2 if left else cx + ow // 2
        draw.line([x1, ay, x2, cy], fill=(90, 90, 90), width=2)

    c1, c2, c3, c4 = 340, 620, 920, 1260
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
    for k in ["CU09", "CU11", "CU12", "CU02"]:
        link("Monitor", k)
    for k in ["CU10", "CU13", "CU08", "CU14", "CU02", "CU11"]:
        link("Admin", k)
    link("Fisio", "CU07")
    link("SMTP", "CU01")
    link("SMTP", "CU04")
    link("SMTP", "CU08")
    link("Stripe", "CU03")

    draw.rounded_rectangle([200, 840, 820, 900], radius=6, outline=(196, 92, 38), width=2, fill=(255, 240, 230))
    draw.text((216, 856), "Naranja = casos críticos (CU01, CU03, CU04)", fill=(80, 40, 20), font=f_s)

    img = crop_whitespace(img, pad=16)
    img.save(UC_PNG)
    print("UC", img.size)


# ===================== CLASES (compacto + letra mayor) =====================

def make_classes():
    # Más compacto + tipografía grande (se escala bien en página apaisada)
    W, H = 1550, 1050
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s, f_tiny, f_h = fonts(16, 13, 13, 22)

    draw.text((16, 8), "Spartum — Diagrama de clases (MVC PHP)", fill=(25, 25, 25), font=f_h)
    boxes = {}

    def class_box(name, x, y, attrs, methods, *, stereotype=None, header_color=(45, 45, 45), w=185):
        pad = 3
        line_h = 15
        title_h = 22
        stereo_h = 12 if stereotype else 0
        n_lines = len(attrs or []) + len(methods or [])
        bh = title_h + stereo_h + pad + line_h * max(n_lines, 1) + pad + (5 if attrs and methods else 2)
        draw.rounded_rectangle([x, y, x + w, y + bh], radius=3, outline=(40, 40, 40), width=2, fill=(250, 250, 250))
        draw.rectangle([x, y, x + w, y + title_h + stereo_h], fill=header_color)
        # nombre: si no cabe, acortar
        name_draw = name
        if draw.textlength(name_draw, font=f_t) > w - 10:
            while len(name_draw) > 4 and draw.textlength(name_draw + "…", font=f_t) > w - 10:
                name_draw = name_draw[:-1]
            name_draw += "…"
        if stereotype:
            tw = draw.textlength(stereotype, font=f_tiny)
            draw.text((x + (w - tw) / 2, y + 1), stereotype, fill=(220, 220, 220), font=f_tiny)
            draw.text((x + 5, y + stereo_h + 2), name_draw, fill="white", font=f_t)
        else:
            draw.text((x + 5, y + 3), name_draw, fill="white", font=f_t)
        yy = y + title_h + stereo_h + pad
        draw.line([x + 2, yy - 2, x + w - 2, yy - 2], fill=(180, 180, 180), width=1)
        for line in attrs or []:
            draw.text((x + 4, yy), line, fill=(30, 30, 30), font=f_tiny)
            yy += line_h
        if attrs and methods:
            draw.line([x + 2, yy, x + w - 2, yy], fill=(180, 180, 180), width=1)
            yy += 2
        for line in methods or []:
            draw.text((x + 4, yy), line, fill=(30, 30, 30), font=f_tiny)
            yy += line_h
        boxes[name] = (x, y, w, bh)

    def bottom(name):
        x, y, w, h = boxes[name]
        return x + w // 2, y + h

    def top(name):
        x, y, w, h = boxes[name]
        return x + w // 2, y

    def inherit(child, parent):
        x1, y1 = top(child)
        x2, y2 = bottom(parent)
        tip_y = y2 + 1
        mid = (y1 + tip_y) // 2
        draw.line([x1, y1, x1, mid, x2, mid, x2, tip_y + 10], fill=(40, 40, 40), width=2)
        draw.polygon([(x2, tip_y), (x2 - 7, tip_y + 12), (x2 + 7, tip_y + 12)], outline=(40, 40, 40), fill="white")

    def assoc(a, b, label="", dashed=False, color=(70, 70, 70)):
        ax, ay, aw, ah = boxes[a]
        bx, by, bw, bh = boxes[b]
        acx, acy = ax + aw // 2, ay + ah // 2
        bcx, bcy = bx + bw // 2, by + bh // 2
        if abs(acx - bcx) >= abs(acy - bcy):
            p1 = (ax + aw, acy) if bcx >= acx else (ax, acy)
            p2 = (bx, bcy) if bcx >= acx else (bx + bw, bcy)
        else:
            p1 = (acx, ay + ah) if bcy >= acy else (acx, ay)
            p2 = (bcx, by) if bcy >= acy else (bcx, by + bh)
        if dashed:
            for i in range(14):
                if i % 2 == 0:
                    xa = p1[0] + (p2[0] - p1[0]) * i / 14
                    ya = p1[1] + (p2[1] - p1[1]) * i / 14
                    xb = p1[0] + (p2[0] - p1[0]) * min(i + 0.7, 14) / 14
                    yb = p1[1] + (p2[1] - p1[1]) * min(i + 0.7, 14) / 14
                    draw.line([xa, ya, xb, yb], fill=color, width=1)
        else:
            draw.line([p1, p2], fill=color, width=2)
        if label:
            mx, my = (p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2
            tw = draw.textlength(label, font=f_tiny)
            draw.rectangle([mx - tw / 2 - 1, my - 7, mx + tw / 2 + 1, my + 5], fill="white")
            draw.text((mx - tw / 2, my - 6), label, fill=color, font=f_tiny)

    # --- Controllers en 2 filas muy juntas ---
    draw.text((10, 36), "Control", fill=(110, 110, 110), font=f_s)
    class_box("Controller", 10, 52, ["# requireRole()", "# renderFrontend()", "# renderAdmin()"], [],
              stereotype="«abstract»", header_color=(55, 70, 100), w=175)

    cw = 178
    gap = 8
    row1 = [
        ("LoginControlador", ["+ login()", "+ logout()"]),
        ("UsuarioControlador", ["+ registrar()", "+ confirmarCuenta()"]),
        ("PagoControlador", ["+ crearIntentoPago()", "+ exito()"]),
        ("InscripcionControlador", ["+ inscribirse()", "+ cancelar()"]),
        ("ActividadControlador", ["+ crear/editar/eliminar()"]),
    ]
    row2 = [
        ("MonitorControlador", ["+ misClases()", "+ marcarFalta()"]),
        ("AccesoCentroControlador", ["+ generar()", "+ ver()"]),
        ("FisioControlador", ["+ solicitar()", "+ misCitas()"]),
        ("AdminControlador", ["+ verClientes()", "+ crearMonitor()"]),
    ]
    x0 = 195
    for i, (name, methods) in enumerate(row1):
        class_box(name, x0 + i * (cw + gap), 52, [], methods, header_color=(70, 90, 130), w=cw)
        inherit(name, "Controller")
    for i, (name, methods) in enumerate(row2):
        class_box(name, x0 + i * (cw + gap), 175, [], methods, header_color=(70, 90, 130), w=cw)
        inherit(name, "Controller")

    # --- Servicio ---
    draw.text((10, 300), "Servicio", fill=(110, 110, 110), font=f_s)
    class_box(
        "ReservaActividadServicio",
        520,
        312,
        [],
        ["+ reservar()", "+ cancelar()", "- enviarConfirmacion()"],
        stereotype="«service»",
        header_color=(120, 80, 40),
        w=230,
    )

    # --- Dominio compacto (2 filas) ---
    draw.text((10, 420), "Dominio / modelos", fill=(110, 110, 110), font=f_s)
    mw, g = 175, 8
    ys = 435
    class_box("Actividad", 10, ys, [], ["+ fechaEsSesionValida()", "+ sesionPermiteInscripcion()"], header_color=(40, 100, 70), w=mw)
    class_box("Inscripcion", 10 + (mw + g), ys, [], ["+ inscribir()", "+ cancelarParaUsuario()"], header_color=(40, 100, 70), w=mw)
    class_box(
        "Usuario",
        10 + 2 * (mw + g),
        ys,
        ["- id, DNI, email, clave", "- emailConfirmado"],
        ["+ confirmarEmailConToken()"],
        header_color=(40, 100, 70),
        w=200,
    )
    class_box("Subscripcion", 10 + 3 * (mw + g) + 25, ys, [], ["+ obtenerActivasCatalogo()"], header_color=(40, 100, 70), w=mw)
    class_box("ClienteSubscripcion", 10 + 4 * (mw + g) + 25, ys, [], ["+ tieneSuscripcionActiva()", "+ puedeNuevaReserva…()"], header_color=(40, 100, 70), w=195)
    class_box("AccesoCentro", 10 + 5 * (mw + g) + 45, ys, [], ["+ generar()", "+ porToken()"], header_color=(160, 80, 40), w=160)
    class_box("FaltaAsistencia", 10 + 6 * (mw + g) + 30, ys, [], ["+ poner()", "+ quitar()"], header_color=(160, 80, 40), w=160)

    ux = 10 + 2 * (mw + g)
    y2 = 600
    class_box("Cliente", ux - 90, y2, ["- metodoPago"], ["+ registrar()", "+ perfilReserva…()"], header_color=(50, 120, 80), w=175)
    class_box("Monitor", ux + 55, y2, ["- especialidad"], ["+ guardar()", "+ obtenerId…()"], header_color=(50, 120, 80), w=175)
    class_box("Admin", ux + 200, y2, [], ["+ crearMonitor()"], header_color=(50, 120, 80), w=145)
    inherit("Cliente", "Usuario")
    inherit("Monitor", "Usuario")
    inherit("Admin", "Usuario")

    class_box("Sala", 10, y2, [], ["+ crear()", "+ actualizar()"], header_color=(40, 100, 70), w=145)
    class_box("Comentario", 10 + 155, y2, [], ["+ crear()", "+ listarPorSesion…()"], header_color=(40, 100, 70), w=165)
    class_box("Cita", 980, y2, [], ["+ crear()", "+ horasDisponibles…()"], header_color=(40, 100, 70), w=185)
    class_box("Fisioterapeuta", 1180, y2, [], ["+ crear()", "+ obtenerPorUsuarioId()"], header_color=(40, 100, 70), w=195)

    # Infra
    draw.text((10, 760), "Infraestructura", fill=(110, 110, 110), font=f_s)
    class_box("BasedeDatos", 520, 772, [], ["+ Conectar(): PDO"], stereotype="«factory»", header_color=(80, 80, 80), w=200)

    # deps principales (pocas)
    assoc("InscripcionControlador", "ReservaActividadServicio", "usa", dashed=True, color=(120, 80, 40))
    assoc("ReservaActividadServicio", "Inscripcion", "usa", dashed=True, color=(120, 80, 40))
    assoc("ReservaActividadServicio", "Actividad", "", dashed=True, color=(120, 80, 40))
    assoc("ReservaActividadServicio", "ClienteSubscripcion", "", dashed=True, color=(120, 80, 40))
    assoc("PagoControlador", "ClienteSubscripcion", "activa", dashed=True)
    assoc("LoginControlador", "Usuario", "auth", dashed=True)
    assoc("AccesoCentroControlador", "AccesoCentro", "", dashed=True)
    assoc("MonitorControlador", "FaltaAsistencia", "", dashed=True)
    assoc("ActividadControlador", "Actividad", "CRUD", dashed=True)
    assoc("FisioControlador", "Cita", "", dashed=True)
    assoc("Usuario", "BasedeDatos", "PDO", dashed=True, color=(110, 110, 110))
    assoc("Cliente", "ClienteSubscripcion", "1..*")
    assoc("Subscripcion", "ClienteSubscripcion", "1")
    assoc("Actividad", "Inscripcion", "1..*")
    assoc("Sala", "Actividad", "1..*")
    assoc("Monitor", "Actividad", "")
    assoc("Usuario", "AccesoCentro", "1..*")
    assoc("Cliente", "Cita", "")
    assoc("Fisioterapeuta", "Cita", "")

    draw.rounded_rectangle([10, 890, 900, 970], radius=5, outline=(120, 120, 120), width=1, fill=(248, 248, 248))
    draw.text((18, 900), "Leyenda: ▲ extends   ···· dependencia/uso", fill=(40, 40, 40), font=f_s)
    draw.text((18, 925), "Naranja: AccesoCentro (QR) y FaltaAsistencia. Azul: control. Verde: dominio.", fill=(50, 50, 50), font=f_s)
    draw.text((18, 948), "Extracto ≥6 clases; resto: Controller → Modelo → BasedeDatos.", fill=(70, 70, 70), font=f_s)

    img = crop_whitespace(img, pad=12)
    img.save(CLASS_PNG)
    print("CLASS", img.size)


def replace_first_image_after_heading(doc: Document, heading: str, image_path: Path, width_in: float):
    target = None
    found = False
    for p in doc.paragraphs:
        if p.text.strip() == heading:
            found = True
            continue
        if not found:
            continue
        st = p.style.name if p.style else ""
        if st.startswith("Heading"):
            try:
                if int(st.replace("Heading ", "")) <= 2:
                    break
            except ValueError:
                break
        if p._element.xpath(".//a:blip"):
            target = p
            break
    if target is None:
        print("NO IMAGE after", heading)
        return False
    # quitar dibujos previos
    for drawing in target._element.xpath(".//w:drawing"):
        drawing.getparent().remove(drawing)
    # quitar runs vacíos de más si hace falta; añadir foto
    run = target.add_run()
    run.add_picture(str(image_path), width=Inches(width_in))
    print("Replaced image after", heading)
    return True


def main():
    make_use_case()
    make_classes()
    doc = Document(str(DOC))
    replace_first_image_after_heading(doc, "6.2. Diagrama de casos de uso", UC_PNG, WIDTH_IN)
    replace_first_image_after_heading(doc, "6.3. Diagrama de clases (≥6)", CLASS_PNG, WIDTH_IN)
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

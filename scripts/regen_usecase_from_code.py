# -*- coding: utf-8 -*-
"""
Diagrama de casos de uso alineado con el del alumno + código real:
- Cliente: QR entrada/salida, consultar faltas
- Monitor: marcar faltas de asistencia
Mantiene include/extend del diagrama original.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOCS = ROOT / "docs"
DOC = DOCS / "Memoria_Spartum_relleno.docx"
DOC_CU = DOCS / "Memoria_Spartum_cu.docx"
UC_PNG = DOCS / "diagrama_casos_uso_Spartum.png"
WIDTH_IN = 10.6


def fonts(*sizes):
    out = []
    for s in sizes:
        try:
            out.append(ImageFont.truetype("arial.ttf", s))
        except OSError:
            out.append(ImageFont.load_default())
    return out


def crop_whitespace(img: Image.Image, pad: int = 14) -> Image.Image:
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


def make_uc():
    # Lienzo apaisado compacto, tipografía grande
    W, H = 2000, 1180
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_actor, f_uc, f_h, f_rel = fonts(18, 15, 24, 12)

    draw.text((16, 10), "Spartum — Diagrama de casos de uso", fill=(25, 25, 25), font=f_h)

    sys = (220, 55, 1780, 1100)
    draw.rounded_rectangle(sys, radius=10, outline=(30, 30, 30), width=3)
    draw.text((sys[0] + 14, sys[1] + 8), "Spartum", fill=(30, 30, 30), font=f_actor)

    def stick(cx, cy, label):
        r = 14
        draw.ellipse([cx - r, cy - 46, cx + r, cy - 46 + 2 * r], outline=(30, 30, 30), width=2)
        draw.line([cx, cy - 46 + 2 * r, cx, cy + 14], fill=(30, 30, 30), width=2)
        draw.line([cx - 18, cy - 6, cx + 18, cy - 6], fill=(30, 30, 30), width=2)
        draw.line([cx, cy + 14, cx - 14, cy + 38], fill=(30, 30, 30), width=2)
        draw.line([cx, cy + 14, cx + 14, cy + 38], fill=(30, 30, 30), width=2)
        lines = label.split("\n")
        ty = cy + 44
        for i, l in enumerate(lines):
            tw = draw.textlength(l, font=f_actor)
            draw.text((cx - tw / 2, ty + i * 18), l, fill=(20, 20, 20), font=f_actor)
        return (cx, cy)

    # Actores (como el diagrama del alumno + roles del código)
    actors = {
        "Invitado": stick(100, 160, "Invitado"),
        "Cliente": stick(100, 420, "Cliente"),
        "Stripe": stick(100, 700, "Stripe"),
        "Monitor": stick(1900, 220, "Monitor"),
        "Admin": stick(1900, 520, "Administrador"),
        "Fisio": stick(1900, 820, "Fisioterapeuta"),
    }

    ovals = {}

    def oval(key, cx, cy, text, *, highlight=False):
        lines = text.split("\n")
        max_w = max(draw.textlength(l, font=f_uc) for l in lines)
        ow = int(max(max_w + 40, 170))
        oh = 30 + 18 * len(lines)
        x0, y0 = cx - ow // 2, cy - oh // 2
        fill = (255, 245, 235) if highlight else (250, 250, 250)
        outline = (196, 92, 38) if highlight else (40, 40, 40)
        draw.ellipse([x0, y0, x0 + ow, y0 + oh], outline=outline, width=2, fill=fill)
        ty = y0 + (oh - 16 * len(lines)) // 2
        for i, l in enumerate(lines):
            tw = draw.textlength(l, font=f_uc)
            draw.text((cx - tw / 2, ty + i * 17), l, fill=(15, 15, 15), font=f_uc)
        ovals[key] = (cx, cy, ow, oh, x0, y0)
        return ovals[key]

    def actor_link(actor, uc, side="left"):
        ax, ay = actors[actor]
        cx, cy, ow, oh, x0, y0 = ovals[uc]
        if side == "left":
            x1, x2 = ax + 22, x0
        else:
            x1, x2 = ax - 22, x0 + ow
        draw.line([x1, ay, x2, cy], fill=(70, 70, 70), width=2)

    def rel(uc_from, uc_to, kind="include"):
        """Flecha include/extend entre óvalos."""
        a = ovals[uc_from]
        b = ovals[uc_to]
        x1, y1 = a[0], a[1]
        x2, y2 = b[0], b[1]
        # borde a borde
        if abs(x2 - x1) >= abs(y2 - y1):
            if x2 >= x1:
                p1 = (a[0] + a[2] // 2, y1)
                p2 = (b[0] - b[2] // 2, y2)
            else:
                p1 = (a[0] - a[2] // 2, y1)
                p2 = (b[0] + b[2] // 2, y2)
        else:
            if y2 >= y1:
                p1 = (x1, a[1] + a[3] // 2)
                p2 = (x2, b[1] - b[3] // 2)
            else:
                p1 = (x1, a[1] - a[3] // 2)
                p2 = (x2, b[1] + b[3] // 2)
        # dashed
        steps = 16
        for i in range(steps):
            if i % 2 == 0:
                xa = p1[0] + (p2[0] - p1[0]) * i / steps
                ya = p1[1] + (p2[1] - p1[1]) * i / steps
                xb = p1[0] + (p2[0] - p1[0]) * min(i + 0.7, steps) / steps
                yb = p1[1] + (p2[1] - p1[1]) * min(i + 0.7, steps) / steps
                draw.line([xa, ya, xb, yb], fill=(90, 90, 90), width=1)
        # arrow
        draw.polygon(
            [(p2[0], p2[1]), (p2[0] - 7 if p2[0] >= p1[0] else p2[0] + 7, p2[1] - 4),
             (p2[0] - 7 if p2[0] >= p1[0] else p2[0] + 7, p2[1] + 4)],
            fill=(90, 90, 90),
        )
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 - 10
        label = f"«{kind}»"
        tw = draw.textlength(label, font=f_rel)
        draw.rectangle([mx - tw / 2 - 2, my - 2, mx + tw / 2 + 2, my + 14], fill="white")
        draw.text((mx - tw / 2, my), label, fill=(80, 80, 80), font=f_rel)

    # ---- Use cases (layout tipo alumno + novedades del código) ----
    # Columna cliente / invitado (izquierda-centro)
    oval("reg", 420, 150, "Registrarse")
    oval("gest_cuenta", 420, 280, "Gestionar cuenta")
    oval("consultar", 700, 150, "Consultar actividades")
    oval("comentar", 980, 120, "Comentar una sesión")
    oval("apuntarse", 700, 300, "Apuntarse a una clase", highlight=True)
    oval("verif_sub", 980, 300, "Verificar suscripción\nactiva")
    oval("contratar", 700, 450, "Contratar un plan", highlight=True)
    oval("cita", 700, 600, "Pedir cita de\nfisioterapia")
    oval("verif_fisio", 980, 600, "Verificar plan con\nfisioterapia")
    oval("contacto", 420, 520, "Enviar mensaje\nde contacto")
    # NUEVOS del código
    oval("qr", 420, 700, "Generar QR de\nentrada / salida", highlight=True)
    oval("ver_faltas", 420, 860, "Consultar mis faltas")

    # Columna monitor / admin (derecha)
    oval("mis_clases", 1280, 160, "Consultar mis clases")
    oval("solicitar", 1280, 300, "Solicitar alta de clase")
    oval("marcar_falta", 1280, 450, "Marcar falta de\nasistencia", highlight=True)
    oval("salas", 1280, 600, "Gestionar salas\ne inventario")
    oval("gest_act", 1550, 160, "Gestionar actividades")
    oval("resolver", 1550, 300, "Resolver solicitudes\nde clase")
    oval("gest_cli", 1550, 450, "Gestionar clientes")
    oval("gest_planes", 1550, 600, "Gestionar planes")
    oval("feedback", 1550, 750, "Atender feedback\ny tickets")
    oval("seguridad", 1550, 900, "Configurar seguridad")
    oval("citas_fisio", 1280, 820, "Consultar y gestionar\ncitas")

    # Asociaciones actores
    actor_link("Invitado", "reg", "left")
    for uc in ["consultar", "comentar", "apuntarse", "contratar", "cita", "contacto", "gest_cuenta", "qr", "ver_faltas"]:
        actor_link("Cliente", uc, "left")
    actor_link("Stripe", "contratar", "left")

    for uc in ["mis_clases", "solicitar", "marcar_falta", "salas"]:
        actor_link("Monitor", uc, "right")
    for uc in ["gest_act", "resolver", "gest_cli", "gest_planes", "feedback", "seguridad", "salas"]:
        actor_link("Admin", uc, "right")
    actor_link("Fisio", "citas_fisio", "right")

    # include / extend (como el diagrama del alumno)
    rel("comentar", "consultar", "extend")
    rel("apuntarse", "verif_sub", "include")
    rel("cita", "verif_fisio", "include")

    # Leyenda
    draw.rounded_rectangle([240, 1020, 1100, 1085], radius=5, outline=(196, 92, 38), width=2, fill=(255, 245, 235))
    draw.text((255, 1035), "Naranja = flujos clave: reserva, pago, QR entrada/salida, faltas (monitor).", fill=(90, 40, 20), font=f_rel)
    draw.text((255, 1058), "QR alterna entrada/salida. El monitor registra faltas de asistencia.", fill=(90, 40, 20), font=f_rel)

    img = crop_whitespace(img, pad=12)
    img.save(UC_PNG)
    print("UC", img.size)


def replace_image(doc: Document, heading: str, path: Path):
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
            for drawing in p._element.xpath(".//w:drawing"):
                drawing.getparent().remove(drawing)
            p.add_run().add_picture(str(path), width=Inches(WIDTH_IN))
            print("Replaced", heading)
            return
    print("Missing image under", heading)


def update_text(doc: Document):
    for p in doc.paragraphs:
        t = p.text.strip()
        if "Invitado, Cliente, Monitor" in t or t.startswith("El diagrama de casos de uso"):
            if "QR" in t and "faltas" in t.lower():
                continue
            for r in p.runs:
                r.text = ""
            msg = (
                "El diagrama de casos de uso refleja los actores del sistema (Invitado, Cliente, Monitor, "
                "Administrador, Fisioterapeuta y Stripe) y los flujos implementados en el código. "
                "Incluye «include» (verificar suscripción / plan con fisio) y «extend» (comentar sesión). "
                "Añadidos respecto al diseño inicial: generar QR de entrada/salida (cliente) y marcar falta "
                "de asistencia (monitor), además de consultar faltas por el socio."
            )
            if p.runs:
                p.runs[0].text = msg
            else:
                p.add_run(msg)
            break


def main():
    make_uc()
    doc = Document(str(DOC))
    replace_image(doc, "6.2. Diagrama de casos de uso", UC_PNG)
    update_text(doc)
    try:
        doc.save(str(DOC))
        print("Saved", DOC)
        shutil.copy2(DOC, DOC_CU)
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED ->", DOC_CU)


if __name__ == "__main__":
    main()

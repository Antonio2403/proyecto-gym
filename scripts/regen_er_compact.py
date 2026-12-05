# -*- coding: utf-8 -*-
"""
E/R compacto a alta resolución para página A4 apaisada completa.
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
ER_PNG = DOCS / "diagrama_ER_Spartum.png"

# A4 landscape útil (márgenes ~1 cm): ~27.7 cm anchos
WIDTH_IN = 10.9

BORDER = (40, 40, 40)
FILL = (248, 248, 248)
HEADER = (50, 50, 50)
LINE = (55, 55, 55)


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


def make_er():
    # ~300 dpi sobre ~10.9" × ~7.0" → nitidez en página apaisada
    W, H = 3270, 2100
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s = fonts(26, 20)

    BW = 430
    TITLE_H = 36
    PAD = 6
    LINE_H = 26

    def box_h(n):
        return TITLE_H + PAD + LINE_H * n + PAD

    # 5 columnas, aprovecha alto de página (sin título ni etiquetas de zona)
    L0, L1 = 40, 520
    C0, C1, C2 = 1020, 1520, 2020
    R0 = 2600

    # Distribución vertical para llenar ~A4 apaisada a 300 dpi
    specs = [
        ("salas", L0, 40, ["id PK", "nombre", "capacidad"]),
        ("materiales", L0, 480, ["id PK", "sala_id FK", "nombre"]),
        ("actividades", L1, 820, ["id PK", "monitor_id", "sala_id", "plazas"]),
        ("actividad_dias", L1, 1300, ["actividad_id FK", "dia_semana"]),
        ("actividad_sesion_cancelada", L0, 1700, ["act+fecha PK", "inscritos"]),
        ("monitores", C0, 40, ["id PK", "usuario_id 1:1"]),
        ("solicitudes", C0, 480, ["id PK", "monitor_id", "admin_id"]),
        ("administradores", C0, 980, ["id PK", "usuario_id 1:1"]),
        ("clientes", C1, 40, ["id PK", "usuario_id 1:1"]),
        ("cliente_subscripcion", C1, 480, ["cliente_id", "subscripcion_id"]),
        ("subscripciones", C1, 900, ["id PK", "precio", "n_clases"]),
        ("falta_asistencia", C1, 1380, ["cliente_id", "actividad_id"]),
        ("citas", C2, 40, ["cliente_id", "fisio_id", "fecha"]),
        ("inscripciones", C2, 600, ["cliente_id", "actividad_id"]),
        ("comentarios", C2, 1100, ["cliente_id", "actividad_id"]),
        ("fisioterapeutas", R0, 40, ["id PK", "usuario_id"]),
        ("usuarios", R0, 540, ["id PK", "email UQ", "clave", "bloqueo_*"]),
        ("acceso_centro", R0, 1100, ["usuario_id", "tipo E/S"]),
        ("recuperacion_cuenta_ticket", R0, 1600, ["usuario_id", "codigo"]),
    ]

    hit_pad = 4
    rects = {}

    for name, x, y0, fields in specs:
        bh = box_h(len(fields))
        draw.rounded_rectangle([x, y0, x + BW, y0 + bh], radius=6, outline=BORDER, width=3, fill=FILL)
        draw.rectangle([x, y0, x + BW, y0 + TITLE_H], fill=HEADER)
        title = name
        if draw.textlength(name, font=f_t) > BW - 12:
            title = name[:18] + "…"
        draw.text((x + 8, y0 + 4), title, fill="white", font=f_t)
        for i, f in enumerate(fields):
            draw.text((x + 8, y0 + TITLE_H + PAD + i * LINE_H), f, fill=(25, 25, 25), font=f_s)
        rects[name] = (x, y0, BW, bh)

    def seg_hits(x1, y1, x2, y2, box):
        bx, by, bw, bh = box
        bx -= hit_pad
        by -= hit_pad
        bw += 2 * hit_pad
        bh += 2 * hit_pad
        xa, xb = sorted((x1, x2))
        ya, yb = sorted((y1, y2))
        if abs(y1 - y2) <= 1:
            yv = (y1 + y2) / 2
            return by < yv < by + bh and xa < bx + bw and xb > bx
        if abs(x1 - x2) <= 1:
            xv = (x1 + x2) / 2
            return bx < xv < bx + bw and ya < by + bh and yb > by
        return False

    def path_clear(pts, ignore):
        ign = set(ignore)
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            if (x1, y1) == (x2, y2):
                continue
            for name, box in rects.items():
                if name in ign:
                    continue
                if seg_hits(x1, y1, x2, y2, box):
                    return False
        return True

    def attach(name, side, frac=0.5):
        x, y0, w, h = rects[name]
        frac = max(0.22, min(0.78, frac))
        if side == "left":
            return (x, y0 + h * frac)
        if side == "right":
            return (x + w, y0 + h * frac)
        if side == "top":
            return (x + w * frac, y0)
        return (x + w * frac, y0 + h)

    def clean(pts):
        pts = [(int(round(x)), int(round(y))) for x, y in pts]
        out = [pts[0]]
        for p in pts[1:]:
            if p != out[-1]:
                out.append(p)
        return out

    def plen(pts):
        return sum(
            abs(pts[i][0] - pts[i + 1][0]) + abs(pts[i][1] - pts[i + 1][1]) for i in range(len(pts) - 1)
        )

    xs_all = sorted({r[0] for r in rects.values()} | {r[0] + r[2] for r in rects.values()})
    ys_all = sorted({r[1] for r in rects.values()} | {r[1] + r[3] for r in rects.values()})
    col_ch = [20]
    for i in range(len(xs_all) - 1):
        if xs_all[i + 1] - xs_all[i] >= 40:
            col_ch.append((xs_all[i] + xs_all[i + 1]) / 2)
    col_ch.append(W - 20)
    row_ch = [20]
    for i in range(len(ys_all) - 1):
        if ys_all[i + 1] - ys_all[i] >= 30:
            row_ch.append((ys_all[i] + ys_all[i + 1]) / 2)
    row_ch.append(H - 20)

    def route(a, b):
        ax, ay, aw, ah = rects[a]
        bx, by, bw, bh = rects[b]
        acx, acy = ax + aw / 2, ay + ah / 2
        bcx, bcy = bx + bw / 2, by + bh / 2
        cands = []

        def blocked_h():
            y = (acy + bcy) / 2
            x1, x2 = sorted((acx, bcx))
            for n, (rx, ry, rw, rh) in rects.items():
                if n in (a, b):
                    continue
                if ry < y < ry + rh and x1 < rx + rw / 2 < x2:
                    return True
            return False

        def blocked_v():
            x = (acx + bcx) / 2
            y1, y2 = sorted((acy, bcy))
            for n, (rx, ry, rw, rh) in rects.items():
                if n in (a, b):
                    continue
                if rx < x < rx + rw and y1 < ry + rh / 2 < y2:
                    return True
            return False

        if abs(ay - by) < 60 and not blocked_h():
            p1 = attach(a, "right" if bcx > acx else "left")
            p2 = attach(b, "left" if bcx > acx else "right")
            cands.append([p1, p2])
        if abs(ax - bx) < 60 and not blocked_v():
            p1 = attach(a, "bottom" if bcy > acy else "top")
            p2 = attach(b, "top" if bcy > acy else "bottom")
            cands.append([p1, p2])

        for mx in col_ch:
            p1 = attach(a, "right" if mx > acx else "left", 0.4)
            p2 = attach(b, "left" if mx < bcx else "right", 0.4)
            cands.append([p1, (mx, p1[1]), (mx, p2[1]), p2])
        for my in row_ch:
            for mx in col_ch:
                p1 = attach(a, "right" if mx > acx else "left", 0.35)
                p2 = attach(b, "left" if mx < bcx else "right", 0.35)
                cands.append([p1, (mx, p1[1]), (mx, my), (p2[0], my), p2])
        for mx in (min(ax, bx) - 36, max(ax + aw, bx + bw) + 36):
            p1 = attach(a, "left" if mx < acx else "right", 0.4)
            p2 = attach(b, "left" if mx < bcx else "right", 0.4)
            cands.append([p1, (mx, p1[1]), (mx, p2[1]), p2])
        for my in (min(ay, by) - 28, max(ay + ah, by + bh) + 28):
            p1 = attach(a, "top" if my < acy else "bottom")
            p2 = attach(b, "top" if my < bcy else "bottom")
            cands.append([p1, (p1[0], my), (p2[0], my), p2])

        best, best_l = None, 1e18
        for pts in cands:
            pts = clean(pts)
            if len(pts) < 2 or not path_clear(pts, (a, b)):
                continue
            L = plen(pts)
            if L < best_l:
                best, best_l = pts, L
        if best:
            return best
        my = 90
        p1, p2 = attach(a, "top"), attach(b, "top")
        return clean([p1, (p1[0], my), (p2[0], my), p2])

    def link(a, b, label=""):
        if a not in rects or b not in rects:
            return
        pts = route(a, b)
        for i in range(len(pts) - 1):
            draw.line([pts[i], pts[i + 1]], fill=LINE, width=3)
        if label:
            bi, bl = 0, -1
            for i in range(len(pts) - 1):
                L = abs(pts[i][0] - pts[i + 1][0]) + abs(pts[i][1] - pts[i + 1][1])
                if L > bl:
                    bi, bl = i, L
            x1, y1 = pts[bi]
            x2, y2 = pts[bi + 1]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            tw = draw.textlength(label, font=f_s)
            draw.rectangle([mx - tw / 2 - 4, my - 12, mx + tw / 2 + 4, my + 10], fill="white")
            draw.text((mx - tw / 2, my - 10), label, fill=LINE, font=f_s)

    link("usuarios", "administradores", "1:1")
    link("usuarios", "monitores", "1:1")
    link("usuarios", "clientes", "1:1")
    link("usuarios", "fisioterapeutas", "1:1")
    link("usuarios", "acceso_centro", "1:N")
    link("usuarios", "recuperacion_cuenta_ticket", "1:N")
    link("administradores", "solicitudes", "1:N")
    link("monitores", "solicitudes", "1:N")
    link("monitores", "actividades", "1:N")
    link("salas", "materiales", "1:N")
    link("salas", "actividades", "1:N")
    link("actividades", "actividad_dias", "1:N")
    link("actividades", "actividad_sesion_cancelada", "1:N")
    link("actividades", "inscripciones", "1:N")
    link("actividades", "comentarios", "1:N")
    link("actividades", "falta_asistencia", "1:N")
    link("clientes", "cliente_subscripcion", "1:N")
    link("subscripciones", "cliente_subscripcion", "1:N")
    link("clientes", "citas", "1:N")
    link("fisioterapeutas", "citas", "1:N")
    link("clientes", "inscripciones", "1:N")
    link("clientes", "comentarios", "1:N")
    link("clientes", "falta_asistencia", "1:N")

    out = crop_whitespace(img, pad=24)
    out.save(ER_PNG, dpi=(300, 300))
    print("ER", out.size)


def replace_image(doc: Document, heading: str, path: Path, width_in: float):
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
            p.add_run().add_picture(str(path), width=Inches(width_in))
            print("Replaced", heading, "width", width_in)
            return True
    print("NO IMAGE", heading)
    return False


def main():
    make_er()
    doc = Document(str(DOC))
    # Ancho útil sección apaisada (A4 L − márgenes ~1 cm)
    replace_image(doc, "6.5. Modelo entidad-relación", ER_PNG, WIDTH_IN)
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("El modelo E/R refleja el esquema MySQL"):
            new = (
                "El modelo E/R refleja el esquema MySQL real de Spartum: "
                "usuarios como hub de roles (admin, monitor, cliente, fisio), "
                "instalaciones y actividades a la izquierda, y el bloque de negocio "
                "(planes, reservas, citas, faltas) en el centro. "
                "Solo se muestran entidades con relación; el detalle de atributos está en el apartado 6.6."
            )
            if p.runs:
                p.runs[0].text = new
                for r in p.runs[1:]:
                    r.text = ""
            else:
                p.add_run(new)
            break
    try:
        doc.save(str(DOC))
        print("Saved", DOC)
        if DOC_CU.exists():
            shutil.copy2(DOC, DOC_CU)
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED ->", DOC_CU)


if __name__ == "__main__":
    main()

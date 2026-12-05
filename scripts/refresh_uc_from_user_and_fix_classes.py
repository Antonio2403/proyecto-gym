# -*- coding: utf-8 -*-
"""
1) Casos de uso: usar el diagrama del alumno (más completo, include/extend).
2) Clases: regenerar compacto, más métodos del código, herencia limpia sin solapes.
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
CLASS_PNG = DOCS / "diagrama_clases_Spartum.png"

USER_UC = Path(
    r"C:\Users\anton\.cursor\projects\c-xampp-htdocs-proyecto-gym\assets"
    r"\c__Users_anton_AppData_Roaming_Cursor_User_workspaceStorage_"
    r"6f03d243aff7f4696fda89b87092c065_images_Diagrama_de_casos_de_usos_Spartum-"
    r"7c68c251-c76f-4c97-b6fc-a585807b7077.png"
)

WIDTH_IN = 10.6


def fonts(*sizes):
    out = []
    for s in sizes:
        try:
            out.append(ImageFont.truetype("arial.ttf", s))
        except OSError:
            out.append(ImageFont.load_default())
    return out


def crop_whitespace(img: Image.Image, pad: int = 12) -> Image.Image:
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


def use_student_usecase():
    """Copia el diagrama del alumno y lo normaliza (fondo blanco, crop)."""
    if not USER_UC.exists():
        raise SystemExit(f"No encuentro el diagrama del alumno: {USER_UC}")
    img = Image.open(USER_UC).convert("RGB")
    # Si el fondo no es blanco puro, dejarlo; solo guardar a alta calidad
    img.save(UC_PNG, "PNG")
    print("UC from student diagram ->", UC_PNG, img.size)


def make_classes():
    """Diagrama de clases compacto; las líneas pueden cruzarse."""
    W, H = 1680, 920
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s, f_tiny, f_h = fonts(13, 11, 10, 18)

    draw.text((12, 6), "Spartum — Diagrama de clases (MVC PHP)", fill=(25, 25, 25), font=f_h)
    boxes = {}

    def class_box(name, x, y, methods, *, stereotype=None, header_color=(45, 45, 45), w=168):
        pad, line_h, title_h = 3, 12, 18
        stereo_h = 11 if stereotype else 0
        n = max(len(methods or []), 1)
        bh = title_h + stereo_h + pad + line_h * n + pad
        draw.rounded_rectangle(
            [x, y, x + w, y + bh], radius=3, outline=(35, 35, 35), width=2, fill=(252, 252, 252)
        )
        draw.rectangle([x, y, x + w, y + title_h + stereo_h], fill=header_color)
        name_draw = name
        if draw.textlength(name_draw, font=f_t) > w - 6:
            while len(name_draw) > 4 and draw.textlength(name_draw + "…", font=f_t) > w - 6:
                name_draw = name_draw[:-1]
            name_draw += "…"
        if stereotype:
            tw = draw.textlength(stereotype, font=f_tiny)
            draw.text((x + (w - tw) / 2, y), stereotype, fill=(220, 220, 220), font=f_tiny)
            draw.text((x + 4, y + stereo_h), name_draw, fill="white", font=f_t)
        else:
            draw.text((x + 4, y + 1), name_draw, fill="white", font=f_t)
        yy = y + title_h + stereo_h + pad
        draw.line([x + 2, yy - 2, x + w - 2, yy - 2], fill=(190, 190, 190), width=1)
        for line in methods or []:
            txt = line
            if draw.textlength(txt, font=f_tiny) > w - 8:
                while len(txt) > 4 and draw.textlength(txt + "…", font=f_tiny) > w - 8:
                    txt = txt[:-1]
                txt += "…"
            draw.text((x + 3, yy), txt, fill=(25, 25, 25), font=f_tiny)
            yy += line_h
        boxes[name] = (x, y, w, bh)
        return boxes[name]

    def edge(a, b):
        ax, ay, aw, ah = boxes[a]
        bx, by, bw, bh = boxes[b]
        acx, acy = ax + aw / 2, ay + ah / 2
        bcx, bcy = bx + bw / 2, by + bh / 2
        if abs(acx - bcx) >= abs(acy - bcy):
            p1 = (ax + aw, acy) if bcx >= acx else (ax, acy)
            p2 = (bx, bcy) if bcx >= acx else (bx + bw, bcy)
        else:
            p1 = (acx, ay + ah) if bcy >= acy else (acx, ay)
            p2 = (bcx, by) if bcy >= acy else (bcx, by + bh)
        return p1, p2

    def assoc(a, b, label="", dashed=False, color=(80, 80, 80)):
        if a not in boxes or b not in boxes:
            return
        p1, p2 = edge(a, b)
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
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            tw = draw.textlength(label, font=f_tiny)
            draw.rectangle([mx - tw / 2 - 1, my - 6, mx + tw / 2 + 1, my + 5], fill="white")
            draw.text((mx - tw / 2, my - 5), label, fill=color, font=f_tiny)

    def inherit_tree(parent, children):
        px, py, pw, ph = boxes[parent]
        child_tops = [(boxes[c][0] + boxes[c][2] / 2, boxes[c][1]) for c in children]
        gap = min(cy for _, cy in child_tops) - (py + ph)
        bar_y = py + ph + max(gap * 0.4, 12)
        stem_x = px + pw / 2
        draw.line([stem_x, py + ph + 10, stem_x, bar_y], fill=(35, 35, 35), width=2)
        draw.polygon(
            [(stem_x, py + ph), (stem_x - 6, py + ph + 10), (stem_x + 6, py + ph + 10)],
            outline=(35, 35, 35),
            fill="white",
        )
        xs = [t[0] for t in child_tops]
        draw.line([min(xs), bar_y, max(xs), bar_y], fill=(35, 35, 35), width=2)
        for x, y in child_tops:
            draw.line([x, bar_y, x, y], fill=(35, 35, 35), width=2)

    # ——— Control ———
    draw.text((10, 28), "Controladores", fill=(100, 100, 100), font=f_s)
    class_box(
        "Controller",
        740,
        42,
        ["# requireRole()", "# renderFrontend()", "# renderAdmin()"],
        stereotype="«abstract»",
        header_color=(55, 70, 100),
        w=190,
    )
    cw, g = 168, 10
    y1, y2 = 130, 245
    row1 = [
        ("LoginControlador", ["+ login()", "+ logout()"]),
        ("UsuarioControlador", ["+ registrar()", "+ confirmarCuenta()"]),
        ("PagoControlador", ["+ crearIntentoPago()", "+ exito()"]),
        ("InscripcionControlador", ["+ inscribirse()", "+ cancelar()"]),
        ("ActividadControlador", ["+ crear()", "+ editar()"]),
    ]
    row2 = [
        ("MonitorControlador", ["+ misClases()", "+ marcarFalta()"]),
        ("AccesoCentroControlador", ["+ generar()", "+ ver()"]),
        ("FisioControlador", ["+ solicitar()", "+ misCitas()"]),
        ("AdminControlador", ["+ verClientes()", "+ verSolicitudes()"]),
    ]
    for i, (n, m) in enumerate(row1):
        class_box(n, 12 + i * (cw + g), y1, m, header_color=(70, 90, 130), w=cw)
    x2 = 12 + ((5 * cw + 4 * g) - (4 * cw + 3 * g)) / 2
    for i, (n, m) in enumerate(row2):
        class_box(n, x2 + i * (cw + g), y2, m, header_color=(70, 90, 130), w=cw)
    inherit_tree("Controller", [c[0] for c in row1] + [c[0] for c in row2])

    # ——— Servicio ———
    y_svc = 370
    draw.text((10, y_svc - 14), "Servicio", fill=(100, 100, 100), font=f_s)
    class_box(
        "ReservaActividadServicio",
        680,
        y_svc,
        ["+ reservar()", "+ cancelar()", "- enviarConfirmacion()"],
        stereotype="«service»",
        header_color=(130, 85, 40),
        w=220,
    )

    # ——— Dominio ———
    y_dom = 500
    draw.text((10, y_dom - 14), "Dominio / modelos", fill=(100, 100, 100), font=f_s)
    mw, gm = 175, 12
    top = [
        ("Actividad", ["+ guardar()", "+ sesionCanceladaPorMinimo()"], (40, 105, 70)),
        ("Inscripcion", ["+ inscribir()", "+ cancelar()"], (40, 105, 70)),
        ("Usuario", ["+ registrar()", "+ confirmarEmailConToken()"], (40, 105, 70)),
        ("Subscripcion", ["+ crear()", "+ obtenerActivasCatalogo()"], (40, 105, 70)),
        ("ClienteSubscripcion", ["+ obtenerActivaPorUsuarioId()", "+ cupoReservasSemana()"], (40, 105, 70)),
        ("AccesoCentro", ["+ generar()", "+ siguienteTipo()"], (160, 80, 40)),
    ]
    for i, (n, m, col) in enumerate(top):
        class_box(n, 12 + i * (mw + gm), y_dom, m, header_color=col, w=mw)

    y_roles = 680
    bottom = [
        ("Sala", ["+ crear()", "+ obtenerTodas()"], (40, 105, 70), 148),
        ("FaltaAsistencia", ["+ poner()", "+ quitar()"], (160, 80, 40), 158),
        ("Cliente", ["+ registrar()", "+ cancelarPlanActivo()"], (50, 120, 80), 168),
        ("Monitor", ["+ guardar()", "+ idPorUsuarioId()"], (50, 120, 80), 168),
        ("Admin", ["+ crearMonitor()"], (50, 120, 80), 140),
        ("Comentario", ["+ crear()", "+ listarPorSesion()"], (40, 105, 70), 168),
        ("Cita", ["+ crear()", "+ confirmarSiSuya()"], (40, 105, 70), 158),
        ("Fisioterapeuta", ["+ crear()", "+ porUsuarioId()"], (40, 105, 70), 168),
    ]
    x = 12
    gap_b = 14
    for n, m, col, w in bottom:
        class_box(n, x, y_roles, m, header_color=col, w=w)
        x += w + gap_b

    # ——— Infra ———
    y_inf = 810
    draw.text((10, y_inf - 14), "Infraestructura", fill=(100, 100, 100), font=f_s)
    class_box(
        "BasedeDatos",
        720,
        y_inf,
        ["+ Conectar(): PDO"],
        stereotype="«factory»",
        header_color=(70, 70, 70),
        w=190,
    )

    # Asociaciones: cada relación con color propio (línea + etiqueta)
    assoc("InscripcionControlador", "ReservaActividadServicio", "usa", dashed=True, color=(180, 90, 20))
    assoc("ReservaActividadServicio", "Inscripcion", "usa", dashed=True, color=(200, 120, 40))
    assoc("ReservaActividadServicio", "Actividad", "usa", dashed=True, color=(160, 70, 30))
    assoc("PagoControlador", "ClienteSubscripcion", "activa", dashed=True, color=(0, 120, 180))
    assoc("PagoControlador", "Subscripcion", "lee", dashed=True, color=(0, 150, 160))
    assoc("AccesoCentroControlador", "AccesoCentro", "QR", dashed=True, color=(200, 80, 40))
    assoc("MonitorControlador", "FaltaAsistencia", "faltas", dashed=True, color=(170, 50, 90))
    assoc("FisioControlador", "Cita", "citas", dashed=True, color=(100, 60, 160))
    assoc("LoginControlador", "Usuario", "auth", dashed=True, color=(50, 80, 160))
    assoc("ActividadControlador", "Actividad", "CRUD", dashed=True, color=(40, 110, 140))
    assoc("Actividad", "Inscripcion", "1..*", color=(30, 130, 70))
    assoc("Sala", "Actividad", "1..*", color=(20, 150, 90))
    assoc("Actividad", "Comentario", "1..*", color=(60, 140, 50))
    assoc("Subscripcion", "ClienteSubscripcion", "1..*", color=(0, 100, 120))
    assoc("Usuario", "AccesoCentro", "1..*", color=(190, 100, 30))
    assoc("Fisioterapeuta", "Cita", "1..*", color=(120, 50, 140))
    assoc("Inscripcion", "BasedeDatos", "PDO", dashed=True, color=(90, 90, 90))
    assoc("Actividad", "BasedeDatos", "PDO", dashed=True, color=(120, 120, 120))

    inherit_tree("Usuario", ["Cliente", "Monitor", "Admin"])

    img = crop_whitespace(img, pad=10)
    img.save(CLASS_PNG)
    print("CLASS", img.size)


def replace_first_image_after_heading(doc: Document, heading: str, image_path: Path, width_in: float):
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
            run = p.add_run()
            run.add_picture(str(image_path), width=Inches(width_in))
            print("Replaced after", heading)
            return True
    print("NO IMAGE after", heading)
    return False


def main():
    use_student_usecase()
    make_classes()
    doc = Document(str(DOC))
    replace_first_image_after_heading(doc, "6.2. Diagrama de casos de uso", UC_PNG, WIDTH_IN)
    replace_first_image_after_heading(doc, "6.3. Diagrama de clases (≥6)", CLASS_PNG, WIDTH_IN)

    # Actualizar texto introductorio de 6.2 si menciona el catálogo CU01
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("El diagrama de casos de uso agrupa los CU01"):
            for r in p.runs:
                r.text = ""
            if p.runs:
                p.runs[0].text = (
                    "El diagrama de casos de uso (elaborado para la memoria) muestra los actores "
                    "Invitado, Cliente, Monitor, Administrador, Fisioterapeuta y Stripe, con relaciones "
                    "«include» (verificar suscripción / plan con fisio) y «extend» (comentar sesión). "
                    "Se incluye en página apaisada."
                )
            break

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

# -*- coding: utf-8 -*-
"""§6.3 Diagrama de clases UML a partir del código real (MVC PHP)."""
from __future__ import annotations

import copy
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Inches
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOCS = ROOT / "docs"
DOC = DOCS / "Memoria_Spartum_relleno.docx"
DOC_CU = DOCS / "Memoria_Spartum_cu.docx"
CLASS_PNG = DOCS / "diagrama_clases_Spartum.png"

FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)
LANDSCAPE_IMG_WIDTH_IN = 10.6


def fonts(*sizes):
    out = []
    for s in sizes:
        try:
            out.append(ImageFont.truetype("arial.ttf", s))
        except OSError:
            out.append(ImageFont.load_default())
    return out


def crop_whitespace(img: Image.Image, pad: int = 18) -> Image.Image:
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
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    body = paragraph.part.element.body
    sect_pr_list = body.xpath("./w:sectPr")
    base = copy.deepcopy(sect_pr_list[0])
    for child in list(base):
        if child.tag == qn("w:type"):
            base.remove(child)
    typ = OxmlElement("w:type")
    typ.set(qn("w:val"), "nextPage")
    base.insert(0, typ)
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
    pgMar = base.find(qn("w:pgMar"))
    if pgMar is None:
        pgMar = OxmlElement("w:pgMar")
        base.append(pgMar)
    if landscape:
        for k, v in [("top", "567"), ("bottom", "567"), ("left", "567"), ("right", "567"),
                     ("header", "708"), ("footer", "708"), ("gutter", "0")]:
            pgMar.set(qn(f"w:{k}"), v)
    else:
        for k, v in [("top", "1134"), ("bottom", "1134"), ("left", "1134"), ("right", "1134"),
                     ("header", "708"), ("footer", "708"), ("gutter", "0")]:
            pgMar.set(qn(f"w:{k}"), v)
    pPr = new_el.get_or_add_pPr()
    for old in pPr.xpath("./w:sectPr"):
        pPr.remove(old)
    pPr.append(base)
    return np


# ---------- Diagrama ----------

def make_class_diagram():
    """UML de clases (capa MVC + dominio) según app/ y core/."""
    W, H = 3000, 1680
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_s, f_tiny, f_h = fonts(13, 11, 10, 20)

    draw.text((24, 12), "Spartum — Diagrama de clases (MVC PHP)", fill=(25, 25, 25), font=f_h)

    boxes = {}  # name -> (x,y,w,h)

    def class_box(name, x, y, attrs, methods, *, stereotype=None, header_color=(45, 45, 45), w=250):
        pad = 5
        line_h = 13
        title_h = 22
        stereo_h = 14 if stereotype else 0
        body_lines = (attrs or []) + (["—"] if attrs and methods else []) + (methods or [])
        # separator after attrs
        n_attr = len(attrs or [])
        bh = title_h + stereo_h + pad + line_h * max(len(body_lines), 1) + pad + 4
        # extra for two separators
        if attrs and methods:
            bh += 4
        draw.rounded_rectangle([x, y, x + w, y + bh], radius=4, outline=(40, 40, 40), width=2, fill=(250, 250, 250))
        draw.rectangle([x, y, x + w, y + title_h + stereo_h], fill=header_color)
        if stereotype:
            tw = draw.textlength(stereotype, font=f_tiny)
            draw.text((x + (w - tw) / 2, y + 2), stereotype, fill=(220, 220, 220), font=f_tiny)
            draw.text((x + 8, y + stereo_h + 2), name, fill="white", font=f_t)
        else:
            draw.text((x + 8, y + 3), name, fill="white", font=f_t)
        # body
        yy = y + title_h + stereo_h + pad
        draw.line([x + 2, yy - 2, x + w - 2, yy - 2], fill=(180, 180, 180), width=1)
        for i, line in enumerate(attrs or []):
            draw.text((x + 6, yy), line, fill=(30, 30, 30), font=f_tiny)
            yy += line_h
        if attrs and methods:
            draw.line([x + 2, yy, x + w - 2, yy], fill=(180, 180, 180), width=1)
            yy += 3
        for line in methods or []:
            draw.text((x + 6, yy), line, fill=(30, 30, 30), font=f_tiny)
            yy += line_h
        boxes[name] = (x, y, w, bh)
        return boxes[name]

    def center(name):
        x, y, w, h = boxes[name]
        return x + w // 2, y + h // 2

    def bottom(name):
        x, y, w, h = boxes[name]
        return x + w // 2, y + h

    def top(name):
        x, y, w, h = boxes[name]
        return x + w // 2, y

    def inherit(child, parent):
        """Flecha generalización (triángulo vacío hacia el padre)."""
        x1, y1 = top(child)
        x2, y2 = bottom(parent)
        # línea hasta cerca del triángulo
        tip_y = y2 + 2
        draw.line([x1, y1, x1, (y1 + tip_y) // 2, x2, (y1 + tip_y) // 2, x2, tip_y + 12], fill=(40, 40, 40), width=2)
        # triángulo
        draw.polygon([(x2, tip_y), (x2 - 8, tip_y + 14), (x2 + 8, tip_y + 14)], outline=(40, 40, 40), fill="white")

    def assoc(a, b, label="", dashed=False, color=(70, 70, 70)):
        ax, ay, aw, ah = boxes[a]
        bx, by, bw, bh = boxes[b]
        # desde borde inferior/superior/lateral según posición
        acx, acy = ax + aw // 2, ay + ah // 2
        bcx, bcy = bx + bw // 2, by + bh // 2
        if abs(acx - bcx) >= abs(acy - bcy):
            if bcx >= acx:
                p1 = (ax + aw, acy)
                p2 = (bx, bcy)
            else:
                p1 = (ax, acy)
                p2 = (bx + bw, bcy)
        else:
            if bcy >= acy:
                p1 = (acx, ay + ah)
                p2 = (bcx, by)
            else:
                p1 = (acx, ay)
                p2 = (bcx, by + bh)
        if dashed:
            steps = 18
            for i in range(steps):
                if i % 2 == 0:
                    xa = p1[0] + (p2[0] - p1[0]) * i / steps
                    ya = p1[1] + (p2[1] - p1[1]) * i / steps
                    xb = p1[0] + (p2[0] - p1[0]) * min(i + 0.7, steps) / steps
                    yb = p1[1] + (p2[1] - p1[1]) * min(i + 0.7, steps) / steps
                    draw.line([xa, ya, xb, yb], fill=color, width=1)
        else:
            draw.line([p1, p2], fill=color, width=2)
        if label:
            mx, my = (p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2
            tw = draw.textlength(label, font=f_tiny)
            draw.rectangle([mx - tw / 2 - 2, my - 8, mx + tw / 2 + 2, my + 6], fill="white")
            draw.text((mx - tw / 2, my - 7), label, fill=color, font=f_tiny)

    # ---- Capa controladores ----
    draw.text((24, 48), "Capa presentacion / control", fill=(120, 120, 120), font=f_s)

    class_box(
        "Controller", 40, 70,
        ["# requireRole()", "# renderFrontend()", "# renderAdmin()"],
        [],
        stereotype="«abstract»",
        header_color=(55, 70, 100),
        w=220,
    )

    ctrl_y = 70
    controllers = [
        ("LoginControlador", 300, ["+ login()", "+ logout()", "+ estadoSesion()"]),
        ("UsuarioControlador", 560, ["+ registrar()", "+ confirmarCuenta()", "+ darseDeBaja()"]),
        ("PagoControlador", 820, ["+ crearIntentoPago()", "+ exito()", "+ cancelado()"]),
        ("InscripcionControlador", 1080, ["+ inscribirse()", "+ cancelar()", "+ misIncripciones()"]),
        ("ActividadControlador", 1360, ["+ crearActividad()", "+ editarActividad()", "+ eliminarActividad()"]),
        ("MonitorControlador", 1640, ["+ misClases()", "+ marcarFalta()", "+ crearSolicitud()"]),
        ("AccesoCentroControlador", 1920, ["+ panel()", "+ generar()", "+ ver()"]),
        ("FisioControlador", 2200, ["+ solicitar()", "+ misCitas()", "+ cancelarCita()"]),
        ("AdminControlador", 2480, ["+ verClientes()", "+ crearMonitor()", "+ verSolicitudes()"]),
    ]
    for name, x, methods in controllers:
        class_box(name, x, ctrl_y, [], methods, header_color=(70, 90, 130), w=250)

    # herencia controllers
    for name, _, _ in controllers:
        inherit(name, "Controller")

    # ---- Servicio ----
    draw.text((24, 320), "Capa servicios", fill=(120, 120, 120), font=f_s)
    class_box(
        "ReservaActividadServicio",
        1080,
        340,
        [],
        ["+ reservar()", "+ cancelar()", "- enviarConfirmacion()"],
        stereotype="«service»",
        header_color=(120, 80, 40),
        w=280,
    )

    # ---- Dominio / modelos ----
    draw.text((24, 480), "Capa dominio / modelos", fill=(120, 120, 120), font=f_s)

    class_box(
        "Usuario",
        820,
        500,
        ["- id, DNI, email, clave", "- telefono, emailConfirmado"],
        ["+ confirmarEmailConToken()", "+ persistirComoNuevoCliente()"],
        header_color=(40, 100, 70),
        w=280,
    )
    class_box(
        "Cliente",
        520,
        720,
        ["- metodoPago"],
        ["+ registrar()", "+ perfilReservaPorUsuarioId()"],
        header_color=(50, 120, 80),
        w=250,
    )
    class_box(
        "Monitor",
        820,
        720,
        ["- especialidad"],
        ["+ guardar()", "+ obtenerIdPorUsuarioId()"],
        header_color=(50, 120, 80),
        w=250,
    )
    class_box(
        "Admin",
        1120,
        720,
        [],
        ["+ crearMonitor()"],
        header_color=(50, 120, 80),
        w=200,
    )

    inherit("Cliente", "Usuario")
    inherit("Monitor", "Usuario")
    inherit("Admin", "Usuario")

    # modelos satélite
    class_box(
        "Actividad",
        40,
        500,
        [],
        ["+ fechaEsSesionValida()", "+ sesionPermiteInscripcion()", "+ sesionCanceladaPorMinimo()"],
        header_color=(40, 100, 70),
        w=260,
    )
    class_box(
        "Inscripcion",
        320,
        500,
        [],
        ["+ inscribir()", "+ cancelarParaUsuario()", "+ contarInscritosSesion()"],
        header_color=(40, 100, 70),
        w=260,
    )
    class_box(
        "Subscripcion",
        1480,
        500,
        [],
        ["+ obtenerActivasCatalogo()", "+ sincronizarCatalogo()"],
        header_color=(40, 100, 70),
        w=250,
    )
    class_box(
        "ClienteSubscripcion",
        1760,
        500,
        [],
        ["+ tieneSuscripcionActiva…()", "+ puedeNuevaReservaEsaSemana()"],
        header_color=(40, 100, 70),
        w=280,
    )
    class_box(
        "AccesoCentro",
        2080,
        500,
        [],
        ["+ generar()", "+ porToken()", "+ siguienteTipo()"],
        header_color=(160, 80, 40),
        w=230,
    )
    class_box(
        "FaltaAsistencia",
        2340,
        500,
        [],
        ["+ poner()", "+ quitar()", "+ deUsuario()"],
        header_color=(160, 80, 40),
        w=220,
    )
    class_box(
        "Sala",
        40,
        720,
        [],
        ["+ crear()", "+ actualizar()", "+ eliminar()"],
        header_color=(40, 100, 70),
        w=200,
    )
    class_box(
        "Cita",
        1480,
        720,
        [],
        ["+ crear()", "+ horasDisponiblesFisioDia()", "+ cancelarSiSolicitada()"],
        header_color=(40, 100, 70),
        w=280,
    )
    class_box(
        "Fisioterapeuta",
        1800,
        720,
        [],
        ["+ crear()", "+ obtenerPorUsuarioId()"],
        header_color=(40, 100, 70),
        w=240,
    )
    class_box(
        "Comentario",
        280,
        720,
        [],
        ["+ crear()", "+ listarPorSesionPaginado()"],
        header_color=(40, 100, 70),
        w=220,
    )

    # ---- Infraestructura ----
    draw.text((24, 960), "Infraestructura", fill=(120, 120, 120), font=f_s)
    class_box(
        "BasedeDatos",
        820,
        980,
        [],
        ["+ Conectar(): PDO"],
        stereotype="«singleton/factory»",
        header_color=(80, 80, 80),
        w=260,
    )

    # Dependencias clave (líneas discontinuas)
    assoc("InscripcionControlador", "ReservaActividadServicio", "usa", dashed=True, color=(120, 80, 40))
    assoc("ReservaActividadServicio", "Inscripcion", "usa", dashed=True, color=(120, 80, 40))
    assoc("ReservaActividadServicio", "ClienteSubscripcion", "usa", dashed=True, color=(120, 80, 40))
    assoc("ReservaActividadServicio", "Actividad", "usa", dashed=True, color=(120, 80, 40))
    assoc("PagoControlador", "ClienteSubscripcion", "activa", dashed=True)
    assoc("PagoControlador", "Subscripcion", "lee", dashed=True)
    assoc("UsuarioControlador", "Cliente", "crea", dashed=True)
    assoc("LoginControlador", "Usuario", "autentica", dashed=True)
    assoc("AccesoCentroControlador", "AccesoCentro", "usa", dashed=True)
    assoc("MonitorControlador", "FaltaAsistencia", "usa", dashed=True)
    assoc("FisioControlador", "Cita", "usa", dashed=True)
    assoc("ActividadControlador", "Actividad", "CRUD", dashed=True)

    # Modelos → BD (pocas para no saturar)
    for m in ["Usuario", "Actividad", "Inscripcion", "ClienteSubscripcion", "AccesoCentro", "BasedeDatos"]:
        if m != "BasedeDatos":
            pass
    assoc("Usuario", "BasedeDatos", "PDO", dashed=True, color=(100, 100, 100))
    assoc("Inscripcion", "BasedeDatos", "", dashed=True, color=(100, 100, 100))
    assoc("Actividad", "BasedeDatos", "", dashed=True, color=(100, 100, 100))

    # Asociaciones de dominio (cardinalidad ligera)
    assoc("Cliente", "ClienteSubscripcion", "1..*")
    assoc("Subscripcion", "ClienteSubscripcion", "1")
    assoc("Cliente", "Inscripcion", "1..*")
    assoc("Actividad", "Inscripcion", "1..*")
    assoc("Actividad", "Comentario", "")
    assoc("Sala", "Actividad", "1..*")
    assoc("Monitor", "Actividad", "1..*")
    assoc("Cliente", "Cita", "")
    assoc("Fisioterapeuta", "Cita", "")
    assoc("Usuario", "AccesoCentro", "1..*")

    # Leyenda
    draw.rounded_rectangle([40, 1280, 900, 1380], radius=6, outline=(100, 100, 100), width=1, fill=(248, 248, 248))
    draw.text((55, 1292), "Leyenda", fill=(40, 40, 40), font=f_t)
    draw.text((55, 1318), "▲  Generalización (extends)   ····  Dependencia / uso", fill=(50, 50, 50), font=f_s)
    draw.text((55, 1342), "Naranja: AccesoCentro (QR) y FaltaAsistencia. Azul: controladores. Verde: dominio.", fill=(50, 50, 50), font=f_s)
    draw.text(
        (55, 1400),
        "Extracto (≥6 clases). Resto de controladores/modelos (Feedback, Solicitud, Material, RecuperacionCuentaTicket…)",
        fill=(90, 90, 90),
        font=f_s,
    )
    draw.text(
        (55, 1424),
        "siguen el mismo patrón: Controller → Modelo → BasedeDatos::Conectar().",
        fill=(90, 90, 90),
        font=f_s,
    )

    img = crop_whitespace(img, pad=20)
    img.save(CLASS_PNG)
    print("CLASS ->", CLASS_PNG, img.size)


def fill_word():
    doc = Document(str(DOC))
    heading = "6.3. Diagrama de clases (≥6)"
    idx = find_heading(doc, heading)
    if idx is None:
        raise SystemExit("MISSING 6.3")
    clear_until_next_heading(doc, idx, next_level_max=2)
    cursor = doc.paragraphs[idx]

    intros = [
        "El diagrama de clases resume la arquitectura MVC real de Spartum a partir del código en core/, app/controladores/, app/modelos/ y app/servicios/. Se muestran más de seis clases con herencia, dependencias y asociaciones de negocio.",
        "Jerarquía de dominio: Usuario ← Cliente | Monitor | Admin. La capa de control hereda de Controller (requireRole, renderFrontend/renderAdmin). ReservaActividadServicio concentra la lógica de CU04. BasedeDatos encapsula la conexión PDO.",
        "La figura se presenta en página apaisada a ancho completo.",
    ]
    for t in intros:
        cursor = insert_after(cursor, t, size=12)

    cursor = add_section_break_after(cursor, landscape=False)
    cursor = insert_after(
        cursor,
        "Figura. Diagrama UML de clases de Spartum (orientación horizontal).",
        size=11,
        italic=True,
        color=GRAY,
    )
    cursor = insert_image_after(cursor, CLASS_PNG, LANDSCAPE_IMG_WIDTH_IN)
    cursor = add_section_break_after(cursor, landscape=True)

    outros = [
        "En el diagrama, las flechas con triángulo indican extends (Controller y Usuario). Las líneas discontinuas marcan dependencias de uso entre controladores, el servicio de reserva y los modelos. AccesoCentro y FaltaAsistencia se destacan por su papel en QR y control de faltas.",
        "El resto de clases del proyecto (Feedback, Solicitud, Material, RecuperacionCuentaTicket, AdminConfig, Comentario, etc.) siguen el mismo patrón y se omiten aquí por legibilidad; sus responsabilidades aparecen en §6.1 / Anexo A y en el diccionario de datos (§6.6).",
    ]
    for t in outros:
        cursor = insert_after(cursor, t, size=12)

    try:
        doc.save(str(DOC))
        print("Saved", DOC)
        shutil.copy2(DOC, DOC_CU)
        print("Synced", DOC_CU)
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED ->", DOC_CU)


def main():
    # fix accidental fancy quotes if any in source - the draw.text used « » which is fine in Python strings
    make_class_diagram()
    fill_word()


if __name__ == "__main__":
    main()

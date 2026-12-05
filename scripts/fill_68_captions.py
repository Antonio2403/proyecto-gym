# -*- coding: utf-8 -*-
"""Añade pies descriptivos bajo cada captura del §6.8."""
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"

FONT = "Times New Roman"
GRAY = RGBColor(0x55, 0x55, 0x55)

# Orden = orden actual de imágenes en §6.8 (misma secuencia que fill_interfaces_68)
CAPTIONS = [
    (
        "Figura 6.8-1. Inicio público (/inicio): marca Spartum, mensaje principal y CTAs "
        "de horario / hazte socio. Captura del despliegue en HelioHost."
    ),
    (
        "Figura 6.8-2. Acceso unificado (/login): login y registro en la misma vista; "
        "identificador por email o DNI/NIE. Captura HelioHost (cuenta de demo)."
    ),
    (
        "Figura 6.8-3. Panel del socio (/inicioUsuario y /usuario/acceso): QR de entrada/salida "
        "al centro y accesos a horario, fisioterapia y actividades. Captura HelioHost, rol cliente."
    ),
    (
        "Figura 6.8-4. Horario de actividades (/usuario/actividades): filtros por clase, plazas, "
        "límite del plan y estados (completa, cancelada, etc.). Captura HelioHost, rol socio."
    ),
    (
        "Figura 6.8-5. Mis inscripciones (/usuario/inscripciones/mis-inscripciones): reservas "
        "del socio con opción de cancelar plaza. Captura HelioHost."
    ),
    (
        "Figura 6.8-6. Planes / pago (/pago): plan activo, comparativa Casual–Premium–VIP y "
        "contratación con Stripe. Captura HelioHost."
    ),
    (
        "Figura 6.8-7. Historial «Mi actividad» (/usuario/actividad): cronología de reservas, "
        "opiniones, plan y faltas. Captura HelioHost."
    ),
    (
        "Figura 6.8-8. Panel de administración (/admin): módulos CRUD, KPIs del centro y "
        "ocupantes con QR activo. Captura HelioHost, rol administrador."
    ),
    (
        "Figura 6.8-9. Gestión de actividades (/admin/gestionarActividades): alta/edición/borrado "
        "con filtros por sala, monitor y día. Captura HelioHost."
    ),
    (
        "Figura 6.8-10. Panel de monitor (/inicioMonitor): accesos a mis clases, salas y reportes. "
        "Captura HelioHost, rol monitor."
    ),
    (
        "Figura 6.8-11. Mis clases (/monitor/mis-clases): control de asistencia; marcar o quitar "
        "faltas por inscrito al cerrar la sesión. Captura HelioHost."
    ),
    (
        "Figura 6.8-12. Área del fisioterapeuta (/fisio): acceso a citas pendientes y confirmadas. "
        "Captura HelioHost, rol fisioterapeuta."
    ),
    (
        "Figura 6.8-13. Citas asignadas (/fisio/citas): búsqueda y confirmación de solicitudes "
        "de socios con plan que incluye fisioterapia. Captura HelioHost."
    ),
]


def set_run_font(run, size=10, italic=True, color=GRAY):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.italic = italic
    run.font.color.rgb = color


def insert_after(paragraph, text: str) -> Paragraph:
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    run = np.add_run(text)
    set_run_font(run)
    np.paragraph_format.space_before = Pt(2)
    np.paragraph_format.space_after = Pt(10)
    np.paragraph_format.line_spacing = 1.15
    return np


def delete_paragraph(p):
    el = p._element
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def main():
    doc = Document(str(DOC))
    start = None
    end = None
    for i, p in enumerate(doc.paragraphs):
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st.startswith("Heading") and t.startswith("6.8"):
            start = i
            continue
        if start is not None and st.startswith("Heading") and (
            t.startswith("7.") or (t.startswith("6.") and not t.startswith("6.8"))
        ):
            end = i
            break
    if start is None:
        raise SystemExit("No 6.8")
    if end is None:
        end = len(doc.paragraphs)

    # Actualizar intro breve con origen de las capturas
    intro = None
    for i in range(start + 1, end):
        p = doc.paragraphs[i]
        if p._element.xpath(".//a:blip"):
            break
        if p.text.strip():
            intro = p
            break
    intro_text = (
        "Las interfaces son responsive y se organizan por perfil (cliente/socio, administrador, "
        "monitor y fisioterapeuta), con Tailwind CSS y la paleta de marca (azul marino + acento naranja). "
        "Las capturas siguientes son pantallas reales del despliegue en HelioHost "
        "(https://antoniojesusmora.helioho.st), tomadas con cuentas de demo durante la redacción "
        "de esta memoria; bajo cada una indico la ruta/pantalla y el rol al que corresponde."
    )
    if intro is not None:
        if intro.runs:
            intro.runs[0].text = intro_text
            for r in intro.runs[1:]:
                r.text = ""
        else:
            intro.add_run(intro_text)

    # Recoger párrafos con imagen en §6.8 (re-index tras posible cambio de texto)
    img_paras = []
    in_sec = False
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st.startswith("Heading") and t.startswith("6.8"):
            in_sec = True
            continue
        if in_sec and st.startswith("Heading") and (
            t.startswith("7.") or (t.startswith("6.") and not t.startswith("6.8"))
        ):
            break
        if in_sec and p._element.xpath(".//a:blip"):
            img_paras.append(p)

    if len(img_paras) != len(CAPTIONS):
        raise SystemExit(f"Esperaba {len(CAPTIONS)} imágenes, hay {len(img_paras)}")

    # Borrar pies «Figura 6.8» ya existentes justo debajo de cada imagen
    to_del = []
    for p in doc.paragraphs:
        pass
    # Tras cada imagen, si el siguiente párrafo es un pie 6.8, eliminarlo para reinsertar limpio
    for img in img_paras:
        nxt = img._element.getnext()
        while nxt is not None and nxt.tag == qn("w:p"):
            texts = [n.text or "" for n in nxt.iter(qn("w:t"))]
            tt = "".join(texts).strip()
            if tt.startswith("Figura 6.8"):
                to_del.append(nxt)
                nxt = nxt.getnext()
                continue
            break
    for el in to_del:
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)

    # Re-obtener imágenes (elementos estables) e insertar pies
    img_paras = []
    in_sec = False
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st.startswith("Heading") and t.startswith("6.8"):
            in_sec = True
            continue
        if in_sec and st.startswith("Heading") and (
            t.startswith("7.") or (t.startswith("6.") and not t.startswith("6.8"))
        ):
            break
        if in_sec and p._element.xpath(".//a:blip"):
            img_paras.append(p)

    # Insertar de atrás hacia delante para no desalinear referencias
    for img, caption in zip(reversed(img_paras), reversed(CAPTIONS)):
        insert_after(img, caption)

    try:
        doc.save(str(DOC))
        print("Saved", DOC)
        if DOC_CU.exists():
            shutil.copy2(DOC, DOC_CU)
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED ->", DOC_CU)

    print(f"OK §6.8: {len(CAPTIONS)} pies descriptivos")


if __name__ == "__main__":
    main()

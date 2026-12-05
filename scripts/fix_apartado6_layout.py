# -*- coding: utf-8 -*-
"""
Apartado 6: menos texto redundante, pies solo bajo la imagen,
sin «según el código» / rutas en figuras, mejor espacio.
No elimina párrafos con sectPr (saltos apaisado/retrato).
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

DOC = Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_relleno.docx")
FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)


def set_text(paragraph, text: str) -> None:
    if paragraph.runs:
        paragraph.runs[0].text = text
        for r in paragraph.runs[1:]:
            r.text = ""
    else:
        paragraph.add_run(text)


def has_sectPr(paragraph) -> bool:
    pPr = paragraph._element.find(qn("w:pPr"))
    return pPr is not None and pPr.find(qn("w:sectPr")) is not None


def has_drawing(paragraph) -> bool:
    return bool(paragraph._element.findall(".//" + qn("w:drawing")))


def delete_paragraph(paragraph) -> bool:
    if has_sectPr(paragraph):
        return False
    el = paragraph._element
    parent = el.getparent()
    if parent is None:
        return False
    parent.remove(el)
    return True


def clear_text_keep_drawing(paragraph) -> None:
    """Quita texto del párrafo de imagen; deja w:drawing."""
    for child in list(paragraph._element):
        if child.tag != qn("w:r"):
            continue
        if child.findall(".//" + qn("w:drawing")):
            # Vaciar textos del run, conservar drawing
            for t in child.findall(qn("w:t")):
                t.text = ""
            continue
        paragraph._element.remove(child)


def set_bool_prop(paragraph, tag: str, on: bool = True) -> None:
    pPr = paragraph._element.get_or_add_pPr()
    el = pPr.find(qn(tag))
    if on:
        if el is None:
            pPr.append(OxmlElement(tag))
    elif el is not None:
        pPr.remove(el)


def style_caption_run(run) -> None:
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(11)
    run.italic = True
    run.font.color.rgb = GRAY


def insert_caption_after(paragraph, text: str):
    """Inserta párrafo de pie justo después (antes del siguiente hermano)."""
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    # Construir via Document context
    from docx.text.paragraph import Paragraph

    np = Paragraph(new_el, paragraph._parent)
    run = np.add_run(text)
    style_caption_run(run)
    np.paragraph_format.space_before = Pt(6)
    np.paragraph_format.space_after = Pt(6)
    set_bool_prop(paragraph, "w:keepNext", True)  # imagen con pie
    return np


def main() -> None:
    doc = Document(str(DOC))
    # Índices en el momento de carga; tras deletes hay que re-buscar por contenido.
    # Trabajamos por contenido estable + borrados al final en orden inverso.

    # --- Textos a reescribir (por coincidencia de inicio) ---
    rewrites = [
        (
            "El diagrama de casos de uso refleja los actores",
            "El diagrama de casos de uso agrupa los actores (Invitado, Cliente, Monitor, "
            "Administrador, Fisioterapeuta y Stripe) y los CU01–CU14. Incluye «include» "
            "(verificar suscripción / plan con fisio) y «extend» (comentar sesión), además "
            "de generar QR de entrada/salida y marcar falta de asistencia.",
        ),
        (
            "El diagrama de clases resume la arquitectura MVC real de Spartum a partir del código",
            "El diagrama de clases resume la arquitectura MVC de Spartum: controladores, modelos, "
            "servicio de reserva y conexión a base de datos. Se muestran más de seis clases con "
            "herencia, dependencias y asociaciones de negocio.",
        ),
        (
            "Documento únicamente las dos funcionalidades de mayor peso",
            "Documento únicamente las dos funcionalidades de mayor peso: reserva de plaza (CU04) "
            "y contratación/pago con Stripe (CU03).",
        ),
        (
            "El modelo E/R refleja el esquema MySQL real de Spartum",
            "El modelo E/R refleja el esquema MySQL de Spartum (≥8 entidades, relaciones 1:1 entre "
            "usuario y roles, 1:N predominantes, N:M vía actividad_dias/inscripciones, entidad débil "
            "materiales→salas).",
        ),
        (
            "Las interfaces de Spartum se han diseñado como una aplicación web responsive",
            "Las interfaces son responsive y se organizan por perfil (cliente/socio, administrador, "
            "monitor y fisioterapeuta), con Tailwind CSS y la paleta de marca (azul marino + acento naranja). "
            "Las capturas siguientes son del despliegue en HelioHost "
            "(https://antoniojesusmora.helioho.st) con cuentas demo.",
        ),
        (
            "Fuente: catálogo de apartado 6.1.1 y rutas de routers/web.php",
            "Copia del diagrama también en el Anexo B.",
        ),
        (
            "Figura. Diagrama UML de casos de uso de Spartum (orientación horizontal).",
            "Figura 6.2. Diagrama UML de casos de uso de Spartum.",
        ),
        (
            "Figura. Diagrama UML de clases de Spartum (orientación horizontal).",
            "Figura 6.3. Diagrama UML de clases de Spartum.",
        ),
        (
            "Figura. Modelo entidad-relación de Spartum (orientación horizontal).",
            "Figura 6.5. Modelo entidad-relación de Spartum.",
        ),
    ]

    for p in doc.paragraphs:
        t = p.text.strip()
        for start, new in rewrites:
            if t.startswith(start) or t == start.rstrip("."):
                # match full or startswith
                if t.startswith(start) or t.startswith(start[:40]):
                    set_text(p, new)
                    break
        # Exact caption matches after rewrite list
        if t == "Figura. Diagrama UML de casos de uso de Spartum (orientación horizontal).":
            set_text(p, "Figura 6.2. Diagrama UML de casos de uso de Spartum.")
        if t == "Figura. Diagrama UML de clases de Spartum (orientación horizontal).":
            set_text(p, "Figura 6.3. Diagrama UML de clases de Spartum.")
        if t == "Figura. Modelo entidad-relación de Spartum (orientación horizontal).":
            set_text(p, "Figura 6.5. Modelo entidad-relación de Spartum.")

    # Re-aplicar rewrites más seguros por igualdad parcial
    for p in doc.paragraphs:
        t = p.text.strip()
        if "a partir del código en core/" in t:
            set_text(
                p,
                "El diagrama de clases resume la arquitectura MVC de Spartum: controladores, modelos, "
                "servicio de reserva y conexión a base de datos. Se muestran más de seis clases con "
                "herencia, dependencias y asociaciones de negocio.",
            )
        if "flujos implementados en el código" in t:
            set_text(
                p,
                "El diagrama de casos de uso agrupa los actores (Invitado, Cliente, Monitor, "
                "Administrador, Fisioterapeuta y Stripe) y los CU01–CU14. Incluye «include» "
                "(verificar suscripción / plan con fisio) y «extend» (comentar sesión), además "
                "de generar QR de entrada/salida y marcar falta de asistencia.",
            )
        if t.startswith("Fuente: catálogo") and "web.php" in t:
            set_text(p, "Copia del diagrama también en el Anexo B.")
        if "página apaisada a ancho completo" in t and t.startswith("Documento únicamente"):
            set_text(
                p,
                "Documento únicamente las dos funcionalidades de mayor peso: reserva de plaza (CU04) "
                "y contratación/pago con Stripe (CU03).",
            )
        if t.startswith("El modelo E/R") and "página apaisada" in t:
            set_text(
                p,
                "El modelo E/R refleja el esquema MySQL de Spartum (≥8 entidades, relaciones 1:1 entre "
                "usuario y roles, 1:N predominantes, N:M vía actividad_dias/inscripciones, entidad débil "
                "materiales→salas).",
            )

    # --- Borrar párrafos redundantes (sin sectPr) ---
    to_delete = []
    for p in doc.paragraphs:
        t = p.text.strip()
        if has_sectPr(p):
            continue
        # Notas de apaisado (redundantes: la sección ya es landscape)
        if t in (
            "La figura se muestra en página apaisada a ancho completo para facilitar la lectura de asociaciones.",
            "La figura se presenta en página apaisada a ancho completo.",
        ):
            to_delete.append(p)
            continue
        # Pies DUPLICADOS encima de la imagen (se recolocan debajo)
        if t in (
            "Figura 6.2. Diagrama UML de casos de uso de Spartum.",
            "Figura. Diagrama UML de casos de uso de Spartum (orientación horizontal).",
            "Figura 6.5. Modelo entidad-relación de Spartum.",
            "Figura. Modelo entidad-relación de Spartum (orientación horizontal).",
            "Figura 6.4.1 — Secuencia CU04 Reservar plaza en una clase.",
            "Figura 6.4.2 — Secuencia CU03 Contratar plan y pagar con Stripe.",
        ):
            # Solo borrar si el siguiente bloque útil es una imagen
            to_delete.append(p)
            continue
        # 6.8: párrafos que repiten lo de las figuras
        if t.startswith("El acceso público muestra la propuesta"):
            to_delete.append(p)
            continue
        if t.startswith("En el área de socio destacan:"):
            to_delete.append(p)
            continue
        if t.startswith("El administrador dispone de un panel con KPIs"):
            to_delete.append(p)
            continue
        if t.startswith("Las capturas siguientes corresponden al despliegue"):
            to_delete.append(p)
            continue

    # Captions a reinsertar bajo imagen (en orden de aparición)
    captions_pending = [
        "Figura 6.2. Diagrama UML de casos de uso de Spartum.",
        "Figura 6.3. Diagrama UML de clases de Spartum.",
        "Figura 6.4.1 — Secuencia CU04 Reservar plaza en una clase.",
        "Figura 6.4.2 — Secuencia CU03 Contratar plan y pagar con Stripe.",
        "Figura 6.5. Modelo entidad-relación de Spartum.",
    ]

    # Limpiar texto en párrafos que mezclan Figura + imagen
    for p in doc.paragraphs:
        if has_drawing(p) and p.text.strip().startswith("Figura"):
            # Guardar caption si es clases
            cap = p.text.strip()
            clear_text_keep_drawing(p)
            if "clases" in cap.lower():
                # insertar después
                insert_caption_after(p, "Figura 6.3. Diagrama UML de clases de Spartum.")
                if "Figura 6.3." in captions_pending:
                    captions_pending.remove("Figura 6.3. Diagrama UML de clases de Spartum.")

    # Borrar redundantes
    deleted = 0
    for p in to_delete:
        # No borrar si es el único sitio del caption y aún no se recolocó —
        # los de 6.2/6.4/6.5 se reinsertan abajo
        if delete_paragraph(p):
            deleted += 1

    # Tras deletes, reinsertar pies bajo imágenes de diagramas 6.2–6.5
    # Buscar imágenes en el tramo 6.2–6.6 (antes de diccionario / 6.6 heading)
    in_diagrams = False
    diagram_imgs = []
    for p in doc.paragraphs:
        t = p.text.strip()
        st = p.style.name if p.style else ""
        if st == "Heading 2" and t.startswith("6.2"):
            in_diagrams = True
        if st == "Heading 2" and t.startswith("6.6"):
            in_diagrams = False
        if in_diagrams and has_drawing(p):
            diagram_imgs.append(p)

    # Para cada imagen, si el siguiente párrafo no es ya un pie Figura, insertar
    # Mapear por orden esperado
    expected = [
        "Figura 6.2. Diagrama UML de casos de uso de Spartum.",
        "Figura 6.3. Diagrama UML de clases de Spartum.",
        "Figura 6.4.1 — Secuencia CU04 Reservar plaza en una clase.",
        "Figura 6.4.2 — Secuencia CU03 Contratar plan y pagar con Stripe.",
        "Figura 6.5. Modelo entidad-relación de Spartum.",
    ]

    # Re-scan images in order
    diagram_imgs = []
    in_diagrams = False
    for p in doc.paragraphs:
        t = p.text.strip()
        st = p.style.name if p.style else ""
        if st == "Heading 2" and t.startswith("6.2"):
            in_diagrams = True
        if st == "Heading 2" and (t.startswith("6.6") or t.startswith("6.7") or t.startswith("6.8")):
            if t.startswith("6.6"):
                in_diagrams = False
        if in_diagrams and has_drawing(p):
            diagram_imgs.append(p)

    for img, cap in zip(diagram_imgs, expected):
        nxt = img._element.getnext()
        already = False
        if nxt is not None and nxt.tag == qn("w:p"):
            from docx.text.paragraph import Paragraph

            np = Paragraph(nxt, img._parent)
            if np.text.strip().startswith("Figura"):
                already = True
                # Normalizar texto del pie
                set_text(np, cap)
                for r in np.runs:
                    style_caption_run(r)
        if not already:
            insert_caption_after(img, cap)
        set_bool_prop(img, "w:keepNext", True)

    # 6.8: imagen + pie keep together; pie italic
    in_68 = False
    for p in doc.paragraphs:
        t = p.text.strip()
        st = p.style.name if p.style else ""
        if st == "Heading 2" and t.startswith("6.8"):
            in_68 = True
        if st == "Heading 1" and t.startswith("7."):
            in_68 = False
        if not in_68:
            continue
        if has_drawing(p):
            set_bool_prop(p, "w:keepNext", True)
        if t.startswith("Figura 6.8"):
            for r in p.runs:
                style_caption_run(r)
            p.paragraph_format.space_after = Pt(10)

    # Saltos de página ante 6.2, 6.3, 6.4, 6.5, 6.8 (mejor distribución)
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st == "Heading 2" and any(
            t.startswith(x) for x in ("6.2", "6.3", "6.4", "6.5", "6.8")
        ):
            set_bool_prop(p, "w:pageBreakBefore", True)
            set_bool_prop(p, "w:keepNext", True)

    # Comprimir vacíos dobles en apartado 6 (sin tocar sectPr)
    in6 = False
    streak = 0
    empty_kill = []
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st == "Heading 1" and t.startswith("6."):
            in6 = True
            streak = 0
            continue
        if st == "Heading 1" and t.startswith("7."):
            in6 = False
        if not in6:
            continue
        if has_sectPr(p) or has_drawing(p):
            streak = 0
            continue
        if t:
            streak = 0
            continue
        streak += 1
        if streak > 1:
            empty_kill.append(p)
    for p in empty_kill:
        delete_paragraph(p)

    doc.save(str(DOC))
    print("deleted_redundant", deleted, "empty_extra", len(empty_kill))

    # Verify sample
    d = Document(str(DOC))
    print("--- §6.2–6.5 / 6.8 sample ---")
    show = False
    for i, p in enumerate(d.paragraphs):
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st == "Heading 2" and t.startswith("6.2"):
            show = True
        if st == "Heading 2" and t.startswith("6.6"):
            show = False
        if st == "Heading 2" and t.startswith("6.8"):
            show = True
        if st == "Heading 1" and t.startswith("7."):
            break
        if not show:
            continue
        img = has_drawing(p)
        if t or img or st.startswith("Heading"):
            print(i, "[IMG]" if img else "", t[:110])


if __name__ == "__main__":
    main()

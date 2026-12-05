# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
FONT = "Times New Roman"


def set_run_font(run, size=12, bold=False, italic=False):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


def find_heading(doc, text):
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == text:
            return i
    return None


def clear_until_next_heading(doc, start_idx, next_level_max=3):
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


def insert_after(paragraph, text="", size=12, bold=False, bullet=False):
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
        set_run_font(run, size=size, bold=bold)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def fill(doc_path: Path):
    doc = Document(str(doc_path))
    idx = find_heading(doc, "8.1. Estrategia de pruebas")
    if idx is None:
        raise SystemExit("No se encuentra 8.1")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    paragraphs = [
        "La estrategia de pruebas de Spartum se ha planteado de forma práctica y continua durante el desarrollo. Más que un plan rígido ejecutado solo al final, el proyecto se ha ido validando por prueba y error: cada vez que una funcionalidad no respondía como se esperaba (login, reservas, correos, pagos, permisos por rol, responsive, etc.), se reproducía el fallo, se localizaba la causa y se corregía hasta obtener el comportamiento deseado.",
        "Este enfoque encaja con un desarrollo iterativo propio del ciclo: se implementa una parte, se prueba en local, se detectan errores, se ajusta el código y se vuelve a comprobar. Cuando el módulo ya funciona de forma estable, se valida también en el entorno desplegado (HelioHost), para confirmar que la configuración real de base de datos, SMTP, rutas o Stripe no introduce diferencias respecto a XAMPP.",
        "Aunque el método principal haya sido la comprobación manual y la corrección inmediata de incidencias, las pruebas se pueden agrupar en varios niveles habituales:",
    ]
    for text in paragraphs:
        cursor = insert_after(cursor, text)

    bullets = [
        "Pruebas de validación y reglas concretas: formularios, CSRF, contraseñas, formatos de email/DNI y mensajes de error en pantalla.",
        "Pruebas de integración: interacción entre controladores, modelos, base de datos y servicios (por ejemplo, reserva o activación de plan tras el pago).",
        "Pruebas de sistema / funcionales: recorridos completos por rol (cliente, admin, monitor y fisioterapeuta) sobre la interfaz web.",
        "Pruebas de aceptación: comprobación de que los casos de uso críticos del gimnasio (alta, login, reserva, pago, faltas, citas) cubren la necesidad real.",
        "Pruebas de regresión informal: al corregir un fallo, se repiten flujos ya estables para evitar que un cambio rompa otra parte.",
        "Pruebas no funcionales ligeras: responsive, mensajes claros, control de acceso y comportamiento ante errores (p. ej. rechazo de tarjeta en Stripe modo prueba).",
    ]
    for b in bullets:
        cursor = insert_after(cursor, b, bullet=True)

    cierre = [
        "Los entornos empleados han sido el local (XAMPP) para desarrollo rápido y el despliegue público en HelioHost para validación final, usando cuentas demo y Stripe en modo prueba. Se considera prueba superada cuando el flujo termina en el estado esperado (dato guardado, redirección correcta, mensaje claro o correo enviado) y fallida cuando aparece un error no controlado, un permiso incorrecto o un resultado distinto al previsto.",
        "El detalle de casos concretos, con resultado y capturas, se recoge en el apartado 8.2. Las incidencias más relevantes surgidas durante este proceso de prueba y error se documentan también en el apartado de incidentes del proyecto.",
    ]
    for text in cierre:
        cursor = insert_after(cursor, text)

    doc.save(str(doc_path))
    print(f"OK 8.1 -> {doc_path.name}")


if __name__ == "__main__":
    try:
        fill(DOC)
        try:
            shutil.copy2(DOC, DOC_CU)
            print(f"Sync -> {DOC_CU.name}")
        except PermissionError:
            print(f"AVISO: no se pudo copiar a {DOC_CU.name}")
    except PermissionError:
        print(f"AVISO: {DOC.name} bloqueado; escribiendo en {DOC_CU.name}")
        fill(DOC_CU)

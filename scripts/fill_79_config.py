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
    idx = find_heading(doc, "7.9. Configuración SMTP, base de datos y hosting (sin secretos)")
    if idx is None:
        raise SystemExit("No se encuentra 7.9")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    paragraphs = [
        "La puesta en marcha de Spartum distingue claramente entre el entorno de desarrollo local (XAMPP) y el despliegue público. En ambos casos, la configuración sensible se centraliza en un fichero de variables de entorno (.env o env), cargado al arrancar la aplicación mediante Dotenv. Ese fichero está excluido del repositorio con .gitignore, de modo que en esta memoria no se incluyen contraseñas, claves SMTP ni secretos de Stripe.",
        "El hosting de producción se ha realizado en HelioHost, con la aplicación accesible en https://antoniojesusmora.helioho.st. El coste del plan utilizado es reducido (pago único aproximado de unos 5 €, incluyendo servicio de correo asociado al proveedor). En el servidor se despliegan el código PHP, las dependencias de Composer, los assets públicos y la base de datos MySQL del centro. Las rutas amigables se resuelven con .htaccess hacia index.php.",
        "La conexión a base de datos se gestiona con PDO a través de BasedeDatos, leyendo variables del tipo DB_HOST, DB_PORT, DB_DATABASE, DB_USERNAME y DB_PASSWORD. En local suele apuntar a MySQL de XAMPP; en producción, al MySQL del propio hosting. Opcionalmente, fuera de producción puede activarse un autoajuste de esquema (DB_AUTO_SETUP) para facilitar pruebas, mientras que en producción se trabaja con un esquema ya estabilizado.",
        "El correo saliente se configura con variables MAIL_*: MAIL_HOST, MAIL_PORT, MAIL_USERNAME, MAIL_PASSWORD, MAIL_ENCRYPTION, MAIL_FROM_ADDRESS y MAIL_FROM_NAME, entre otras. PHPMailer usa esas credenciales para enviar los mensajes descritos en el apartado 7.6 (confirmación de cuenta, reservas, recuperación, feedback, cancelaciones de clase, etc.). En HelioHost el SMTP del propio proveedor ha sido el canal habitual de envío; los detalles de puertos, autenticación o incidencias de entrega se documentan con más profundidad en el apartado de incidentes cuando corresponda.",
        "Además de BD y correo, el .env concentra otros parámetros de despliegue sin filtrarlos al código: APP_URL (URL pública de la aplicación), APP_ENV (local/production), claves de Stripe y opciones de sesión o cookies. Así se puede cambiar de entorno sin modificar controladores ni vistas, solo ajustando la configuración del servidor.",
        "En resumen, la configuración de Spartum separa código y secretos, permite replicar el entorno entre local y hosting, y deja la aplicación operativa en HelioHost con MySQL, SMTP y pagos configurables de forma segura.",
    ]
    for text in paragraphs:
        cursor = insert_after(cursor, text)

    cursor = insert_after(cursor, "Elementos de configuración (sin valores secretos)", bold=True)
    bullets = [
        "Hosting: HelioHost — URL pública https://antoniojesusmora.helioho.st",
        "Base de datos: MySQL + PDO (variables DB_HOST, DB_PORT, DB_DATABASE, DB_USERNAME, DB_PASSWORD).",
        "Correo: PHPMailer SMTP (variables MAIL_HOST, MAIL_PORT, MAIL_USERNAME, MAIL_PASSWORD, MAIL_ENCRYPTION, MAIL_FROM_*).",
        "Aplicación: APP_URL, APP_ENV y demás parámetros de entorno en .env (excluido de Git).",
        "Pagos: STRIPE_PUBLISHABLE_KEY / STRIPE_SECRET_KEY solo en entorno, nunca en el repositorio.",
        "Despliegue: código + Composer + .htaccess; secretos solo en el servidor.",
    ]
    for b in bullets:
        cursor = insert_after(cursor, b, bullet=True)

    doc.save(str(doc_path))
    print(f"OK 7.9 -> {doc_path.name}")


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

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
    idx = find_heading(doc, "7.4. Seguridad (CSRF, sesiones, hashes, validaciones FE/BE)")
    if idx is None:
        raise SystemExit("No se encuentra 7.4")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    paragraphs = [
        "La seguridad de Spartum se ha planteado como una combinación de medidas en servidor, cliente y configuración de despliegue. Al tratarse de una aplicación pública con autenticación, reservas, pagos y gestión por roles, se han incorporado mecanismos para reducir riesgos habituales como envío de formularios no autorizados, accesos indebidos, exposición de archivos sensibles o manipulación de sesión.",
        "En primer lugar, la aplicación protege las operaciones mutadoras mediante tokens CSRF. Cada formulario o petición POST incorpora un token de sesión generado de forma aleatoria y validado en servidor antes de ejecutar la acción. Si la comprobación falla, el sistema responde con error o redirección controlada, evitando que una petición externa pueda ejecutar acciones sensibles en nombre del usuario autenticado.",
        "La gestión de sesiones también incorpora varias medidas de refuerzo. Antes de iniciar la sesión se configuran cookies con HttpOnly, SameSite=Lax y modo estricto, y se activa el uso exclusivo de cookies para evitar fijación o manipulación simple del identificador de sesión. Además, tras el login se regenera el identificador de sesión, se controla el tiempo máximo de inactividad y se fuerza el cierre automático si la cuenta está bloqueada o dada de baja.",
        "Las contraseñas no se comparan ni almacenan en texto plano. En el proceso de autenticación se verifica el hash con password_verify(), y además existe una política de contraseña fuerte (mínimo de longitud, mayúsculas, minúsculas, dígitos y símbolo). El sistema también contempla cambio obligatorio o rotación de contraseña en determinados casos, reforzando la seguridad de las cuentas.",
        "El control de acceso se apoya en roles diferenciados (admin, monitor, cliente y fisioterapeuta). La clase base Controller incorpora comprobaciones como requireRole() y redirecciones de seguridad para impedir que un usuario acceda a áreas que no le corresponden. De esta forma, cada perfil ve únicamente las rutas, operaciones y paneles que tiene autorizados.",
        "La validación de datos se realiza en dos capas. En frontend se usan validaciones para mejorar la experiencia de usuario, mostrando errores de forma inmediata. Sin embargo, la validación real y obligatoria se repite siempre en backend, donde se comprueban campos como email, DNI/NIE, contraseña, formatos y restricciones de negocio. Esto evita confiar únicamente en datos manipulables desde el navegador.",
        "A nivel de servidor, el proyecto añade protección adicional mediante .htaccess. Se bloquea el acceso directo a ficheros sensibles y carpetas internas como app, core, scripts, vendor, .git o .env, y se obliga a canalizar las peticiones a través de index.php mediante reescritura. Esto impide exponer directamente código interno o configuraciones privadas desde la web pública.",
        "También se ha separado la configuración sensible del código fuente. Las credenciales y parámetros privados se almacenan en un fichero .env, cargado mediante Dotenv, y este fichero está excluido del repositorio a través de .gitignore. Así se evita publicar claves de base de datos, SMTP, Stripe u otros secretos junto al código del proyecto, manteniendo separada la lógica de negocio de la configuración de despliegue.",
        "Por último, se envían cabeceras HTTP de refuerzo, como X-Content-Type-Options, Referrer-Policy, Permissions-Policy y, cuando procede, Strict-Transport-Security. Aunque no sustituyen a una auditoría profesional, estas medidas aportan una base razonable de seguridad para una aplicación web académica desplegada públicamente y con funcionalidades reales de autenticación, reserva y pago."
    ]
    for text in paragraphs:
        cursor = insert_after(cursor, text)

    cursor = insert_after(cursor, "Medidas de seguridad aplicadas", bold=True)
    bullets = [
        "Token CSRF en formularios y peticiones POST mutadoras.",
        "Sesiones con cookies seguras, timeout de inactividad y regeneración de identificador.",
        "Verificación de contraseñas con hash y política de clave fuerte.",
        "Autorización por roles y protección de rutas privadas.",
        "Validación en frontend y backend.",
        "Bloqueo de acceso directo a .env, app, core, scripts y vendor mediante .htaccess.",
        "Separación de secretos con .env excluido del repositorio por .gitignore.",
    ]
    for b in bullets:
        cursor = insert_after(cursor, b, bullet=True)

    doc.save(str(doc_path))
    print(f"OK 7.4 -> {doc_path.name}")


fill(DOC)
shutil.copy2(DOC, DOC_CU)
print(f"Sync -> {DOC_CU.name}")

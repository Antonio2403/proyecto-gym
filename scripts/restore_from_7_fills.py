# -*- coding: utf-8 -*-
"""Reejecuta los fill de §§7–15/anexos para deshacer el resumen."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
SCRIPTS = ROOT / "scripts"

ORDER = [
    # 7
    "fill_71_stack.py",
    "fill_72_estructura.py",
    "fill_73_capas.py",
    "fill_74_seguridad.py",
    "fill_75_ajax.py",
    "fill_76_emails.py",
    "fill_77_stripe.py",
    "fill_78_responsive.py",
    "fill_79_config.py",
    "fill_710_evidencias.py",
    # 8
    "fill_81_estrategia.py",
    "fill_82_informe.py",
    "fill_83_validaciones.py",
    "fill_84_responsive.py",
    "fill_85_accesibilidad.py",
    "fill_86_encuesta.py",
    "fill_87_indicadores.py",
    "fill_88_incidencias.py",
    # 9
    "fill_91_requisitos.py",
    "fill_92_despliegue.py",
    "fill_93_empaquetado.py",
    "fill_94_datos_demo.py",
    "fill_95_backups.py",
    "fill_96_pliego.py",
    # 10–11
    "fill_101_manual_usuario.py",
    "fill_102_errores.py",
    "fill_103_ayuda.py",
    "fill_104_na_y_11_riesgos.py",
    "fix_11_tabla_riesgos.py",
    # 12
    "fill_121_smtp.py",
    "fill_122_hosting.py",
    "fill_123_bd.py",
    "fill_124_csrf.py",
    "fill_125_stripe.py",
    "fill_126_tailwind.py",
    "fill_127_na.py",
    # 13
    "fill_13_conclusiones.py",
    "fill_134_valoracion.py",
    # anexos + bib
    "fill_anexos_b_c_d_f_g.py",
    "fill_5_bib_anexo_h.py",
]


def main():
    failed = []
    for name in ORDER:
        path = SCRIPTS / name
        if not path.is_file():
            print("MISSING", name)
            failed.append(name)
            continue
        print(">>>", name)
        r = subprocess.run([sys.executable, str(path)], cwd=str(ROOT))
        if r.returncode != 0:
            print("FAIL", name, "code", r.returncode)
            failed.append(name)
    print("---")
    if failed:
        print("Failed:", ", ".join(failed))
        sys.exit(1)
    print("All fill scripts OK")


if __name__ == "__main__":
    main()

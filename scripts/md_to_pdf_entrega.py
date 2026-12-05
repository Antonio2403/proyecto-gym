from pathlib import Path
import subprocess
import sys

import markdown

md_path = Path(r'c:\xampp\htdocs\proyecto-gym\docs\ProyectoDAW2627_Sanchez_Mora_AntonioJesus.md')
html_path = Path(r'c:\xampp\htdocs\proyecto-gym\docs\_entrega_tmp.html')
pdf_path = Path(r'c:\xampp\htdocs\proyecto-gym\docs\ProyectoDAW2627_Sanchez_Mora_AntonioJesus.PDF')
chrome = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')

text = md_path.read_text(encoding='utf-8')
body = markdown.markdown(text, extensions=['tables', 'fenced_code', 'nl2br'])
html = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>ProyectoDAW2627_Sanchez_Mora_AntonioJesus</title>
<style>
  @page {{ size: A4; margin: 18mm 16mm; }}
  body {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 11pt; line-height: 1.45; color: #1e293b; }}
  h1 {{ font-size: 1.55rem; margin: 0 0 0.8rem; color: #2c3544; }}
  h2 {{ font-size: 1.15rem; margin: 1.4rem 0 0.55rem; color: #2c3544; border-bottom: 1px solid #d5dde8; padding-bottom: 0.25rem; }}
  h3 {{ font-size: 1rem; margin: 1rem 0 0.4rem; color: #334155; }}
  p, li {{ margin: 0.35rem 0; }}
  table {{ width: 100%; border-collapse: collapse; margin: 0.7rem 0 1rem; font-size: 0.92rem; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 0.4rem 0.5rem; vertical-align: top; text-align: left; }}
  th {{ background: #f1f5f9; }}
  blockquote {{ margin: 0.7rem 0; padding: 0.55rem 0.8rem; background: #f8fafc; border-left: 4px solid #c45c28; }}
  code {{ font-family: Consolas, monospace; font-size: 0.88em; background: #f1f5f9; padding: 0.05rem 0.25rem; }}
  pre {{ background: #f1f5f9; padding: 0.7rem 0.85rem; overflow-x: auto; border-radius: 0.35rem; }}
  pre code {{ background: none; padding: 0; }}
  hr {{ border: 0; border-top: 1px solid #e2e8f0; margin: 1.2rem 0; }}
  strong {{ color: #0f172a; }}
</style>
</head>
<body>
{body}
</body>
</html>'''
html_path.write_text(html, encoding='utf-8')

uri = html_path.resolve().as_uri()
cmd = [
    str(chrome),
    '--headless=new',
    '--disable-gpu',
    '--no-pdf-header-footer',
    f'--print-to-pdf={pdf_path}',
    uri,
]
proc = subprocess.run(cmd, capture_output=True, text=True)
if proc.returncode != 0 or not pdf_path.exists():
    sys.stderr.write(proc.stdout + '\n' + proc.stderr + '\n')
    raise SystemExit(f'PDF no generado (code={proc.returncode})')

html_path.unlink(missing_ok=True)
print(pdf_path)
print(pdf_path.stat().st_size)

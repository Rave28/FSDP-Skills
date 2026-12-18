"""Bind source/export bytes and generate offline static PDF. No claim of visual QA from hash alone."""
import hashlib,shutil,subprocess,json
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bind(source,export):return {'source_sha256':sha(source),'export_sha256':sha(export),'source_bytes':Path(source).stat().st_size,'export_bytes':Path(export).stat().st_size}
def verify_binding(source,export,m):return bind(source,export)==m

def render_pdf(source,export,engine='chromium'):
    """Only locally authored trusted self-contained HTML; no arbitrary uploaded scripts.
    Preserve CSS A4 size. Review each final page, including RTL and answer separation.
    """
    source=Path(source).resolve();export=Path(export).resolve();html=source.read_text(encoding='utf-8')
    if engine=='chromium':
        from playwright.sync_api import sync_playwright
        exe=shutil.which('chromium') or shutil.which('chromium-browser')
        if not exe:raise RuntimeError('Chromium unavailable')
        with sync_playwright() as p:
            b=p.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox']);page=b.new_page();page.route('**/*',lambda r:r.abort());page.set_content(html,wait_until='load');page.evaluate('document.fonts.ready');page.emulate_media(media='print');page.pdf(path=str(export),prefer_css_page_size=True,print_background=True);b.close()
    elif engine=='weasyprint':
        from weasyprint import HTML
        def deny(url,*a,**k):raise ValueError('external resource refused: '+url)
        HTML(string=html,url_fetcher=deny).write_pdf(export)
    else:raise ValueError('unsupported renderer')
    return bind(source,export)

def outline_svg(source,output):
    """For trusted locally authored SVG only. Keep the editable source and text ledger.
    Inkscape's output must be independently visually inspected and parsed.
    """
    from xml.etree import ElementTree as ET
    r=ET.parse(source).getroot()
    for e in r.iter():
        if e.tag.rsplit('}',1)[-1] in ('script','foreignObject','image','a','style'):raise ValueError('unsafe/unsupported SVG element')
        for k,v in e.attrib.items():
            if k.rsplit('}',1)[-1].lower().startswith('on') or 'url(' in v or k.endswith('href'):raise ValueError('active or external reference')
    exe=shutil.which('inkscape')
    if not exe:raise RuntimeError('Inkscape unavailable')
    subprocess.run([exe,str(source),'--export-text-to-path','--export-plain-svg','--export-filename='+str(output)],check=True,capture_output=True,timeout=60)
    root=ET.parse(output).getroot()
    if any(e.tag.rsplit('}',1)[-1] in ('text','tspan') for e in root.iter()):raise ValueError('live text remains')
    return bind(source,output)

"""HTML → PDF (Chrome/Playwright), екі өтумен: мазмұн беттерінің нөмірлері нақты."""
import pickle, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import pymupdf
ROOT = Path(__file__).resolve().parent.parent; TMP = ROOT / "report_build" / "tmp"
sys.path.insert(0, str(ROOT))
from report_build.lib import Rep
heads, h = pickle.load(open(TMP / "html.pkl", "rb"))
R = Rep.__new__(Rep); R.heads, R.h = heads, h
OUT = ROOT / "reports" / "AIU_Strategic_Analytics_Sembek_Alisher_KZ.pdf"
def render(html):
    f = TMP / "r.html"; f.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.goto(f"file://{f}"); pg.wait_for_timeout(1500)
        pg.pdf(path=str(OUT), format="A4", print_background=True, margin={"top": "20mm", "bottom": "20mm", "left": "30mm", "right": "15mm"},
               display_header_footer=True, header_template="<span></span>", footer_template='<div style="font-size:10px;width:100%;text-align:center;font-family:Times New Roman"><span class="pageNumber"></span></div>')
        b.close()
norm = lambda s: re.sub(r"\s+", "", s).lower()
def find_pages():
    txt = [norm(p.get_text()) for p in pymupdf.open(OUT)]; res = {}
    start = next(i for i, t in enumerate(txt) if "жоғарыбілімберужүйесіқазақстанда" in t)
    for i, (l, t) in enumerate(heads):
        if t == "МАЗМҰНЫ": continue
        key = norm(t)[:40]
        for pn in range(start, len(txt)):
            if key in txt[pn]: res[i + 1] = pn + 1; start = pn; break
    return res, len(txt)
pages, n = find_pages(); render(R.html(pages)); pages2, n2 = find_pages()
print("беттер:", n2, "| мазмұн сәйкестігі:", pages == pages2)
if pages != pages2: render(R.html(pages2)); print("қайта", find_pages()[0] == pages2)

"""python-docx көмекші функциялары: A4, Times New Roman, нөмірлеу, гиперсілтеме, TOC."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import pandas as pd, html as _html, base64
from pathlib import Path
E=_html.escape
def _fmt(t): 
    parts=E(t).split('**'); return ''.join(('<b>'+x+'</b>') if i%2 else x for i,x in enumerate(parts))

FONT = "Times New Roman"
class Rep:
    def __init__(self):
        d = self.d = Document(); s = d.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3), Cm(1.5), Cm(2), Cm(2)
        st = d.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(14); st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.line_spacing = 1.15; st.paragraph_format.space_after = Pt(4)
        for n, sz in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 14)):
            h = d.styles[n]; h.font.name = FONT; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0)
            h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT); h.element.rPr.rFonts.set(qn("w:ascii"), FONT); h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
            h.paragraph_format.space_before = Pt(14 if n == "Heading 1" else 10); h.paragraph_format.space_after = Pt(6); h.paragraph_format.keep_with_next = True
        self.tn = self.fn = 0; self.h = []; self.heads = []
        # беттер нөмірі төменде ортада
        f = s.footer.paragraphs[0]; f.alignment = WD_ALIGN_PARAGRAPH.CENTER; self._field(f, "PAGE")
        # TOC жаңарту
        sett = d.settings.element; u = OxmlElement("w:updateFields"); u.set(qn("w:val"), "true"); sett.append(u)
    def _field(self, p, instr):
        r = p.add_run(); r.font.name = FONT
        for t, txt in (("begin", None), (None, instr), ("separate", None), ("text", "1"), ("end", None)):
            if t == "text": e = OxmlElement("w:t"); e.text = txt
            elif t is None: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = instr
            else: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
            r._r.append(e)
    def toc(self):
        self.h.append('@@TOC@@')
        p = self.d.add_paragraph(); self._field(p, 'TOC \\o "1-2" \\h \\z \\u')
    def h1(self, t, pb=True):
        if pb: self.pagebreak()
        self.heads.append((1, t)); self.h.append(f'<h1 id="h{len(self.heads)}">{E(t)}</h1>')
        return self.d.add_heading(t, 1)
    def h2(self, t):
        self.heads.append((2, t)); self.h.append(f'<h2 id="h{len(self.heads)}">{E(t)}</h2>'); return self.d.add_heading(t, 2)
    def h3(self, t):
        self.h.append(f'<h3>{E(t)}</h3>'); return self.d.add_heading(t, 3)
    def pagebreak(self):
        self.h.append('<div class="pb"></div>'); self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    def p(self, t, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, size=None):
        self.h.append(f'<p class="{"ind" if indent else ""}" style="{"font-size:%dpt" % size if size else ""}">{_fmt(t)}</p>')
        para = self.d.add_paragraph(); para.alignment = align
        if indent: para.paragraph_format.first_line_indent = Cm(1.25)
        self._runs(para, t, bold, italic, size); return para
    def _runs(self, para, t, bold=False, italic=False, size=None):
        parts = t.split("**")
        for i, s in enumerate(parts):
            if not s: continue
            r = para.add_run(s); r.bold = bold or i % 2 == 1; r.italic = italic; r.font.name = FONT
            if size: r.font.size = Pt(size)
    def bullets(self, items):
        self.h.append('<ul>' + ''.join(f'<li>{_fmt(t)}</li>' for t in items) + '</ul>')
        for t in items:
            para = self.d.add_paragraph(style="List Bullet"); para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; self._runs(para, t)
    def formula(self, t):
        self.h.append(f'<div class="fm">{E(t)}</div>')
        para = self.d.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = para.add_run(t); r.italic = True; r.font.name = "Cambria Math"; r.font.size = Pt(13)
    def code(self, t, size=8):
        self.h.append(f'<pre style="font-size:{size}pt">{E(t.rstrip())}</pre>')
        for ln in t.rstrip().split("\n"):
            para = self.d.add_paragraph(); para.paragraph_format.space_after = Pt(0); para.paragraph_format.line_spacing = 1.0
            r = para.add_run(ln); r.font.name = "Menlo"; r.font.size = Pt(size)
            sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "F2F3F8"); para._p.get_or_add_pPr().append(sh)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
    def table(self, df, caption, widths=None, size=10):
        self.tn += 1
        c = self.d.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.LEFT; c.paragraph_format.keep_with_next = True
        self._runs(c, f"{self.tn}-кесте. {caption}", italic=False, size=12)
        self._ht(df, caption, size)
        t = self.d.add_table(rows=1, cols=len(df.columns)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, col in enumerate(df.columns):
            cell = t.rows[0].cells[i]; cell.text = ""; r = cell.paragraphs[0].add_run(str(col)); r.bold = True; r.font.size = Pt(size); r.font.name = FONT
            sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "DADCF0"); cell._tc.get_or_add_tcPr().append(sh)
        hdr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); hdr.append(th)
        for row in df.itertuples(index=False):
            cells = t.add_row().cells
            for i, v in enumerate(row):
                if isinstance(v, float) and (v != v or v in (float("inf"), float("-inf"))): v = "—"
                elif isinstance(v, float): v = f"{v:.4g}" if abs(v) < 1 else f"{v:,.2f}".replace(",", " ").rstrip("0").rstrip(".")
                cells[i].text = ""; para = cells[i].paragraphs[0]; para.paragraph_format.space_after = Pt(0)
                r = para.add_run(str(v)); r.font.size = Pt(size); r.font.name = FONT
        if widths:
            for row in t.rows:
                for i, w in enumerate(widths): row.cells[i].width = Cm(w)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
    def fig(self, path, caption, width=15.5):
        self.fn += 1
        b = base64.b64encode(Path(path).read_bytes()).decode(); self.h.append(f'<figure><img src="data:image/png;base64,{b}" style="width:{min(width,15.5)/15.5*100:.0f}%"><figcaption>{self.fn}-сурет. {E(caption)}</figcaption></figure>')
        para = self.d.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER; para.paragraph_format.keep_with_next = True
        para.add_run().add_picture(str(path), width=Cm(width))
        c = self.d.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER; self._runs(c, f"{self.fn}-сурет. {caption}", size=12)
    def link(self, para, text, url):
        self.h.append(f'<a href="{url}">{E(text)}</a>' + ('</div>' if self.h[-1].startswith('<div class="ct"') else ''))
        rid = self.d.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
        h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid); r = OxmlElement("w:r"); rp = OxmlElement("w:rPr")
        c = OxmlElement("w:color"); c.set(qn("w:val"), "0563C1"); u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rf = OxmlElement("w:rFonts"); rf.set(qn("w:ascii"), FONT); rf.set(qn("w:hAnsi"), FONT)
        rp.append(rf); rp.append(c); rp.append(u); r.append(rp); t = OxmlElement("w:t"); t.text = text; r.append(t); h.append(r); para._p.append(h)
    def center(self, t, size=14, bold=False, space=6):
        self.h.append(f'<div class="ct" style="font-size:{size}pt;font-weight:{700 if bold else 400};margin-bottom:{space}pt">{E(t)}' + ('' if t.endswith(': ') else '</div>'))
        para = self.d.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER; para.paragraph_format.space_after = Pt(space)
        r = para.add_run(t); r.bold = bold; r.font.size = Pt(size); r.font.name = FONT; return para
    def save(self, path): self.d.save(path)

    def _ht(self, df, caption, size):
        def fv(v):
            if isinstance(v, float) and (v != v or v in (float("inf"), float("-inf"))): return "—"
            if isinstance(v, float): v = f"{v:.4g}" if abs(v) < 1 else f"{v:,.2f}".replace(",", " ").rstrip("0").rstrip(".")
            return E(str(v))
        h = f'<div class="cap">{self.tn}-кесте. {E(caption)}</div><table style="font-size:{min(size,10)}pt"><thead><tr>' + "".join(f"<th>{E(str(c))}</th>" for c in df.columns) + "</tr></thead><tbody>"
        for row in df.itertuples(index=False): h += "<tr>" + "".join(f"<td>{fv(v)}</td>" for v in row) + "</tr>"
        self.h.append(h + "</tbody></table>")
    def html(self, toc_pages=None):
        toc = '<div class="toc">' + "".join(f'<div class="t{l}"><span>{E(t)}</span><span class="pg">{(toc_pages or {}).get(i+1, "")}</span></div>' for i, (l, t) in enumerate(self.heads) if t != "МАЗМҰНЫ") + "</div>"
        body = "".join(self.h).replace("@@TOC@@", toc)
        return HTML_HEAD + body + "</body></html>"
HTML_HEAD = """<!doctype html><html lang="kk"><head><meta charset="utf-8"><style>
@page{size:A4;margin:20mm 15mm 20mm 30mm}
body{font-family:'Times New Roman',serif;font-size:14pt;line-height:1.25;text-align:justify}
h1{font-size:16pt;margin:0 0 8pt;break-after:avoid} h2{font-size:14pt;margin:12pt 0 5pt;break-after:avoid} h3{font-size:14pt;font-style:italic;break-after:avoid}
p{margin:0 0 4pt} p.ind{text-indent:1.25cm} .pb{break-after:page} ul{margin:3pt 0 5pt 0;padding-left:1.1cm}
.ct{text-align:center} figure{margin:6pt 0;text-align:center;break-inside:avoid} figure img{max-width:100%} figcaption{font-size:12pt}
.cap{font-size:12pt;margin:6pt 0 2pt;break-after:avoid;text-align:left}
table{border-collapse:collapse;width:100%;margin-bottom:6pt;text-align:left} th,td{border:.5pt solid #444;padding:2pt 4pt;vertical-align:top} th{background:#DADCF0} thead{display:table-header-group} tr{break-inside:avoid}
pre{font-family:Menlo,monospace;background:#F2F3F8;padding:4pt;white-space:pre-wrap;word-break:break-all;margin:3pt 0 6pt;line-height:1.15}
.fm{text-align:center;font-style:italic;margin:5pt 0;font-family:'Cambria Math','Times New Roman',serif}
a{color:#0563C1;text-decoration:underline}
.toc .t1{font-weight:bold;margin-top:5pt} .toc .t2{padding-left:1cm;font-size:13pt} .toc div{display:flex;justify-content:space-between;border-bottom:1px dotted #aaa} .toc .pg{margin-left:8pt}
</style></head><body>"""

#!/usr/bin/env python3
"""언어별 기획서 PDF: python3 tools/build_plan_pdf.py FONTS_ROOT  (newsroom_intl/ 에서 실행)
FONTS_ROOT 아래에 package(KR), noto-sans-sc/package, noto-sans-jp/package 가 있어야 함."""
import sys, os, re, html, subprocess, tempfile
fr = os.path.abspath(sys.argv[1])
root = os.path.abspath('.')
out = os.path.join(root, 'pdf'); os.makedirs(out, exist_ok=True)
LANGS = {'en':'영어(미국)','ru':'러시아어','it':'이탈리아어','es':'스페인어','pt-br':'브라질 포르투갈어',
         'no':'노르웨이어','ja':'일본어','de':'독일어','nl':'네덜란드어','sv':'스웨덴어','zh':'중국어'}
def css_for(pkg, fam, weights=(400,700)):
    s = ''
    for w in weights:
        for f in sorted(os.listdir(pkg)):
            pass
        t = open(os.path.join(pkg, f'{w}.css'), encoding='utf8').read()
        t = t.replace('url(./files/', f'url(file://{pkg}/files/')
        s += t
    return s
kr = os.path.join(fr, 'package'); sc = os.path.join(fr, 'noto-sans-sc', 'package'); jp = os.path.join(fr, 'noto-sans-jp', 'package')
FONTS = css_for(kr,'KR') + css_for(sc,'SC') + css_for(jp,'JP')
BASE = """
@page { size: A4; margin: 16mm 14mm 16mm 14mm; }
body { font-size: 9.5pt; line-height: 1.5; color: #1a1a1a; }
h1 { font-size: 16pt; border-bottom: 2px solid #1f3a5f; padding-bottom: 4px; color: #1f3a5f; }
h2 { font-size: 12.5pt; margin-top: 1.3em; color: #1f3a5f; page-break-after: avoid; }
h3 { font-size: 10.5pt; margin-top: 1em; page-break-after: avoid; border-left: 4px solid #8aa4c8; padding-left: 6px; }
p { margin: 0.3em 0; } li { margin: 0.1em 0; }
blockquote { margin: 0.5em 0; padding: 0.2em 0.8em; background: #f2f5fa; border-left: 3px solid #8aa4c8; color: #333; }
table { border-collapse: collapse; width: 100%; margin: 0.5em 0; font-size: 8pt; }
tr { page-break-inside: avoid; } th,td { border: 1px solid #c5cfdd; padding: 2px 5px; vertical-align: top; word-break: break-word; }
th { background: #e8eef7; } code { font-size: 8.5pt; background: #f0f0f0; padding: 0 2px; }
.cover { height: 225mm; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; page-break-after: always; }
.cover .t { font-size: 26pt; font-weight: 700; color:#1f3a5f; } .cover .s { font-size: 15pt; margin-top: 9mm; } .cover .m { font-size: 10pt; margin-top: 12mm; color:#666; }
"""
js = """
const { chromium } = require('playwright');
(async () => { const [,, h, p, label] = process.argv;
 const b = await chromium.launch(); const pg = await b.newPage();
 await pg.goto('file://' + h, { waitUntil: 'load' }); await pg.evaluate(() => document.fonts.ready);
 await pg.pdf({ path: p, format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<div></div>',
  footerTemplate: '<div style="width:100%;font-size:8px;color:#777;text-align:center;font-family:sans-serif">' + label + ' — <span class="pageNumber"></span> / <span class="totalPages"></span></div>',
  margin: { top: '16mm', bottom: '16mm', left: '14mm', right: '14mm' } });
 await b.close(); })();
"""
jp_ = os.path.join(tempfile.gettempdir(), 'render_plan_pdf.js'); open(jp_, 'w').write(js)
npm_root = subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()
for code, name in LANGS.items():
    src = open(os.path.join(root, code, 'PLAN.md'), encoding='utf8').read()
    m = re.match(r'#\s*(.+)', src); title = m.group(1).strip() if m else code
    stack = {'zh':"'Noto Sans SC','Noto Sans KR','Noto Sans JP'", 'ja':"'Noto Sans JP','Noto Sans KR','Noto Sans SC'"}.get(code, "'Noto Sans KR','Noto Sans JP','Noto Sans SC'")
    body = subprocess.run(['pandoc','-f','gfm','-t','html5'], input=src.encode('utf8'), capture_output=True, check=True).stdout.decode('utf8')
    cover = (f'<div class="cover"><div class="t">La Rédaction — {html.escape(name)}판</div>'
             f'<div class="s">현지화 기획서</div><div class="m">6시즌 × 12화 = 72화 기획 · 집필 전 단계<br>모든 인물·기관·사건은 허구입니다</div></div>')
    doc = f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{FONTS}{BASE} body{{font-family:{stack},sans-serif}}</style></head><body>{cover}{body}</body></html>'
    hp = os.path.join(tempfile.gettempdir(), f'plan_{code}.html'); open(hp,'w',encoding='utf8').write(doc)
    pdf = os.path.join(out, f'Plan_{code}.pdf')
    subprocess.run(['node', jp_, hp, pdf, f'La Rédaction · {name}판 기획서'], check=True, env={**os.environ,'NODE_PATH':npm_root})
    print(code, os.path.getsize(pdf)//1024, 'KB')

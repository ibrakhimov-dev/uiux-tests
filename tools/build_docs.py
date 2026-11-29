"""docs.html: Documentation bo'limlarini 4 tilda yaratadi (tools/docs_tr.json asosida).
Har til uchun mundarija va bo'limlar alohida bloklarda; sahifadagi skript faqat tanlangan tildagisini ko'rsatadi.
Yangi dars qo'shish: docs_tr.json'ga har til uchun bo'lim qo'shing, keyin: python3 tools/build_docs.py"""
import json, re, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs.html'
DATA = ROOT / 'tools' / 'docs_tr.json'
START, END = '<!--docs:start-->', '<!--docs:end-->'
LANGS = ['uz', 'ru', 'en', 'ja']

def extract_uz(src):
    """Birinchi ishga tushirishda o'zbekcha matnni mavjud docs.html'dan oladi."""
    toc = dict(re.findall(r'<a href="#dars-(\d+)">\d+ · ([^<]+)</a>', src))
    secs = {}
    for n, body in re.findall(r'<section class="card doc-sec" id="dars-(\d+)">(.*?)</section>', src, re.S):
        h2 = re.search(r'<h2[^>]*>(.*?)</h2>', body, re.S)[1]
        intro = re.search(r'<p class="intro">(.*?)</p>', body, re.S)[1]
        d = re.findall(r'<span class="th">(.*?)</span><span class="de">(.*?)</span>', body, re.S)
        secs[n] = {'toc': html.unescape(toc[n]), 'h2': html.unescape(h2), 'intro': html.unescape(intro),
                   'd': [[html.unescape(a), html.unescape(b)] for a, b in d]}
    return {'toc_label': 'Mundarija', 'chip': '{n}-dars', 'secs': secs}

def render(lang, data):
    e = html.escape
    on = lang == 'uz'
    disp = 'contents' if on else 'none'
    nums = sorted(data['secs'], key=int)
    out = [f'    <div class="doc-lang" data-doc-lang="{lang}" lang="{lang}" style="display:{disp}">',
           f'    <nav class="toc card" style="padding:12px" aria-label="{e(data["toc_label"])}">',
           '      <div class="caption" style="padding:6px 12px" data-t="docs.toc"></div>']
    out += [f'      <a href="#dars-{n}">{n} · {e(data["secs"][n]["toc"])}</a>' for n in nums]
    out += ['    </nav>', '', '    <div style="display:grid;gap:16px">']
    for n in nums:
        s = data['secs'][n]
        idattr = f' id="dars-{n}"' if on else ''
        out += [f'      <section class="card doc-sec" data-sec="dars-{n}"{idattr}>',
                f'        <span class="chip chip-brand">{e(data["chip"].format(n=n))}</span>',
                f'        <h2 class="h2" style="margin-top:12px">{e(s["h2"])}</h2>',
                f'        <p class="intro">{e(s["intro"])}</p>',
                '        <div class="decisions">']
        out += [f'          <div class="decision"><span class="th">{e(a)}</span><span class="de">{e(b)}</span></div>' for a, b in s['d']]
        out += ['        </div>', '      </section>', '']
    out[-1:] = ['    </div>', '    </div>']
    return '\n'.join(out)

def main():
    src = DOCS.read_text(encoding='utf-8')
    data = json.loads(DATA.read_text(encoding='utf-8'))
    if START not in src:
        data['uz'] = extract_uz(src)
        DATA.write_text(json.dumps({k: data[k] for k in LANGS}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        i = src.index('    <nav class="toc card"'); j = src.index('  </div>\n</main>')
        src = src[:i] + START + '\n' + src[j:]
        src = src.replace(START + '\n', START + '\n' + END + '\n', 1)
    missing = [(l, n) for n in data['uz']['secs'] for l in LANGS if n not in data[l]['secs']]
    if missing: raise SystemExit(f'tarjima yetishmaydi: {missing}')
    block = '\n'.join(render(l, data[l]) for l in LANGS)
    src = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: f'{START}\n{block}\n    {END}', src, flags=re.S)
    DOCS.write_text(src, encoding='utf-8')
    print('docs.html:', ', '.join(f'{l} {len(data[l]["secs"])}' for l in LANGS))

if __name__ == '__main__':
    main()

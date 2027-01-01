# Stránky Pomoc a Ochrana soukromí z textů appky: python3 gen.py ../prekladac-iphone
import json, os, re, sys, html
app = sys.argv[1]
E = lambda t: html.escape(t, quote=False)
CSS = 'body{margin:0;background:#fff;color:#10243c;font:18px/1.55 system-ui,-apple-system,sans-serif;overflow-wrap:anywhere}main{max-width:640px;margin:auto;padding:18px 20px 60px}a{color:#0560c4}h1{font-size:30px;line-height:1.15}h2{font-size:21px}input{box-sizing:border-box;width:100%;padding:14px;font:18px system-ui;border:2px solid #0560c4;border-radius:14px}details{border-bottom:1px solid #cfdcea}summary{font-weight:700;font-size:20px;padding:14px 0;cursor:pointer}button,.btn{display:inline-block;font:600 18px system-ui;padding:13px 20px;border-radius:999px;border:2px solid #0560c4;background:#0560c4;color:#fff;text-decoration:none;margin:0 8px 8px 0;cursor:pointer}button.no{background:none;color:#0560c4}.step{background:#eaf2fd;border-radius:14px;padding:4px 16px 8px;margin-bottom:12px}[hidden]{display:none!important}'
JS = '''const q=document.getElementById('q');q.oninput=()=>{for(const d of document.querySelectorAll('details'))d.hidden=!d.textContent.toLocaleLowerCase().includes(q.value.toLocaleLowerCase())}
for(const d of document.querySelectorAll('details')){const s=[...d.querySelectorAll('.step')],end=d.querySelector('.end'),ok=d.querySelector('.ok'),ask=d.querySelector('.ask');let i=0
const show=()=>{s.forEach((x,n)=>x.hidden=n!==i);end.hidden=i<s.length;ask.hidden=i>=s.length};show()
d.querySelector('.no').onclick=()=>{i++;show()};d.querySelector('.yes').onclick=()=>{d.open=false;i=0;show()}}'''
def page(path, lang, title, body, script=''):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TalkyTrip: {E(title)}</title><style>{CSS}</style></head><body><main><p><a href="../">TalkyTrip</a></p>{body}</main>{"<script>"+script+"</script>" if script else ""}</body></html>\n')
book = json.load(open(app + '/App/Help/help.json'))
for lang, root in (('cs', 'cs/app/talkytrip'), ('en', 'app/talkytrip'), ('uk', 'uk/app/talkytrip')):
    b = book[lang]
    mail = lambda t: f'<a class="btn" href="mailto:TalkyTrip@czech-society.com?subject=TalkyTrip&amp;body={html.escape(t.replace(" ", "%20"))}">{E(b["write"])}</a>'
    body = f'<h1>{E(b["title"])}</h1><input id="q" type="search" placeholder="{E(b["search"])}" aria-label="{E(b["search"])}">'
    for t in b['topics']:
        steps = ''.join(f'<div class="step"><p><small>{E(b["step"].replace("%1", str(n)).replace("%2", str(len(t["steps"]))))}</small></p><p>{E(s["text"])}</p></div>' for n, s in enumerate(t['steps'], 1))
        body += f'<details><summary>{E(t["title"])}</summary>{steps}<div class="ask"><p>{E(b["helped"])}</p><button class="yes">{E(b["yes"])}</button><button class="no">{E(b["no"])}</button></div><div class="end" hidden><p>{E(b["last"])}</p>{mail(t["title"])}</div></details>'
    body += f'<p style="margin-top:28px">{mail("")}</p>'
    page(f'{root}/pomoc/index.html', lang, b['title'], body, JS)
def inline(t):
    t = E(t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    return re.sub(r'\[(.+?)\]\((https:[^)\s]+)\)', r'<a href="\2">\1</a>', t)
def line(t):
    if t.startswith('#'): return f'<h2>{inline(re.sub("^#+ ", "", t))}</h2>'
    if t.startswith('|'):
        cells = [inline(c.strip()) for c in t.split('|') if c.strip()]
        if all(set(c) <= set('-: ') for c in cells): return ''
        return '<p><b>' + cells[0] + '</b><br>' + '<br>'.join(cells[1:]) + '</p>'
    return f'<p>{inline(t)}</p>'
for lang, root in (('cs', 'cs/app/talkytrip/soukromi'), ('en', 'app/talkytrip/soukromi'), *((c, f'app/talkytrip/soukromi/{c}') for c in ('de', 'pl', 'es', 'fr', 'ru', 'uk'))):
    lines = [l for l in open(f'{app}/App/Legal/soukromi-eu-{lang}.txt').read().split('\n') if l.strip()]
    page(f'{root}/index.html', lang, re.sub('^#+ | TalkyTrip', '', lines[0]).strip(), ''.join(line(l) for l in lines))

# Stránka hovoru na našem webu: stejná jako na serveru, jen volá server na jeho adrese.
SERVER = 'talkytrip-hovory-hl6fnattrq-ew.a.run.app'
s = open(app + '/Server/call.html').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
sub("`${location.protocol === 'http:' ? 'ws' : 'wss'}://${location.host}/hovor`", f"'wss://{SERVER}/hovor'")
sub("`/soukromi/${code}`", f"`https://{SERVER}/soukromi/${{code}}`")
sub('<meta charset="utf-8">\n', '<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\' blob:; worker-src blob:; style-src \'unsafe-inline\'; connect-src wss://' + SERVER + '; base-uri \'none\'">\n<meta name="referrer" content="no-referrer">\n<meta name="robots" content="noindex">\n')
# Cizí stránka si hovor nesmí vložit do rámečku.
sub('<script>\n', '<script>\nif (top !== self) { document.body.replaceChildren(); throw new Error("frame") }\n')
os.makedirs('hovor', exist_ok=True)
open('hovor/index.html', 'w').write(s)

"""Gera o PDF do plano alimentar no modelo do Lucas (capa com foto, avaliação, refeições, substituições,
orientações, cozinha segura e lista de compras).

Uso:  python3 gerar_pdf.py dados_do_paciente.py  [saida.pdf]
Os dados do paciente (peso, exames etc.) NÃO ficam no repositório: guarde o arquivo de dados fora dele.
Veja LEIA.md e exemplo.py para o formato.
Precisa de: playwright (chromium) e as fontes Inter / Inter Display instaladas.
"""
import sys, runpy, pathlib, base64, html, math

AQUI = pathlib.Path(__file__).parent
D = runpy.run_path(sys.argv[1])['D']
SAIDA = sys.argv[2] if len(sys.argv) > 2 else f"/mnt/user-data/outputs/Plano alimentar - {D['nome']}.pdf"

def b64(p): return 'data:image/png;base64,' + base64.b64encode((AQUI / p).read_bytes()).decode()
LOGO, FOTO = b64('logo.png'), b64('lucas.png')
e = html.escape
def rich(t):  # **negrito**
    t = e(t); parts = t.split('**')
    return ''.join(f'<b>{p}</b>' if i % 2 else p for i, p in enumerate(parts))

CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,sans-serif;color:#1E2B22;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;padding:14mm 17mm 20mm;background:#fff}
.pg:last-child{page-break-after:auto}
.top{display:flex;justify-content:space-between;align-items:flex-start;height:16mm}
.top img{height:12.5mm}
.top span{font-size:7.6pt;color:#444;margin-top:2mm}
.tag{display:inline-block;background:#8AC243;color:#063306;font-weight:800;font-size:7pt;letter-spacing:.22em;text-transform:uppercase;padding:1.6mm 3.6mm;border-radius:6mm;margin-top:2mm}
h1{font-family:'Inter Display',Inter;font-weight:800;color:#005102;font-size:21pt;letter-spacing:-.02em;margin:4.5mm 0 4mm}
h2{font-family:'Inter Display',Inter;font-weight:800;color:#005102;font-size:11.5pt;margin:6mm 0 3mm}
p.t{font-size:9.6pt;line-height:1.6;margin-bottom:2.6mm}
.foot{position:absolute;left:17mm;right:17mm;bottom:11mm;border-top:.3mm solid #E3E9DC;padding-top:2.4mm;font-size:6.8pt;color:#444;display:flex;justify-content:space-between}
.small{font-size:7pt;color:#555;margin-top:3mm}
.nums{display:grid;gap:3.2mm;margin:4mm 0}
.num{background:#005102;border-radius:3.2mm;padding:4mm 4mm 4.5mm;color:#fff}
.num b{display:block;font-family:'Inter Display',Inter;font-weight:800;font-size:17pt;color:#8AC243;margin-bottom:1.5mm}
.num span{font-size:7.4pt;line-height:1.45;display:block}
.num.l{background:#E3EFD3;color:#1E2B22}.num.l b{color:#005102}
.list li{list-style:none;display:flex;align-items:center;gap:4mm;font-size:9.4pt;margin:3.4mm 0}
.list i{font-style:normal;width:6.4mm;height:6.4mm;border-radius:50%;background:#8AC243;color:#063306;font-weight:800;font-size:7.6pt;display:flex;align-items:center;justify-content:center;flex:none}
.ruler{position:relative;margin:9mm 0 7mm}
.bar{display:flex;height:5mm;border-radius:2.5mm;overflow:hidden}
.bar div{height:100%}
.labs{display:flex;font-size:6.6pt;color:#444;margin-top:2mm}.labs div{text-align:center}
.mk{position:absolute;top:-7.6mm;transform:translateX(-50%);background:#005102;color:#fff;font-size:6.8pt;font-weight:800;padding:1.2mm 2.6mm;border-radius:3mm;white-space:nowrap}
.mk:after{content:'';position:absolute;left:50%;bottom:-1.4mm;margin-left:-1.4mm;border:1.4mm solid transparent;border-bottom:0;border-top-color:#005102}
.two{display:grid;grid-template-columns:1fr 1fr;gap:3.6mm}
.box{background:#F2F6EC;border-radius:3.2mm;padding:5mm 5mm 4mm}
.box h3,.wbox h3{font-family:'Inter Display',Inter;font-weight:800;color:#005102;font-size:9.4pt;margin-bottom:3mm}
.dots li{list-style:none;position:relative;padding-left:4.6mm;font-size:8.3pt;line-height:1.5;margin-bottom:1.8mm}
.dots li:before{content:'';position:absolute;left:0;top:1.6mm;width:1.8mm;height:1.8mm;border-radius:50%;background:#8AC243}
.meal{border:.3mm solid #E3E9DC;border-radius:3.2mm;padding:5mm 5mm 4mm;display:grid;grid-template-columns:27mm 1fr;margin-bottom:3.4mm}
.meal .h{font-family:'Inter Display',Inter;font-weight:800;color:#005102;font-size:13pt}
.meal .n{font-family:'Inter Display',Inter;font-weight:800;color:#005102;font-size:9.6pt}
.meal .n small{font-family:Inter;font-weight:500;color:#444;font-size:6.8pt;margin-left:2mm}
.meal ul{margin:1.4mm 0 2.4mm}
.meal li{list-style:none;position:relative;padding-left:5mm;font-size:8.6pt;margin:1.8mm 0}
.meal li:before{content:'';position:absolute;left:.4mm;top:1.5mm;width:1.9mm;height:1.9mm;border-radius:50%;background:#8AC243}
.troca{background:#E3EFD3;border-radius:2.4mm;padding:2.6mm 3.4mm;font-size:6.8pt;line-height:1.6}
.meta{background:#005102;color:#fff;border-radius:3.2mm;padding:5mm 5mm 4mm;margin-top:1mm}
.meta h3{font-family:'Inter Display',Inter;font-weight:800;color:#8AC243;font-size:9.4pt;margin-bottom:2mm}
.meta div{font-size:8.6pt;line-height:1.7}.meta small{font-size:6.8pt;opacity:.9}
.grp{border:.3mm solid #E3E9DC;border-radius:3.2mm;padding:5mm 5mm 4mm;margin-bottom:3.4mm}
.grp .hd{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:2mm}
.grp .hd b{font-family:'Inter Display',Inter;font-weight:800;color:#005102;font-size:9.8pt}.grp .hd span{font-size:6.8pt;color:#444}
.grp table{width:100%;border-collapse:collapse}
.grp td{font-size:8pt;padding:1.9mm 1mm;border-bottom:.3mm solid #EEF2E8}
.grp td:last-child{text-align:right;font-weight:800;color:#005102}
.grp .no{background:#E3EFD3;border-radius:2.4mm;padding:2.6mm 3.4mm;font-size:7pt;margin-top:3mm}
.wbox{border:.35mm solid #8AC243;border-radius:3.2mm;padding:5mm}
.wbox p{font-size:8.6pt;line-height:1.6}
.steps li{list-style:none;display:flex;align-items:center;gap:4mm;font-size:8.6pt;line-height:1.5;margin:3.2mm 0}
.steps i{font-style:normal;width:6.4mm;height:6.4mm;border-radius:50%;background:#8AC243;color:#063306;font-weight:800;font-size:7.2pt;display:flex;align-items:center;justify-content:center;flex:none}
table.buy{width:100%;border-collapse:collapse;margin-top:2mm}
table.buy th{font-size:6.6pt;letter-spacing:.14em;text-transform:uppercase;color:#444;text-align:left;padding:2mm 1.6mm;border-bottom:.45mm solid #005102;font-weight:600}
table.buy td{font-size:8.2pt;padding:2.15mm 1.6mm;border-bottom:.3mm solid #EEF2E8}
table.buy th:last-child,table.buy td:last-child{text-align:right}
table.buy tr.tot td{font-weight:800;color:#005102;border-bottom:0}
.alert{background:#FFF6EC;border:.35mm solid #F0A04B;border-radius:3.2mm;padding:4.6mm 5mm;margin-top:4mm}
.alert h3{font-family:'Inter Display',Inter;font-weight:800;color:#B4561B;font-size:9.4pt;margin-bottom:2.4mm}
.alert li{font-size:8pt;line-height:1.5;margin-left:4mm}
.help{background:#005102;border-radius:3.2mm;padding:5mm;color:#fff;margin-top:4mm}
.help h3{font-family:'Inter Display',Inter;font-weight:800;color:#8AC243;font-size:9.4pt;margin-bottom:2mm}.help p{font-size:8.8pt}
/* capa */
.cover{background:#F4F8EF;padding:0}
.cover .lg{position:absolute;left:17mm;top:17mm;height:17mm}
.cover .tag{position:absolute;left:17mm;top:63mm;margin:0}
.cover h1.big{position:absolute;left:17mm;top:72mm;width:84mm;font-size:30pt;line-height:1.18;margin:0}
.cover .for{position:absolute;left:17mm;top:121mm;font-size:10pt;line-height:1.65;color:#333}
.cover .sq{position:absolute;right:0;bottom:0;width:120mm;height:132mm;background:#005102}
.cover .ci{position:absolute;left:92mm;top:153mm;width:30mm;height:30mm;border-radius:50%;background:#8AC243}
.cover .ph{position:absolute;right:13mm;bottom:0;height:200mm}
.cover .ct{position:absolute;left:17mm;bottom:17mm;font-size:7.4pt;line-height:1.75;color:#222}
.cover .ct b{color:#005102}
"""

def pg(tag, title, body, cls=''):
    return f"""<section class="pg {cls}"><div class="top"><img src="{LOGO}"><span>Plano alimentar · {e(D['nome'])}</span></div>
<span class="tag">{e(tag)}</span><h1>{e(title)}</h1>{body}
<div class="foot"><span>Nutricionista Lucas Rodrigues · CRN-1 15.957 · (61) 99230-8296 · @nutri.lucasrodrigues</span><span>{{N}}</span></div></section>"""

def nums(items, light=False):
    return f'<div class="nums" style="grid-template-columns:repeat({len(items)},1fr)">' + ''.join(
        f'<div class="num{" l" if light else ""}"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in items) + '</div>'

def dots(items): return '<ul class="dots">' + ''.join(f'<li>{rich(x)}</li>' for x in items) + '</ul>'

pages = []
# 1 capa
pages.append(f"""<section class="pg cover"><img class="lg" src="{LOGO}"><span class="tag">Plano alimentar</span>
<h1 class="big">Seu plano, do jeito da sua rotina</h1>
<div class="for">Preparado para <b>{e(D['nome'])}</b><br>{e(D['data_extenso'])}</div>
<div class="sq"></div><div class="ci"></div><img class="ph" src="{FOTO}">
<div class="ct"><b>Nutricionista Lucas Rodrigues</b><br>CRN-1 15.957<br>(61) 99230-8296<br>@nutri.lucasrodrigues<br><b>Nutrição acessível, cuidado de verdade</b></div></section>""")
# 2 olá
o = D['ola']
pages.append(pg('Para começar', f"Olá, {D['nome']}!", ''.join(f'<p class="t">{rich(x)}</p>' for x in o['texto']) + nums(o['nums'])
    + '<h2>O que tem neste material</h2><ul class="list">' + ''.join(f'<li><i>{i+1}</i>{e(x)}</li>' for i, x in enumerate(o['conteudo'])) + '</ul>'
    + '<p class="small">Os resultados variam de pessoa para pessoa. Este plano é individual e não deve ser usado por outras pessoas.</p>'))
# 3 avaliação
a = D['avaliacao']; r = a['regua']
segs = r['faixas']  # [(rótulo, cor, largura %)]
bar = '<div class="bar">' + ''.join(f'<div style="width:{w}%;background:{c}"></div>' for _, c, w in segs) + '</div>'
labs = '<div class="labs">' + ''.join(f'<div style="width:{w}%">{e(l)}</div>' for l, _, w in segs) + '</div>'
pages.append(pg('Sua avaliação', 'Como você está hoje', f'<p class="t">{rich(a["intro"])}</p>' + nums(a['nums'])
    + f'<h2>{e(r["titulo"])}</h2><div class="ruler"><div class="mk" style="left:{r["pos"]}%">{e(r["marca"])}</div>{bar}{labs}</div>'
    + f'<p class="t">{rich(a["leitura"])}</p><h2>Metas de cada dia</h2>' + nums(a['metas'], light=True)
    + f'<div class="two" style="margin-top:4mm"><div class="box" style="background:#F2F6EC"><h3>O que já ajuda</h3>{dots(a["ajuda"])}</div>'
    + f'<div class="box"><h3>O que vamos cuidar juntos</h3>{dots(a["cuidar"])}</div></div>'))
# 4+ refeições (até 3 por página; a meta vai no fim)
def meal(m):
    return (f'<div class="meal"><div class="h">{e(m["h"])}</div><div><div class="n">{e(m["n"])}<small>{e(m.get("s",""))}</small></div><ul>'
            + ''.join(f'<li>{e(x)}</li>' for x in m['i']) + f'</ul><div class="troca"><b>Pode trocar:</b> {e(m["t"])}</div></div></div>')
ms = D['refeicoes']
AREA = 222  # mm úteis abaixo do título
def mh(m): return 20 + 5.2 * len(m['i']) + 3.6 * math.ceil(len(m['t']) / 105)
META_H = 16 + 5.6 * len(D['metas'])
chunks, cur, used = [], [], 0.0
for m in ms:
    h = mh(m)
    if cur and (used + h > AREA or len(cur) >= D.get('refeicoes_por_pagina', 4)): chunks.append(cur); cur, used = [], 0.0
    cur.append(m); used += h
if cur and used + META_H > AREA and len(cur) > 1: chunks.append(cur[:-1]); cur = cur[-1:]
chunks.append(cur)
for k, ch in enumerate(chunks):
    body = ''.join(meal(m) for m in ch)
    if k == len(chunks) - 1:
        body += (f'<div class="meta"><h3>Minha meta até o retorno ({e(D["retorno"])})</h3><div>' + '<br>'.join('• ' + e(x) for x in D['metas'])
                 + '</div><small>Os resultados variam de pessoa para pessoa.</small></div>')
    pages.append(pg('Seu plano', 'Refeição por refeição', body))
# substituições (2 ou 3 grupos por página, pelo tamanho)
def grp(g):
    nome, porc, linhas, no = g
    return (f'<div class="grp"><div class="hd"><b>{e(nome)}</b><span>{e(porc)}</span></div><table>' + ''.join(f'<tr><td>{e(a)}</td><td>{e(b)}</td></tr>' for a, b in linhas)
            + f'</table><div class="no">No plano: {e(no)}</div></div>')
intro = '<p class="t">Cada linha vale <b>1 porção</b>. Você pode trocar um alimento por outro do <b>mesmo grupo</b>, na medida indicada, sem sair do plano. Assim dá para aproveitar a promoção do mercado e variar as refeições da semana.</p>'
cur, used, first = [], 0.0, True
def flush():
    global cur, used, first
    if cur: pages.append(pg('Lista de substituições', 'Troque dentro do mesmo grupo', (intro if first else '') + ''.join(cur))); first = False
    cur, used = [], 0.0
for g in D['grupos']:
    h = 24 + len(g[2]) * 6.2
    if cur and used + h > AREA - (16 if first else 0): flush()
    cur.append(grp(g)); used += h
flush()
# orientações (4 cartões por página)
cards = D['orientacoes']
for i in range(0, len(cards), 4):
    body = '<div class="two">' + ''.join(f'<div class="box"><h3>{e(t)}</h3>{dots(it)}</div>' for t, it in cards[i:i + 4]) + '</div>'
    body += '<p class="small">Os resultados variam de pessoa para pessoa. Qualquer dúvida sobre estas orientações, me chama no WhatsApp.</p>'
    pages.append(pg('Orientações', 'Para o seu dia a dia', body))
# cozinha segura
c = D['cozinha']
pages.append(pg('Cozinha segura', 'Comida pronta e segura em casa', f'<div class="wbox"><h3>{e(c["destaque"][0])}</h3><p>{rich(c["destaque"][1])}</p></div>'
    + f'<h2>{e(c["preparo_titulo"])}</h2><ul class="steps">' + ''.join(f'<li><i>{i+1}</i>{e(x)}</li>' for i, x in enumerate(c['preparo'])) + '</ul>'
    + f'<div class="two" style="margin-top:4mm"><div class="box"><h3>Quanto tempo dura</h3>{dots(c["dura"])}</div><div class="box"><h3>Na hora de comer</h3>{dots(c["comer"])}</div></div>'))
# compras
cp = D['compras']
rows = ''.join(f'<tr><td>{e(a)}</td><td>{e(b)}</td><td>{e(v)}</td></tr>' for a, b, v in cp['itens'])
body = (f'<table class="buy"><tr><th style="width:48%">Item</th><th>Quantidade</th><th>Estimativa</th></tr>{rows}<tr class="tot"><td>Total aproximado</td><td></td><td>{e(cp["total"])}</td></tr></table>'
        f'<p class="small">{e(cp["obs"])}</p>')
if D.get('alerta'):
    body += f'<div class="alert"><h3>{e(D["alerta"][0])}</h3><ul>' + ''.join(f'<li>{rich(x)}</li>' for x in D['alerta'][1]) + '</ul></div>'
body += '<div class="help"><h3>Estou aqui para te ajudar</h3><p>Dúvida, dificuldade ou vontade de trocar algo? Me chama no WhatsApp <b>(61) 99230-8296</b>.</p></div>'
pages.append(pg('Lista de compras', cp.get('titulo', 'Sua parte da semana'), body))

doc = '\n'.join(p.replace('{N}', str(i + 1)) for i, p in enumerate(pages))
HTML = f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{doc}</body></html>'
tmp = pathlib.Path('/tmp/plano_pdf.html'); tmp.write_text(HTML, encoding='utf-8')
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pgx = b.new_page(); pgx.goto(tmp.as_uri()); pgx.wait_for_timeout(400)
    pathlib.Path(SAIDA).parent.mkdir(parents=True, exist_ok=True)
    pgx.pdf(path=SAIDA, format='A4', print_background=True, prefer_css_page_size=True); b.close()
print('ok', SAIDA, len(pages), 'páginas')

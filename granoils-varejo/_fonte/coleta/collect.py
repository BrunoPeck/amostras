"""Junta o que foi lido da loja (crawl/) num dados.json limpo para o gerador do site."""
import json, re, html, glob, os, sys, unicodedata
from html.parser import HTMLParser

CR = sys.argv[1]          # pasta crawl
OUT = sys.argv[2]         # arquivo dados.json
sys.path.insert(0, os.path.dirname(__file__))
from cards import cards

def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def R(p): return open(os.path.join(CR, p), encoding='utf-8').read()

# ---------- produtos ----------
prods = {}
for f in glob.glob(os.path.join(CR, 'api/p*.json')):
    P = json.load(open(f))['Product']
    pid = P['id']
    V = json.load(open(os.path.join(CR, f'api/v{pid}.json'))).get('Variants', [])
    vars_ = []
    for v in V:
        v = v['Variant']
        tam = v['Sku'][0]['value'] if v.get('Sku') else ''
        av = (v.get('payment_option_details') or [{}])[0].get('value')
        vars_.append(dict(id=v['id'], tam=tam, de=float(v['price']), por=float(v['promotional_price'] or v['price']), avista=float(av) if av else None))
    order = {'60ml': 0, '250ml': 1, '1L': 2, '1 Litro': 2}
    vars_.sort(key=lambda x: order.get(x['tam'], 9))
    imgs = [i['https'] for i in P.get('ProductImage', [])]
    av = (P.get('payment_option_details') or [{}])[0].get('value')
    prods[pid] = dict(
        id=pid, nome=P['name'].strip(), slug=slugify(P['name']),
        url_original=P['url']['https'], categoria=P['category_id'],
        relacionadas=P.get('related_categories') or [],
        de=float(P['price']), por=float(P['promotional_price'] or P['price']),
        avista=float(av) if av else None,
        variacoes=vars_, imagens_orig=imgs,
        nota=int(P['rating'] or 0), avaliacoes=int(P['count_rating'] or 0),
        descricao_html=P['description'] or '', resumo=(P.get('description_small') or '').strip(),
    )

# ---------- categorias do menu (ordem "mais vendido" da loja) ----------
cats_cards = json.load(open(os.path.join(CR, 'cats.json')))
tree = json.load(open(os.path.join(CR, 'api/tree.json')))
flat = {}
def walk(n):
    for c in n:
        C = c.get('Category', c); flat[C['id']] = C; walk(C.get('children') or [])
walk(tree['Category'])
def descr(cid):
    d = flat[cid].get('small_description') or ''
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', d)).split())
menu_cats = [('3', 'oleos-vegetais', 'Óleos Vegetais'), ('84', 'novos-oleos-faciais', 'Novos Óleos Faciais'),
             ('82', 'novos-oleos-pele-e-cabelo', 'Novos Óleos Pele & Cabelo'), ('42', 'oleos-essenciais', 'Óleos Essenciais'),
             ('41', 'ofertas', 'Ofertas')]
categorias = []
for cid, slug, nome in menu_cats:
    ids = [d['id'] for d in cats_cards[slug]]
    categorias.append(dict(id=cid, slug=slug, nome=nome, descricao=descr(cid), produtos=ids, url_original=flat[cid]['link']['https']))
ordem_global = []
for c in categorias:
    for i in c['produtos']:
        if i not in ordem_global: ordem_global.append(i)
# categorias "por aplicação" (ativas na Tray, fora do menu)
apl_ids = ['15', '17', '9', '60', '62', '68', '70', '64', '72', '66']
aplicacoes = []
for cid in apl_ids:
    C = flat[cid]
    ids = [i for i in ordem_global if cid in prods[i]['relacionadas'] or prods[i]['categoria'] == cid]
    aplicacoes.append(dict(id=cid, nome=html.unescape(C['name']), slug='por-aplicacao-' + C['slug'].split('/')[-1], descricao=descr(cid), produtos=ids, url_original=C['link']['https']))
outras = []
for cid in ['76', '80']:
    C = flat[cid]
    outras.append(dict(id=cid, nome=html.unescape(C['name']), slug=C['slug'], ativo=C.get('active'), qtd=sum(1 for i in ordem_global if cid in prods[i]['relacionadas'])))

# ---------- blog ----------
posts = json.load(open(os.path.join(CR, 'posts.json')))
for p in posts:
    s = p['url'].rstrip('/').split('/')[-1]
    p['slug'] = s
    raw = R(f'post/{s}.html')
    i = raw.find('class="imagemNoticia"')
    i = raw.find('>', i) + 1 if i > 0 else raw.find("<div class='board'>", raw.find('<h1'))
    j = raw.find('<!-- Ativar compartilhamento', i)
    p['corpo_html'] = raw[i:j]
    k = raw.find('id="noticiaProdutos"')
    rel = re.findall(r'href="(?:https://www\.granoils\.com\.br)?/([^"#?]+)"', raw[k:k + 20000]) if k > 0 else []
    prod_paths = {pp['url_original'].split('.br/')[1] for pp in prods.values()}
    p['relacionados'] = [i for u in dict.fromkeys(rel) for i, pp in prods.items() if pp['url_original'].split('.br/')[1] == u]

# ---------- páginas institucionais ----------
paginas = {}
for f in ['empresa', 'manifesto', 'contato', 'propriedades-dos-produtos', 'responsabilidade-social', 'mapa',
          'programa-de-reciclagem', 'ecossustentabilidade', 'seguranca', 'envio', 'pagamento', 'tempo-de-garantia',
          'depoimentos-de-clientes', 'privacidade', 'termos-de-uso', 'atacado', 'rastreio-e-prazo-de-entrega',
          'politica-de-devolucao-e-reembolso', 'blog']:
    raw = R(f'p/{f}.html')
    t = re.search(r'<title>([^<]*)', raw).group(1)
    t = html.unescape(t.split(' - Óleos')[0].split(' | ')[0]).strip()
    i = raw.find('class="board_htm description"')
    if i > 0:
        i = raw.find('>', i) + 1
        j = raw.find('class="pages-menu"', i)
        j = raw.rfind('<div', i, j)
        body = raw[i:j]
    else:
        a = raw.find('</header>'); b = raw.find('<footer', a); body = raw[a:b]
    paginas[f] = dict(titulo=t, html=body)

dep = []
raw = R('p/depoimentos-de-clientes.html')
txt = html.unescape(re.sub(r'<[^>]+>', '\n', raw[raw.find('</header>'):]))
txt = '\n'.join(l.strip() for l in txt.split('\n') if l.strip())
for m in re.finditer(r'Nome:\s*(.*?)\nAvalia\S*:\n(.*?)\nData Depoimento:\n(.*?)\nDepoimento:\n(.*?)\n', txt):
    dep.append(dict(nome=m.group(1), avaliacao=m.group(2), data=m.group(3), texto=m.group(4).replace('rnrn', ' ')))
# pontos de venda (página Onde encontrar)
raw = R('p/mapa.html')
pontos = []
for m in re.finditer(r'coords:\s*\[([-\d.]+),\s*([-\d.]+)\],\s*info:\s*"([^"]+)"', raw):
    info = html.unescape(m.group(3)).replace('\U0001f3ea', '').replace('\U0001f6a9', '')
    nome, _, end = info.partition('<br>')
    pontos.append(dict(lat=float(m.group(1)), lng=float(m.group(2)), nome=nome.strip(), endereco=end.strip()))

json.dump(dict(produtos=prods, ordem=ordem_global, categorias=categorias, aplicacoes=aplicacoes, outras_categorias=outras,
               posts=posts, paginas=paginas, depoimentos=dep, pontos=pontos), open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(prods), 'produtos', len(posts), 'posts', len(paginas), 'paginas', len(dep), 'depoimentos')
for a in aplicacoes: print(a['slug'], len(a['produtos']))
for o in outras: print(o)
for d in dep: print(d)
print(len(pontos),'pontos', pontos[0])
print(sum(1 for p in posts if p['relacionados']),'posts com produto relacionado')

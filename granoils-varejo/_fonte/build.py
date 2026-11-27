"""Gera todas as páginas da amostra a partir de _fonte/dados.json (conteúdo real da loja).

Uso:  python3 _fonte/build.py
Cabeçalho, rodapé, card de produto e moldura das páginas ficam em funções únicas aqui
(o equivalente aos "includes" do tema da Tray). Não edite os .html gerados à mão:
mude o modelo aqui ou os dados e rode de novo.
"""
import json, os, re, html
from html.parser import HTMLParser

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
D = json.load(open(os.path.join(AQUI, 'dados.json')))
IM = json.load(open(os.path.join(AQUI, 'imagens.json')))
DATA = '27/11/2026'
LOJA = 'https://www.granoils.com.br'
WA = '5511934674007'
ATACADO_SITE = '../granoils-atacado/index.html'   # amostra do site de atacado (mesmo repositório)
P = D['produtos']
esc = lambda s: html.escape(str(s), quote=True)

def brl(v): return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
def parcelas(v): return max(1, min(6, int(v // 20)))
def opcoes(p): return [(v['tam'], v['de'], v['por'], v['avista']) for v in p['variacoes']] or [('', p['de'], p['por'], p['avista'])]

# ---------------------------------------------------------------- mapas de links
CATS = {c['slug']: c for c in D['categorias']}
CAT_ID = {c['id']: c for c in D['categorias']}
APL = {a['id']: a for a in D['aplicacoes']}
POSTS = D['posts']
for p in P.values():
    p['imgs'] = IM['produtos'].get(p['id'], [])
INST = ['empresa', 'manifesto', 'contato', 'propriedades-dos-produtos', 'responsabilidade-social', 'mapa',
        'programa-de-reciclagem', 'ecossustentabilidade', 'seguranca', 'envio', 'pagamento', 'tempo-de-garantia',
        'depoimentos-de-clientes', 'privacidade', 'termos-de-uso', 'atacado', 'rastreio-e-prazo-de-entrega',
        'politica-de-devolucao-e-reembolso']
LINKS = {}
for p in P.values(): LINKS[p['url_original'].split('.br/')[1]] = 'produto/' + p['slug'] + '.html'
for c in D['categorias']: LINKS[c['slug']] = c['slug'] + '.html'
for a in D['aplicacoes']: LINKS[a['url_original'].split('.br/')[1]] = a['slug'] + '.html'
for po in POSTS: LINKS[po['slug']] = 'blog/' + po['slug'] + '.html'
for s in INST: LINKS[s] = s + '.html'
LINKS.update({'noticias': 'blog.html', 'blog': 'blog.html', '': 'index.html', 'lancamentos': 'novos-oleos-pele-e-cabelo.html'})

def local(href, r):
    """Converte um link da loja em link relativo da amostra (ou devolve externo)."""
    h = html.unescape(href.strip())
    m = re.match(r'^(?:https?:)?//(?:www\.)?granoils\.com\.br/?(.*)$', h) or (re.match(r'^/(.*)$', h) if not h.startswith('//') else None)
    if m:
        path = m.group(1).split('#')[0].split('?')[0].strip('/')
        if path in LINKS: return r + LINKS[path], False
        if path.startswith('loja/busca'): return r + 'busca.html', False
        return LOJA + '/' + path, True
    if 'granoils-atacado.com.br' in h: return r + ATACADO_SITE, False
    return h, h.startswith('http')

# ---------------------------------------------------------------- limpeza do HTML vindo da Tray
class Limpa(HTMLParser):
    OK = {'p', 'br', 'strong', 'em', 'ul', 'ol', 'li', 'h2', 'h3', 'h4', 'a', 'img', 'table', 'thead', 'tbody', 'tr', 'td', 'th', 'blockquote', 'hr'}
    TROCA = {'b': 'strong', 'i': 'em', 'h1': 'h2', 'h5': 'h3', 'h6': 'h3'}
    PULA = {'script', 'style', 'form', 'input', 'button', 'select', 'textarea', 'iframe', 'svg', 'noscript', 'label', 'option', 'link'}
    def __init__(s, r):
        super().__init__(convert_charrefs=True); s.r = r; s.o = []; s.pula = 0; s.pilha = []
    def handle_starttag(s, t, a):
        if t in s.PULA: s.pula += 1; return
        if s.pula: return
        t = s.TROCA.get(t, t); a = dict(a)
        if t not in s.OK: return
        if t == 'img':
            src = a.get('src') or a.get('data-src') or ''
            if src in IM['conteudo']: s.o.append(f'<img src="{s.r}{IM["conteudo"][src]}" alt="{esc(a.get("alt") or "")}" loading="lazy">')
            return
        if t == 'a':
            href = a.get('href') or ''
            if not href or href.startswith('javascript'): s.pilha.append(None); return
            u, ext = local(href, s.r)
            s.o.append(f'<a href="{esc(u)}"' + (' target="_blank" rel="noopener"' if ext else '') + '>'); s.pilha.append('a'); return
        s.o.append('<br>' if t == 'br' else '<hr>' if t == 'hr' else f'<{t}>')
    def handle_endtag(s, t):
        if t in s.PULA: s.pula = max(0, s.pula - 1); return
        if s.pula: return
        t = s.TROCA.get(t, t)
        if t == 'a':
            if s.pilha and s.pilha.pop() == 'a': s.o.append('</a>')
            return
        if t in s.OK and t not in ('br', 'img', 'hr'): s.o.append(f'</{t}>')
    def handle_data(s, d):
        if not s.pula: s.o.append(esc(d))

def limpa(h, r):
    L = Limpa(r); L.feed(h); x = ''.join(L.o)
    x = x.replace('\xa0', ' ')
    x = re.sub(r'[ \t\r\n]+', ' ', x)
    x = re.sub(r'<(p|h2|h3|h4|li|strong|em)>\s*(?:<br>\s*)*', r'<\1>', x)
    x = re.sub(r'\s*(?:<br>\s*)+</(p|h2|h3|h4|li|strong|em)>', r'</\1>', x)
    for _ in range(3): x = re.sub(r'<(p|strong|em|h2|h3|h4|li)>\s*</\1>', '', x)
    # parágrafo só com negrito: vira título (caixa alta → h2; pergunta/frase → h3)
    def tit(m):
        t = m.group(1).strip(); txt = re.sub('<[^>]+>', '', t)
        if len(txt) > 140: return m.group(0)
        return f'<h2 class="caixa-alta">{t}</h2>' if txt.upper() == txt and len(txt) > 3 else f'<h3>{t}</h3>'
    x = re.sub(r'<p>\s*(?:<em>)?\s*<strong>((?:(?!</?p>).){2,200}?)</strong>\s*(?:</em>)?\s*</p>', tit, x)
    # sequências de "• item" viram lista
    def lista(m):
        itens = re.findall(r'<p>\s*(?:<em>)?\s*[•·-]\s*(.*?)\s*(?:</em>)?\s*</p>', m.group(0))
        return '<ul>' + ''.join(f'<li>{i}</li>' for i in itens) + '</ul>'
    x = re.sub(r'(?:<p>\s*(?:<em>)?\s*[•·]\s*.*?</p>\s*){2,}', lista, x)
    x = re.sub(r'>\s+<', '><', x).replace('</p>', '</p>\n').replace('</h2>', '</h2>\n').replace('</h3>', '</h3>\n').replace('</ul>', '</ul>\n')
    return x.strip()

# ---------------------------------------------------------------- partes reutilizáveis (includes)
ICONES = {
 'busca': '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
 'conta': '<svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.5 4.5-7 8-7s7 2.5 8 7"/></svg>',
 'sacola': '<svg viewBox="0 0 24 24"><path d="M5 7h14l-1.5 13h-11z"/><path d="M9 7a3 3 0 0 1 6 0"/></svg>',
 'menu': '<svg viewBox="0 0 24 24"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
 'caminhao': '<svg viewBox="0 0 24 24"><path d="M3 7h11v9H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/></svg>',
 'folha': '<svg viewBox="0 0 24 24"><path d="M5 19C5 10 10 5 19 5c0 9-5 14-14 14z"/><path d="M5 19l8-8"/></svg>',
 'gota': '<svg viewBox="0 0 24 24"><path d="M12 3s-6 8-6 12a6 6 0 0 0 12 0c0-4-6-12-6-12z"/></svg>',
 'escudo': '<svg viewBox="0 0 24 24"><path d="M12 3l8 4v5c0 5-3.5 8-8 9-4.5-1-8-4-8-9V7z"/><path d="M9 12l2 2 4-4"/></svg>',
 'seta': '<svg class="seta" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
}
REDES = [('https://www.facebook.com/granoils', 'Facebook', '<path d="M14 8h3V4h-3c-2.8 0-4 1.8-4 4v2H7v4h3v8h4v-8h3l1-4h-4V8.5c0-.3.2-.5.5-.5z"/>'),
         ('https://br.pinterest.com/granoils/', 'Pinterest', '<path d="M12 2a10 10 0 0 0-3.6 19.3c-.1-.8-.2-2 0-2.9l1.2-5s-.3-.6-.3-1.5c0-1.4.8-2.5 1.8-2.5.9 0 1.3.7 1.3 1.5 0 .9-.6 2.2-.9 3.4-.2 1 .5 1.9 1.6 1.9 1.9 0 3.3-2 3.3-4.9 0-2.5-1.8-4.3-4.4-4.3-3 0-4.8 2.3-4.8 4.6 0 .9.4 1.9.8 2.4l.1.4-.3 1.2c0 .2-.2.3-.4.2-1.4-.6-2.2-2.6-2.2-4.2 0-3.4 2.5-6.6 7.2-6.6 3.8 0 6.7 2.7 6.7 6.3 0 3.8-2.4 6.8-5.7 6.8-1.1 0-2.2-.6-2.5-1.3l-.7 2.6c-.2 1-.9 2.2-1.4 2.9A10 10 0 1 0 12 2z"/>'),
         ('https://www.youtube.com/channel/UCOyKE39ceNlQVGBk3okjEMw', 'YouTube', '<path d="M22 8.2a3 3 0 0 0-2-2.1C18.2 5.6 12 5.6 12 5.6s-6.2 0-8 .5a3 3 0 0 0-2 2.1A31 31 0 0 0 1.6 12 31 31 0 0 0 2 15.8a3 3 0 0 0 2 2.1c1.8.5 8 .5 8 .5s6.2 0 8-.5a3 3 0 0 0 2-2.1 31 31 0 0 0 .4-3.8 31 31 0 0 0-.4-3.8zM10 15V9l5.2 3z"/>'),
         ('https://www.instagram.com/granoils.br/', 'Instagram', '<path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zM17.3 5.5a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4zM21.9 7.9c-.1-1.6-.4-3-1.6-4.2S17.7 2.2 16.1 2.1C14.5 2 9.5 2 7.9 2.1c-1.6.1-3 .4-4.2 1.6S2.2 6.3 2.1 7.9C2 9.5 2 14.5 2.1 16.1c.1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.6.1 6.6.1 8.2 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.6.1-6.6 0-8.2zM19.8 18a3.2 3.2 0 0 1-1.8 1.8c-1.3.5-4.3.4-5.7.4s-4.4.1-5.7-.4A3.2 3.2 0 0 1 4.8 18c-.5-1.3-.4-4.3-.4-5.7s-.1-4.4.4-5.7A3.2 3.2 0 0 1 6.6 4.8c1.3-.5 4.3-.4 5.7-.4s4.4-.1 5.7.4a3.2 3.2 0 0 1 1.8 1.8c.5 1.3.4 4.3.4 5.7s.1 4.4-.4 5.7z"/>')]
def redes():
    return '<div class="redes">' + ''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}"><svg viewBox="0 0 24 24">{s}</svg></a>' for u, n, s in REDES) + '</div>'

# menu principal: o mesmo da loja (ordem e nomes), "|" quebra o rótulo em duas linhas
NAV = [
    ('oleos-vegetais.html', 'Óleos|Vegetais', None, ''),
    ('novos-oleos-faciais.html', 'Novos Óleos|Faciais', None, ''),
    ('novos-oleos-pele-e-cabelo.html', 'Novos Óleos|Pele & Cabelo', None, ''),
    ('oleos-essenciais.html', 'Óleos|Essenciais', None, ''),
    ('encontre-seu-oleo.html', 'Encontre|seu óleo', [(a['slug'] + '.html', a['nome'], f"{len(a['produtos'])} produtos") for a in D['aplicacoes']], ''),
    ('propriedades-dos-produtos.html', 'Propriedades|dos Produtos', None, ''),
    ('blog.html', 'Blog', None, ''),
    ('ofertas.html', 'Ofertas', None, 'of'),
    ('responsabilidade-social.html', 'Responsabilidade|Social', None, ''),
    ('atacado.html', 'Atacado|Indústria', [('atacado.html', 'Atacado na loja', 'bombonas de 5, 25 e 200 litros'), (ATACADO_SITE, 'Site Atacado & Indústria', 'granoils-atacado.com.br')], ''),
    ('mapa.html', 'Onde|Encontrar', None, ''),
]
TOPO_LINKS = [('empresa.html', 'Sobre nós'), ('manifesto.html', 'Manifesto'), ('contato.html', 'Contato')]
RODAPE_INST = [('empresa', 'Sobre a empresa Gran Oils'), ('manifesto', 'Manifesto'), ('responsabilidade-social', 'Responsabilidade Social'),
               ('ecossustentabilidade', 'Ecossustentabilidade'), ('programa-de-reciclagem', 'Programa de reciclagem'), ('propriedades-dos-produtos', 'Propriedades dos Produtos'),
               ('depoimentos-de-clientes', 'Depoimentos de Clientes'), ('blog', 'Blog / Notícias'), ('atacado', 'Atacado'), ('mapa', 'Onde encontrar')]
RODAPE_AJUDA = [('contato', 'Contato'), ('envio', 'Envio'), ('pagamento', 'Pagamento'), ('rastreio-e-prazo-de-entrega', 'Rastreio e prazo de entrega'),
                ('politica-de-devolucao-e-reembolso', 'Política de devolução e reembolso'), ('tempo-de-garantia', 'Tempo de Garantia'), ('seguranca', 'Segurança'),
                ('privacidade', 'Política de Privacidade'), ('termos-de-uso', 'Termos de uso')]

def cabecalho(r, ativo):
    def item(href, rot, sub, cls):
        u = r + href
        cur = ' aria-current="page"' if href == ativo else ''
        partes = rot.split('|')
        h = f'<li class="{cls}"><a href="{u}"{cur}>' + '<br>'.join(esc(x) for x in partes) + '</a>'
        if sub:
            h += '<ul class="sub">' + ''.join(f'<li><a href="{r + s}">{esc(n)}<small>{esc(d)}</small></a></li>' for s, n, d in sub) + '</ul>'
        return h + '</li>'
    return f'''<div id="faixa-amostra">Amostra de layout – não é o site oficial da Gran Oils</div>
<div class="grao" aria-hidden="true"></div>
<div class="faixa" aria-label="Avisos"><div class="trilha">{''.join(f'<span>{t}</span>' for t in FAIXA * 2)}</div></div>
<div class="topo-inst"><div class="wrap"><nav class="esq" aria-label="Institucional">{''.join(f'<a href="{r}{h}">{t}</a>' for h, t in TOPO_LINKS)}</nav>
<div class="dir"><a href="{r}rastreio-e-prazo-de-entrega.html">Rastrear pedido</a><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp (11) 93467-4007</a>{redes()}</div></div></div>
<header class="cab" id="cab">
 <div class="wrap nav">
  <a class="logo" href="{r}index.html"><img src="{r}img/logo-granoils.png" alt="Gran Oils — Natureza que transforma" width="112" height="36"></a>
  <form class="busca" action="{r}busca.html" role="search"><input name="q" type="search" placeholder="O que você procura? Ex.: óleo de argan" aria-label="Buscar produtos"><button type="submit" aria-label="Buscar">{ICONES['busca']}</button></form>
  <div class="acoes">
   <a href="{r}conta.html" aria-label="Minha conta">{ICONES['conta']}<span class="rot">Olá! Entre<b>Minha conta</b></span></a>
   <button type="button" data-sacola aria-label="Abrir sacola">{ICONES['sacola']}<i class="cont-sacola">0</i><span class="rot">Minha<b>Sacola</b></span></button>
   <button class="hamb" type="button" data-abre-menu aria-label="Abrir menu">{ICONES['menu']}</button>
  </div>
 </div>
 <nav class="menu" aria-label="Categorias"><div class="wrap"><ul>{''.join(item(*n) for n in NAV)}</ul></div></nav>
</header>'''

FAIXA = ['Black Friday: até 50% off em óleos vegetais e essenciais', 'Frete grátis acima de R$ 299 para o Estado de SP',
         'Até 6x no cartão (parcela mínima R$ 20)', 'Desconto no pagamento à vista no Pix', 'Óleos 100% naturais, prensados a frio']

def menu_movel(r):
    lin = lambda h, t: f'<a href="{r + h}">{esc(t)}</a>'
    h = '<div class="grupo">Loja</div>'
    for href, rot, sub, _ in NAV:
        h += lin(href, rot.replace('|', ' '))
        if sub: h += '<div class="sub-m">' + ''.join(lin(s, n) for s, n, _ in sub) + '</div>'
    h += '<div class="grupo">Institucional</div>' + ''.join(lin(a, b) for a, b in TOPO_LINKS) + lin('rastreio-e-prazo-de-entrega.html', 'Rastrear pedido') + lin('conta.html', 'Minha conta')
    return f'<aside class="movel" id="movel" aria-label="Menu"><div class="m-topo"><a class="logo" href="{r}index.html"><img src="{r}img/logo-granoils.png" alt="Gran Oils" width="94" height="30" style="height:30px"></a><button class="g-fechar" type="button" data-fecha aria-label="Fechar menu" style="color:var(--claro)">×</button></div><nav>{h}</nav></aside>'

def rodape(r):
    col = lambda t, itens: f'<div><h3>{t}</h3><ul>' + ''.join(f'<li><a href="{r}{LINKS[s]}">{esc(n)}</a></li>' for s, n in itens) + '</ul></div>'
    cats = [(c['slug'], c['nome']) for c in D['categorias']]
    return f'''<footer class="rod">
 <div class="wrap">
  <div class="f-news">
   <div><span class="olho">Novidades e ofertas</span><h2>Dicas de uso e promoções, <em>sem excesso.</em></h2></div>
   <form data-amostra><input type="email" placeholder="Seu melhor e-mail" aria-label="E-mail" required><button class="btn btn-ouro" type="submit">Quero receber</button><p class="ok">Amostra: na loja real, o cadastro vai para a newsletter da Tray.</p></form>
  </div>
  <div class="f-cols">
   <div><a class="logo" href="{r}index.html" style="display:inline-flex;margin-bottom:16px"><img src="{r}img/logo-granoils.png" alt="Gran Oils" width="112" height="36"></a><p style="color:var(--claro-suave);font-size:14.5px;max-width:300px">Óleos vegetais 100% naturais, extraídos por prensagem a frio. Natureza que transforma.</p>{redes()}</div>
   <div><h3>Categorias</h3><ul>{''.join(f'<li><a href="{r}{s}.html">{esc(n)}</a></li>' for s, n in cats)}<li><a href="{r}encontre-seu-oleo.html">Encontre seu óleo</a></li><li><a href="{r}{ATACADO_SITE}">Atacado & Indústria</a></li></ul></div>
   {col('Institucional', RODAPE_INST)}
   {col('Ajuda', RODAPE_AJUDA)}
   <div><h3>Atendimento</h3><ul><li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp (11) 93467-4007</a></li><li><a href="mailto:contact@granoils.com">contact@granoils.com</a></li><li>Segunda a sexta, das 9h às 18h, exceto feriados</li><li>Caixa postal 77588 · Santo André - SP · CEP 09110-970</li></ul>
   <div class="pags" aria-label="Formas de pagamento"><span>Pix</span><span>Boleto</span><span>Visa</span><span>Mastercard</span><span>Elo</span><span>Amex</span></div></div>
  </div>
 </div>
 <div class="gigante" aria-hidden="true">Natureza que transforma</div>
 <p class="copy">Copyright © 2022 - www.granoils.com.br · Todos os direitos reservados · Preços e estoque sujeitos a alteração sem aviso prévio · Vendas sujeitas a análise e confirmação dos dados · Em caso de divergência no valor do produto, prevalece sempre o valor do carrinho de compras · Fotos meramente ilustrativas · SNF Comercial e Industrial de Alimentos e Cosméticos Ltda · CNPJ 39.257.750/0001-89<br><br><b>Amostra de layout feita pela Começar Digital com o conteúdo da loja em {DATA}. Não é o site oficial.</b></p>
</footer>'''

def gaveta():
    return '''<div class="veu" id="veu"></div>
<aside class="gaveta" id="gaveta" aria-label="Sacola e compra rápida">
 <div class="g-topo"><h2 id="g-tit">Sacola</h2><button class="g-fechar" type="button" data-fecha aria-label="Fechar">×</button></div>
 <div class="g-miolo" id="g-miolo"></div>
 <div class="g-base" id="g-base"></div>
</aside>'''

def pagina(arq, titulo, descricao, corpo, ativo=None, css=(), js=(), classe=''):
    prof = arq.count('/'); r = '../' * prof
    css_h = ''.join(f'<link rel="stylesheet" href="{r}css/{c}">' for c in ('base.css',) + tuple(css))
    js_h = ''.join(f'<script src="{s if s.startswith("http") else r + "js/" + s}"></script>' for s in ('dados.js', 'main.js') + tuple(js))
    doc = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(titulo)} | Gran Oils (amostra)</title>
<meta name="description" content="{esc(descricao)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#14231c">
<link rel="icon" href="{r}img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bai+Jamjuree:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&display=swap" rel="stylesheet">
{css_h}
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{classe}" data-raiz="{r}">
{cabecalho(r, ativo)}
{menu_movel(r)}
<main id="conteudo">
{corpo.replace('{{R}}', r)}
</main>
{rodape(r)}
{gaveta()}
<a class="wa" href="https://api.whatsapp.com/send?phone={WA}&amp;text=Ol%C3%A1!%20Tenho%20uma%20d%C3%BAvida%20sobre%20os%20%C3%B3leos%20da%20loja." target="_blank" rel="noopener" aria-label="WhatsApp"><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2s.2-1.1.1-1.2l-.4-.3z"/></svg></a>
<div class="amostra">Amostra de layout · não publicado pela Gran Oils</div>
{js_h}
</body>
</html>
'''
    caminho = os.path.join(RAIZ, arq); os.makedirs(os.path.dirname(caminho), exist_ok=True)
    open(caminho, 'w').write(doc)
    GERADAS.append(arq)
GERADAS = []

def migalhas(itens, r=''):
    h = '<nav class="migalhas" aria-label="Você está em">'
    for i, (t, u) in enumerate(itens):
        if i: h += '<span aria-hidden="true">/</span>'
        h += f'<a href="{r}{u}">{esc(t)}</a>' if u else f'<span>{esc(t)}</span>'
    return h + '</nav>'

def topo(olho, h1, lead='', mig=None, extra=''):
    return f'''<section class="p-topo"><div class="wrap">{migalhas(mig, "{{R}}") if mig else ''}<span class="olho">{olho}</span><h1>{h1}</h1>{f'<p class="lead">{lead}</p>' if lead else ''}{extra}</div></section>'''

# ---------------------------------------------------------------- card de produto (vitrine)
def pct(p):
    o = opcoes(p)[0]; return round((1 - o[2] / o[1]) * 100) if o[1] > o[2] else 0
def card(p, ordem=0):
    o = opcoes(p)[0]; n = parcelas(o[2]); d = pct(p); u = '{{R}}produto/' + p['slug'] + '.html'
    im = p['imgs']
    est = f'<div class="estrelas">★★★★★<small>({p["avaliacoes"]})</small></div>' if p['avaliacoes'] else ''
    preco = ('<small>A partir de</small>' if p['variacoes'] else (f'<s>{brl(o[1])}</s>' if o[1] > o[2] else '')) + f'<strong>{brl(o[2])}</strong>'
    if o[3]: preco += f'<em><b>{brl(o[3])}</b> à vista no Pix</em>'
    if n > 1: preco += f'<span class="parc">ou {n}x de {brl(o[2] / n)} sem juros</span>'
    return f'''<article class="pcard rv" data-preco="{o[2]}" data-nome="{esc(p['nome'])}" data-desc="{d}" data-ordem="{ordem}">
<a class="img" href="{u}" tabindex="-1"><img src="{{{{R}}}}{im[0]}" alt="{esc(p['nome'])}" loading="lazy" width="640" height="640">{f'<img class="i2" src="{{{{R}}}}{im[1]}" alt="" loading="lazy">' if len(im) > 1 else ''}</a>
{f'<span class="selo">{"Até " if p["variacoes"] else ""}-{d}%</span>' if d else ''}<button class="rapido" type="button" data-id="{p['id']}">Compra rápida</button>
<div class="corpo"><h3><a href="{u}">{esc(p['nome'])}</a></h3>{est}<div class="preco">{preco}</div></div></article>'''

def grade(ids, ordenar=True, total=None):
    bar = ''
    if ordenar:
        bar = f'''<div class="barra"><span class="qtd">{total or len(ids)} produto{'s' if (total or len(ids)) != 1 else ''}</span><label>Classificar por <select id="ordenar"><option value="vendido">Mais vendido</option><option value="menor">Menor preço</option><option value="maior">Maior preço</option><option value="desconto">Maior desconto</option><option value="nome">Nome do produto</option></select></label></div>'''
    return bar + '<div class="grade" id="grade">' + ''.join(card(P[i], k) for k, i in enumerate(ids)) + '</div>'

# ---------------------------------------------------------------- dados para o navegador (js/dados.js)
def gera_dados_js():
    nomes_cat = {c['id']: c['nome'] for c in D['categorias']}; nomes_cat.update({a['id']: a['nome'] for a in D['aplicacoes']})
    pj = {}
    for p in P.values():
        tags = {nomes_cat.get(p['categoria'], '')} | {nomes_cat[c] for c in p['relacionadas'] if c in nomes_cat}
        pj[p['id']] = dict(id=p['id'], n=p['nome'], s=p['slug'], img=p['imgs'], de=p['de'], por=p['por'], av=p['avista'],
                           v=[[v['tam'], v['de'], v['por'], v['avista']] for v in p['variacoes']], nota=p['nota'], t=' '.join(sorted(t for t in tags if t)))
    dados = dict(atualizado=DATA, p=pj, ordem=D['ordem'],
                 apl=[dict(id=a['id'], nome=a['nome'], slug=a['slug'], ids=a['produtos']) for a in D['aplicacoes']],
                 cat=dict(vegetais=CATS['oleos-vegetais']['produtos'], ess=CATS['oleos-essenciais']['produtos']))
    open(os.path.join(RAIZ, 'js/dados.js'), 'w').write('/* Catálogo da loja Gran Oils lido em ' + DATA + ' (nome, fotos, preços e variações). Gerado por _fonte/build.py. */\nwindow.GO=' + json.dumps(dados, ensure_ascii=False, separators=(',', ':')) + ';\n')

# ================================================================ PÁGINAS
def pg_categorias():
    for c in D['categorias']:
        chips = ''
        if c['slug'] == 'oleos-vegetais':
            chips = '<div class="chips" style="margin-top:22px">' + ''.join(f'<a href="{{{{R}}}}{a["slug"]}.html">{esc(a["nome"])}</a>' for a in D['aplicacoes'][:3]) + f'<a href="{{{{R}}}}encontre-seu-oleo.html">Todas as necessidades →</a></div>'
        corpo = topo('Categoria', esc(c['nome']), esc(c['descricao']), [('Home', 'index.html'), (c['nome'], None)], chips)
        corpo += f'<section class="claro secao"><div class="wrap">{grade(c["produtos"])}<p class="nota" style="margin-top:22px">Preços, descontos e ordem "Mais vendido" lidos da loja em {DATA}. Variações de 60 ml, 250 ml e 1 litro com preços próprios na página de cada produto.</p></div></section>'
        if c['slug'] == 'ofertas':
            outros = sorted([i for i in D['ordem'] if i not in c['produtos'] and pct(P[i])], key=lambda i: -pct(P[i]))
            corpo += f'<section class="claro secao" style="padding-top:0"><div class="wrap"><div class="secao-t"><div><span class="olho">Black Friday na loja</span><h2>Também com desconto <em>hoje</em></h2></div><p class="lead" style="max-width:420px">Todos os produtos abaixo estão com preço promocional na loja em {DATA}, mesmo fora da categoria Ofertas.</p></div>{grade(outros, ordenar=False)}</div></section>'
        pagina(c['slug'] + '.html', c['nome'], c['descricao'] or c['nome'], corpo, ativo=c['slug'] + '.html')

def pg_aplicacoes():
    for a in D['aplicacoes']:
        chips = '<div class="chips" style="margin-top:22px">' + ''.join(f'<a href="{{{{R}}}}{x["slug"]}.html"{" aria-current=\"page\"" if x is a else ""}>{esc(x["nome"])}</a>' for x in D['aplicacoes']) + '</div>'
        corpo = topo('Encontre seu óleo · por aplicação', esc(a['nome']), esc(a['descricao']) if a['descricao'] else 'Categoria da própria loja (menu "Por aplicação" da Tray), hoje fora do menu principal.', [('Home', 'index.html'), ('Encontre seu óleo', 'encontre-seu-oleo.html'), (a['nome'], None)], chips)
        corpo += f'<section class="claro secao"><div class="wrap">{grade(a["produtos"])}<p class="aviso-uso" style="margin-top:24px">Classificação feita pela própria loja. Uso cosmético: leia o rótulo e faça o teste de sensibilidade antes do primeiro uso.</p></div></section>'
        pagina(a['slug'] + '.html', a['nome'], a['descricao'] or a['nome'], corpo, ativo='encontre-seu-oleo.html')

def pg_encontre():
    tiles = ''
    for a in D['aplicacoes']:
        fotos = ''.join(f'<img src="{{{{R}}}}{P[i]["imgs"][0]}" alt="" loading="lazy" style="width:56px;height:56px;border-radius:12px;object-fit:cover;border:2px solid #fff;margin-left:-10px">' for i in a['produtos'][:3])
        tiles += f'<a class="bcard rv" href="{{{{R}}}}{a["slug"]}.html"><div class="corpo"><span class="olho" style="font-size:11px">{len(a["produtos"])} produto{"s" if len(a["produtos"]) > 1 else ""}</span><h3>{esc(a["nome"])}</h3><div style="display:flex;padding-left:10px;margin-top:8px">{fotos}</div></div></a>'
    corpo = topo('Encontre seu óleo', 'O óleo certo para <em>cada necessidade.</em>', 'Responda duas perguntas ou escolha direto pela necessidade. As indicações usam as categorias "Por aplicação" que a própria loja já mantém na Tray.', [('Home', 'index.html'), ('Encontre seu óleo', None)])
    corpo += '''<section class="claro secao"><div class="wrap" style="display:grid;grid-template-columns:minmax(0,1fr);gap:40px">
<div class="quiz-caixa rv" id="quizbox"><div class="q-topo"><button class="q-voltar" id="qv" type="button">← Voltar</button><div class="q-barra"><i id="qb"></i></div><span id="qn">1 de 2</span></div><div class="q-tela" id="qt"></div></div>
<div><div class="secao-t"><div><span class="olho">Por aplicação</span><h2>Escolha pela <em>necessidade</em></h2></div><a class="btn btn-linha" href="{{R}}propriedades-dos-produtos.html">Ver propriedades de todos os óleos</a></div>
<div class="bgrade">''' + tiles + '''</div></div></div></section>'''
    pagina('encontre-seu-oleo.html', 'Encontre seu óleo', 'Descubra o óleo vegetal ou essencial Gran Oils ideal para cabelo, pele, corpo e aromaterapia.', corpo, ativo='encontre-seu-oleo.html')

def pg_produtos():
    for p in P.values():
        cat = CAT_ID.get(p['categoria']) or CATS['oleos-vegetais']
        ops = opcoes(p); o = ops[0]; n = parcelas(o[2]); im = p['imgs']
        mini = ''.join(f'<button type="button" data-src="{{{{R}}}}{x}"{" aria-current=\"true\"" if k == 0 else ""} aria-label="Foto {k + 1}"><img src="{{{{R}}}}{x}" alt="" loading="lazy"></button>' for k, x in enumerate(im))
        tams = ''
        if p['variacoes']:
            tams = '<div class="escolha"><h2>Escolha o tamanho</h2><div class="tams" role="group" aria-label="Tamanho">' + ''.join(f'<button type="button" data-vi="{k}" aria-pressed="{"true" if k == 0 else "false"}">{esc(v[0])}<small>{brl(v[2])}</small></button>' for k, v in enumerate(ops)) + '</div></div>'
        est = f'<div class="estrelas" style="margin-bottom:6px">★★★★★<small>Nota {p["nota"]} · {p["avaliacoes"]} avaliação</small></div>' if p['avaliacoes'] else ''
        desc = limpa(p['descricao_html'], '{{R}}') or '<p>' + esc(p['resumo']) + '</p>'
        wa_txt = 'Olá, gostaria de saber mais informações sobre este produto: ' + p['nome']
        rel = [i for i in cat['produtos'] if i != p['id']][:4]
        posts_rel = [po for po in POSTS if p['id'] in po.get('relacionados', [])][:3]
        blog_rel = ''
        if posts_rel:
            blog_rel = '<div class="secao-t" style="margin-top:60px"><div><span class="olho">Do blog da Gran</span><h2>Aprenda a <em>usar</em></h2></div></div><div class="bgrade">' + ''.join(bcard(po) for po in posts_rel) + '</div>'
        corpo = f'''<section class="claro secao" style="padding-top:28px"><div class="wrap">
{migalhas([('Home', 'index.html'), (cat['nome'], cat['slug'] + '.html'), (p['nome'], None)], '{{R}}')}
<div class="prod" data-produto="{p['id']}" style="margin-top:22px">
 <div class="galeria"><div class="miniaturas">{mini}</div><div class="foto">{f'<span class="selo">{"Até " if p["variacoes"] else ""}-{pct(p)}%</span>' if pct(p) else ''}<img id="foto-principal" src="{{{{R}}}}{im[0]}" alt="{esc(p['nome'])}" width="640" height="640"></div></div>
 <div class="info">
  <span class="olho">{esc(cat['nome'])}</span>
  <h1>{esc(p['nome'])}</h1>{est}
  <p class="ref">Marca Gran Oils · {('Tamanhos: ' + ', '.join(v[0] for v in ops)) if p['variacoes'] else 'Produto sem variação de tamanho'}</p>
  <div class="caixa-preco">
   <div class="de" id="pp-de">{('De ' + brl(o[1])) if o[1] > o[2] else ''}</div>
   <div class="por" id="pp-por">{brl(o[2])}</div>
   <div class="pix" id="pp-pix">{f'<b>{brl(o[3])}</b> à vista no Pix' if o[3] else ''}</div>
   <div class="parc" id="pp-parc">{f'ou {n}x de {brl(o[2] / n)} sem juros no cartão' if n > 1 else ''}</div>
   <span class="economia" id="pp-eco">{f'Economize {brl(o[1] - o[2])}' if o[1] > o[2] else ''}</span>
  </div>
  {tams}
  <div class="comprar"><div class="qtd-box"><button type="button" data-q="-1" aria-label="Menos">−</button><input id="qtd" type="number" min="1" value="1" aria-label="Quantidade"><button type="button" data-q="1" aria-label="Mais">+</button></div>
   <button class="btn btn-verde" id="bt-comprar" type="button">Adicionar à sacola</button></div>
  <div class="comprar" style="margin-top:10px"><button class="btn btn-ouro" id="bt-agora" type="button" style="flex:1">Comprar agora</button><a class="btn btn-wa" href="https://api.whatsapp.com/send?phone={WA}&amp;text={esc(html.escape(wa_txt).replace(' ', '%20'))}" target="_blank" rel="noopener">Tire suas dúvidas</a></div>
  <div class="frete"><strong style="color:var(--verde)">Simulador de frete</strong><form><input name="cep" inputmode="numeric" placeholder="Digite seu CEP" aria-label="CEP" maxlength="9"><button class="btn btn-linha" type="submit">Calcular</button></form><p class="res"></p></div>
  <div class="garantias"><div>{ICONES['folha']}100% natural, prensado a frio</div><div>{ICONES['gota']}Sem testes em animais</div><div>{ICONES['escudo']}Compra segura · 7 dias para desistir</div></div>
 </div>
</div>
<div class="abas"><div role="tablist"><button role="tab" type="button" aria-selected="true" aria-controls="ab-desc" id="t-desc">Descrição geral</button><button role="tab" type="button" aria-selected="false" aria-controls="ab-pag" id="t-pag">Pagamento</button><button role="tab" type="button" aria-selected="false" aria-controls="ab-av" id="t-av">Avaliações ({p['avaliacoes']})</button></div>
 <div role="tabpanel" id="ab-desc" aria-labelledby="t-desc"><div class="conteudo">{desc}</div></div>
 <div role="tabpanel" id="ab-pag" aria-labelledby="t-pag" hidden><div class="conteudo"><p><strong>Pix:</strong> desconto no pagamento à vista ({brl(o[3]) if o[3] else 'valor à vista'} neste produto).</p><p><strong>Cartão de crédito:</strong> parcelamento em até 6 vezes, desde que o valor mínimo de cada parcela seja de R$ 20,00.</p><p><strong>Boleto bancário</strong> também disponível. As demais instruções aparecem depois da escolha da forma de pagamento, no checkout da Tray.</p></div></div>
 <div role="tabpanel" id="ab-av" aria-labelledby="t-av" hidden><div class="conteudo">{f'<p>Nota <strong>{p["nota"]} de 5</strong> com {p["avaliacoes"]} avaliação na loja.</p>' if p['avaliacoes'] else '<p>Este produto ainda não tem avaliações na loja.</p>'}<p>Na loja real, a avaliação é feita pelo formulário nativo da Tray (com login do cliente).</p></div></div>
</div>
<div class="secao-t" style="margin-top:50px"><div><span class="olho">Da mesma categoria</span><h2>Você também <em>pode gostar</em></h2></div><a class="btn btn-linha" href="{{{{R}}}}{cat['slug']}.html">Ver {esc(cat['nome'])}</a></div>
{grade(rel, ordenar=False).replace('id="grade"', '')}
{blog_rel}
</div></section>'''
        pagina('produto/' + p['slug'] + '.html', p['nome'], (p['resumo'] or p['nome'])[:155], corpo, ativo=cat['slug'] + '.html')

def bcard(po, destaque=False):
    return f'''<article class="bcard rv{' destaque' if destaque else ''}"><div class="img"><img src="{{{{R}}}}img/blog/{po['slug']}.jpg" alt="" loading="lazy"></div><div class="corpo"><time>{po['data']}</time><h3><a href="{{{{R}}}}blog/{po['slug']}.html">{esc(po['titulo'])}</a></h3><p>{esc(po['resumo'][:170])}{'…' if len(po['resumo']) > 170 else ''}</p></div></article>'''

def pg_blog():
    corpo = topo('Blog da Gran', 'Aprenda a usar <em>cada óleo.</em>', f'{len(POSTS)} posts publicados no blog da loja (página Notícias da Tray), do mais novo ao mais antigo.', [('Home', 'index.html'), ('Blog', None)])
    corpo += '<section class="claro secao"><div class="wrap"><div class="bgrade">' + bcard(POSTS[0], True) + ''.join(bcard(po) for po in POSTS[1:]) + '</div></div></section>'
    pagina('blog.html', 'Blog', 'Dicas de uso, benefícios e cuidados com óleos vegetais e essenciais para pele e cabelos.', corpo, ativo='blog.html')
    for k, po in enumerate(POSTS):
        corpo_post = limpa(po['corpo_html'], '../')
        rel = ''.join(card(P[i]) for i in po.get('relacionados', [])[:2])
        lado = f'<div class="post-lado">{"<span class=olho>Produto do post</span>" + rel if rel else ""}<div class="aviso-uso">Conteúdo do blog da loja Gran Oils, publicado em {po["data"]}. Uso cosmético; leia o rótulo e faça o teste de sensibilidade.</div><a class="btn btn-linha" href="{{{{R}}}}blog.html">← Todos os posts</a></div>'
        viz = [POSTS[j] for j in (k - 1, k + 1) if 0 <= j < len(POSTS)]
        corpo = topo(po['data'], esc(po['titulo']), esc(po['resumo']), [('Home', 'index.html'), ('Blog', 'blog.html'), (po['titulo'][:40] + ('…' if len(po['titulo']) > 40 else ''), None)])
        corpo += f'''<section class="claro secao" style="padding-top:0"><div class="wrap"><div class="post-capa"><img src="{{{{R}}}}img/blog/{po['slug']}.jpg" alt="{esc(po['titulo'])}"></div>
<div class="post-corpo"><article class="conteudo">{corpo_post}</article>{lado}</div>
<div class="secao-t" style="margin-top:70px"><div><span class="olho">Continue lendo</span><h2>Mais do <em>blog</em></h2></div></div><div class="bgrade">{''.join(bcard(v) for v in viz)}</div></div></section>'''
        pagina('blog/' + po['slug'] + '.html', po['titulo'], po['resumo'][:155], corpo, ativo='blog.html')

INST_MENU = [('empresa', 'Sobre nós'), ('manifesto', 'Manifesto'), ('responsabilidade-social', 'Responsabilidade Social'), ('ecossustentabilidade', 'Ecossustentabilidade'),
             ('programa-de-reciclagem', 'Programa de reciclagem'), ('propriedades-dos-produtos', 'Propriedades dos Produtos'), ('depoimentos-de-clientes', 'Depoimentos'),
             ('mapa', 'Onde encontrar'), ('atacado', 'Atacado'), ('contato', 'Contato'), ('envio', 'Envio'), ('pagamento', 'Pagamento'),
             ('rastreio-e-prazo-de-entrega', 'Rastreio e prazo'), ('politica-de-devolucao-e-reembolso', 'Devolução e reembolso'), ('tempo-de-garantia', 'Tempo de garantia'),
             ('seguranca', 'Segurança'), ('privacidade', 'Privacidade'), ('termos-de-uso', 'Termos de uso')]
TIT = {'empresa': ('Sobre nós', 'Natureza que <em>transforma.</em>'), 'manifesto': ('Manifesto', 'Real, total, <em>natural.</em>'),
       'responsabilidade-social': ('Responsabilidade Social', 'Inspirando transformações <em>por todo o Brasil.</em>'),
       'ecossustentabilidade': ('Ecossustentabilidade', 'Sustentabilidade é o <em>futuro do planeta.</em>'),
       'programa-de-reciclagem': ('Programa de reciclagem', 'Seu frasco vazio <em>vale desconto.</em>'),
       'propriedades-dos-produtos': ('Propriedades dos Produtos', 'Propriedades e benefícios <em>de cada óleo.</em>'),
       'depoimentos-de-clientes': ('Depoimentos', 'Quem compra, <em>conta.</em>'), 'mapa': ('Onde encontrar', 'Gran Oils perto <em>de você.</em>'),
       'atacado': ('Atacado', 'Bombonas de 5, 25 e <em>200 litros.</em>'), 'contato': ('Contato', 'Fale com a <em>Gran Oils.</em>')}

def pg_institucionais():
    pg = D['paginas']
    for slug in INST:
        olho, h1 = TIT.get(slug, (pg[slug]['titulo'], esc(pg[slug]['titulo'])))
        menu = '<nav class="inst-menu" aria-label="Páginas institucionais"><h2>Institucional</h2>' + ''.join(f'<a href="{{{{R}}}}{s}.html"{" aria-current=\"page\"" if s == slug else ""}>{t}</a>' for s, t in INST_MENU) + '</nav>'
        miolo = limpa(pg[slug]['html'], '') if slug not in ('contato', 'mapa', 'depoimentos-de-clientes') else ''
        extra_topo = ''
        if slug == 'contato':
            miolo = f'''<p>Abaixo listamos as formas de contato disponíveis em nossa loja. Estamos ansiosos em lhe atender da melhor maneira possível.</p>
<div class="garantias" style="grid-template-columns:repeat(2,1fr);margin:26px 0"><div><b style="color:var(--verde)">Central de Atendimento</b><br><a href="https://wa.me/{WA}" target="_blank" rel="noopener">(11) 93467-4007 (WhatsApp)</a></div><div><b style="color:var(--verde)">Horário</b><br>Das 09:00 às 18:00, de segunda a sexta-feira, exceto feriados.</div><div><b style="color:var(--verde)">E-mail</b><br><a href="mailto:contact@granoils.com">contact@granoils.com</a></div><div><b style="color:var(--verde)">Endereço</b><br>Caixa postal 77588 · Santo André - SP · CEP 09110-970</div></div>
<h2>Formulário de contato</h2><form class="form-am" data-amostra style="margin:18px 0 0;max-width:560px"><label>Nome*<input required></label><label>Empresa (opcional)<input></label><label>E-mail*<input type="email" required></label><label>Telefone (opcional)<input type="tel"></label><label>Assunto (opcional)<input></label><label>Mensagem*<textarea rows="5" required></textarea></label><button class="btn btn-verde" type="submit">Enviar mensagem</button><p class="ok">Amostra: na loja real, a mensagem vai pelo formulário nativo da Tray para o e-mail da loja.</p></form>
<h2>Dados da empresa</h2><p>SNF - Comercial e Industrial de Cosméticos e Alimentos Ltda<br>CNPJ: 39.257.750/0001-89</p>'''
        if slug == 'depoimentos-de-clientes':
            deps = ''.join(f'<div class="bcard rv" style="padding:24px"><div class="estrelas" style="font-size:15px">★★★★★</div><p style="font-size:17px;color:var(--texto);margin:10px 0 14px">"{esc(d["texto"])}"</p><b style="color:var(--verde)">{esc(d["nome"])}</b><small style="color:var(--suave)">{d["data"]} · avaliação {d["avaliacao"].lower()}</small></div>' for d in D['depoimentos'])
            miolo = f'<p>{len(D["depoimentos"])} depoimentos publicados na loja (texto original dos clientes).</p><div class="bgrade" style="grid-template-columns:repeat(2,1fr);margin:24px 0 40px">{deps}</div><h2>Deixe seu depoimento sobre nós</h2><form class="form-am" data-amostra style="margin:18px 0 0;max-width:560px"><label>Nome<input required></label><label>E-mail<input type="email" required></label><label>Avaliação<select><option>Positivo</option><option>Negativo</option></select></label><label>Depoimento (máximo de 512 caracteres)<textarea rows="4" maxlength="512" required></textarea></label><button class="btn btn-verde" type="submit">Enviar depoimento</button><p class="ok">Amostra: na loja real, o depoimento passa pela moderação da Tray antes de aparecer.</p></form>'
        if slug == 'mapa':
            lista = ''.join(f'<li data-lat="{x["lat"]}" data-lng="{x["lng"]}"><b>{esc(x["nome"].title())}</b><br><small>{esc(x["endereco"].title())}</small></li>' for x in D['pontos'])
            miolo = f'''<p>Digite seu CEP e encontre produtos Gran Oils na loja parceira mais próxima. São {len(D['pontos'])} pontos de venda listados na loja (rede <a href="https://www.farmaconde.com.br/" target="_blank" rel="noopener">Farmaconde</a>).</p>
<a href="https://www.farmaconde.com.br/" target="_blank" rel="noopener"><img src="{IM['conteudo']['https://i.imgur.com/0yuuyJp.jpeg']}" alt="Farmaconde" loading="lazy"></a>
<form id="cep-mapa" style="display:flex;gap:8px;max-width:420px"><input name="cep" inputmode="numeric" placeholder="Digite seu CEP" aria-label="CEP" style="flex:1;border:1.5px solid var(--areia);border-radius:999px;padding:12px 16px;background:#fff"><button class="btn btn-verde" type="submit">Buscar</button></form>
<p id="cep-msg" class="nota" aria-live="polite"></p>
<div id="mapa-gran" style="height:420px;border-radius:22px;overflow:hidden;border:1px solid var(--areia);background:#e9eadf"></div>
<h2>Pontos de venda</h2><ol id="pontos" style="columns:2;column-gap:30px">{lista}</ol>'''
        conteudo = f'<div class="conteudo">{miolo}</div>'
        if slug == 'rastreio-e-prazo-de-entrega':
            conteudo = '<form data-rastreio style="display:flex;gap:8px;flex-wrap:wrap;max-width:560px;margin-bottom:30px"><input name="codigo" placeholder="Código de rastreio (um por vez)" aria-label="Código de rastreio" style="flex:1;min-width:220px;border:1.5px solid var(--areia);border-radius:999px;padding:12px 16px;background:#fff"><button class="btn btn-verde" type="submit">Rastrear</button></form>' + conteudo
        if slug == 'programa-de-reciclagem':
            conteudo = f'<div style="display:flex;gap:30px;align-items:center;flex-wrap:wrap;background:linear-gradient(135deg,var(--ouro),#7f7836);color:var(--floresta);border-radius:26px;padding:28px 32px;margin-bottom:30px"><div style="font-size:clamp(70px,9vw,120px);font-weight:700;line-height:.8;letter-spacing:-.06em">2x</div><p style="font-weight:600;max-width:420px">o valor pago no frete volta como desconto na sua próxima compra</p></div>' + conteudo
        if slug == 'atacado':
            conteudo += f'<div style="margin-top:34px;display:flex;gap:10px;flex-wrap:wrap"><a class="btn btn-verde" href="{{{{R}}}}{ATACADO_SITE}">Ir para o site Atacado &amp; Indústria</a><a class="btn btn-wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">Pedir orçamento no WhatsApp</a></div>'
        if slug == 'propriedades-dos-produtos':
            conteudo = '<p class="aviso-uso" style="margin-bottom:24px">Texto da página original da loja, reproduzido como está. Sugestão: revisar com a Gran Oils termos como "regeneração celular", "antibacteriana" e "anti-inflamatório" antes de publicar.</p>' + conteudo
        corpo = topo(olho, h1, '', [('Home', 'index.html'), (pg[slug]['titulo'] if slug != 'mapa' else 'Onde encontrar', None)])
        corpo += f'<section class="claro secao"><div class="wrap inst">{menu}<div>{conteudo}</div></div></section>'
        js = ()
        if slug == 'mapa':
            corpo = corpo.replace('</section>', '</section><link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">', 1)
            js = ('https://unpkg.com/leaflet@1.9.4/dist/leaflet.js', 'mapa.js')
        ativo = slug + '.html' if any(slug + '.html' == n[0] for n in NAV) else None
        pagina(slug + '.html', pg[slug]['titulo'] if slug != 'mapa' else 'Onde encontrar', re.sub('<[^>]+>', '', h1), corpo, ativo=ativo, js=js)

def pg_utilitarias():
    corpo = topo('Busca', '<span id="busca-titulo">O que você procura?</span>', '', [('Home', 'index.html'), ('Busca', None)],
                 '<form action="busca.html" class="busca" style="max-width:560px;margin:20px 0 0"><input name="q" type="search" placeholder="Ex.: argan, alecrim, 30ml, essencial" aria-label="Buscar"><button type="submit" aria-label="Buscar">' + ICONES['busca'] + '</button></form>')
    corpo += '<section class="claro secao"><div class="wrap"><div class="grade" id="resultado-busca"></div></div></section>'
    pagina('busca.html', 'Busca', 'Busca de produtos', corpo)
    corpo = topo('Minha sacola', 'Sua <em>sacola.</em>', 'Amostra: a sacola fica guardada só neste navegador. Na loja real, é o carrinho da Tray.', [('Home', 'index.html'), ('Carrinho', None)])
    corpo += '''<section class="claro secao"><div class="wrap sacola-pg" id="carrinho"><div id="c-itens"></div>
<aside class="resumo"><h2 style="color:var(--verde);font-size:20px;margin-bottom:10px">Resumo</h2><div class="linha-r"><span>Subtotal</span><b id="c-sub">R$ 0,00</b></div><div class="linha-r"><span>No Pix</span><b id="c-pix">R$ 0,00</b></div>
<p style="font-size:14px;color:var(--suave);margin-top:8px" id="c-frete"></p><div class="barra-frete"><i id="c-barra"></i></div>
<form class="frete" style="border:0;padding:0;margin-top:14px"><form></form></form>
<div class="frete" style="margin-top:6px"><form><input name="cep" inputmode="numeric" placeholder="CEP para calcular o frete" aria-label="CEP"><button class="btn btn-linha" type="submit">OK</button></form><p class="res"></p></div>
<div class="linha-r total"><span>Total</span><span id="c-total">R$ 0,00</span></div><a class="btn btn-verde" href="{{R}}checkout-amostra.html">Finalizar compra</a><a class="btn btn-linha" href="{{R}}oleos-vegetais.html">Continuar comprando</a></aside></div></section>'''
    corpo = corpo.replace('<form class="frete" style="border:0;padding:0;margin-top:14px"><form></form></form>\n', '')
    pagina('carrinho.html', 'Carrinho', 'Carrinho de compras', corpo)
    corpo = topo('Checkout', 'Aqui entra o <em>checkout da Tray.</em>', '', [('Home', 'index.html'), ('Carrinho', 'carrinho.html'), ('Checkout', None)])
    corpo += f'''<section class="claro secao"><div class="wrap simula"><div class="ic">{ICONES['escudo']}</div><h2 style="color:var(--verde);font-size:clamp(26px,3vw,38px);line-height:1.15">Amostra: no site real, este botão leva ao checkout seguro da Tray.</h2>
<p class="lead" style="margin:14px auto 0">O checkout é da plataforma e não muda com o layout: identificação, entrega e pagamento continuam iguais aos de hoje, com Pix, cartão em até 6x e boleto.</p>
<div class="passos-ck"><div><b>1. Identificação</b><span>E-mail, CPF e dados do cliente (Tray).</span></div><div><b>2. Entrega</b><span>CEP, Correios ou transportadora, frete grátis acima de R$ 299 para SP.</span></div><div><b>3. Pagamento</b><span>Pix com desconto, cartão em até 6x (parcela mínima R$ 20) ou boleto.</span></div></div>
<div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap"><a class="btn btn-verde" href="{{{{R}}}}carrinho.html">← Voltar à sacola</a><a class="btn btn-linha" href="{{{{R}}}}index.html">Ir para a página inicial</a></div></div></section>'''
    pagina('checkout-amostra.html', 'Checkout (amostra)', 'Simulação do checkout', corpo)
    corpo = topo('Minha conta', 'Área do <em>cliente.</em>', '', [('Home', 'index.html'), ('Minha conta', None)])
    corpo += f'''<section class="claro secao"><div class="wrap simula"><div class="ic">{ICONES['conta']}</div><h2 style="color:var(--verde);font-size:clamp(24px,2.8vw,34px);line-height:1.15">Amostra: login, cadastro e "Meus pedidos" são a central do cliente da Tray.</h2>
<p class="lead" style="margin:14px auto 26px">Na loja real, estes atalhos abrem as páginas nativas da plataforma (Minha conta, Meus pedidos, Cadastre-se, Login). O visual delas segue as cores do tema.</p>
<form class="form-am" data-amostra><label>E-mail<input type="email" placeholder="seu@email.com"></label><button class="btn btn-verde" type="submit">Continuar</button><p class="ok">Amostra: aqui a Tray pede a senha ou o código de acesso.</p></form>
<p style="margin-top:22px"><a class="btn btn-linha" href="{{{{R}}}}rastreio-e-prazo-de-entrega.html">Rastrear um pedido</a></p></div></section>'''
    pagina('conta.html', 'Minha conta', 'Área do cliente', corpo)

def pg_home():
    corpo = open(os.path.join(AQUI, 'modelos/home-corpo.html')).read()
    corpo = corpo.replace('{{DATA}}', DATA)
    corpo = re.sub(r'\{\{S:(\d+)\}\}', lambda m: P[m.group(1)]['slug'], corpo)
    blog = ''.join(f'<a class="post sobe" href="blog/{po["slug"]}.html"><div class="bimg"><img src="img/blog/{po["slug"]}.jpg" alt="" loading="lazy"></div><small>{po["data"]}</small><h3>{esc(po["titulo"])}</h3><span>Ler post {ICONES["seta"]}</span></a>' for po in POSTS[:3])
    corpo = corpo.replace('{{BLOG}}', blog)
    destaques = [('novos-oleos-pele-e-cabelo', 'Linha 30 ml e 200 ml', 'img/hero-abacate.png'), ('novos-oleos-faciais', 'Day Glow e Night Glow', 'img/hero-night.png'),
                 ('oleos-essenciais', 'Aromaterapia, 10 ml', 'img/hero-lavanda.png'), ('oleos-vegetais', '60 ml, 250 ml e 1 litro', 'img/hero-amendoas.png')]
    cats = ''.join(f'<a class="cat sobe" href="{s}.html"><img src="{i}" alt="" loading="lazy"><small>{len(CATS[s]["produtos"])} produtos</small><strong>{esc(CATS[s]["nome"])}</strong><span>{t}</span></a>' for s, t, i in destaques)
    banner = IM['conteudo']['https://images.tcdn.com.br/img/img_prod/1121075/6ae4bccdb9f6b_BANNER_BLACK_FRIDAY_DESKTOP.jpg']
    camp = f'''<section class="campanha"><div class="wrap"><a href="ofertas.html" aria-label="Black Friday: ver ofertas"><img src="{banner}" alt="Black Friday Gran Oils" width="1599" height="516"></a><p class="nota" style="margin-top:10px">Banner atual da página inicial da loja.</p></div></section>
<section class="cats"><div class="wrap"><div class="sobe" style="display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap"><div><span class="olho">Compre por categoria</span><h2 class="titulo" style="margin-top:14px">Escolha a sua <em>linha.</em></h2></div><a class="btn btn-fio" href="encontre-seu-oleo.html">Encontre seu óleo</a></div><div class="cats-grade">{cats}</div></div></section>'''
    corpo = corpo.replace('{{CAMPANHA}}', camp)
    corpo = corpo.replace('<a class="btn btn-ouro" href="#quiz">Encontre seu óleo', '<a class="btn btn-ouro" href="#quiz">Encontre seu óleo')
    abertura = '<div class="abertura" aria-hidden="true"><svg viewBox="0 0 70 96"><path class="gota-f" d="M35 2C35 2 4 42 4 62a31 31 0 0 0 62 0C66 42 35 2 35 2z"/></svg></div>\n'
    pagina('index.html', 'Óleos vegetais e essenciais naturais', 'Óleos vegetais 100% naturais, prensados a frio, e óleos essenciais para pele e cabelo.', abertura + corpo, ativo='index.html', css=('home.css',),
           js=('https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js', 'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js', 'home.js'), classe='home')

if __name__ == '__main__':
    gera_dados_js()
    pg_home(); pg_categorias(); pg_aplicacoes(); pg_encontre(); pg_produtos(); pg_blog(); pg_institucionais(); pg_utilitarias()
    open(os.path.join(AQUI, 'paginas-geradas.txt'), 'w').write('\n'.join(GERADAS) + '\n')
    print(len(GERADAS), 'páginas geradas')

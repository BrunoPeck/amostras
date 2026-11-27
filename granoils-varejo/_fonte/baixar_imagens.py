"""Baixa as fotos da loja (produtos, blog, conteúdo) e reduz com o sips do macOS.
Uso: python3 _fonte/baixar_imagens.py   (pula o que já existe)"""
import json, os, re, subprocess, urllib.request, hashlib
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
D = json.load(open(os.path.join(AQUI, 'dados.json')))
UA = {'User-Agent': 'Mozilla/5.0 (amostra de layout)'}
def baixa(url, destino, largura):
    if os.path.exists(destino): return True
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tmp = destino + '.orig'
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r, open(tmp, 'wb') as f: f.write(r.read())
        subprocess.run(['sips', '-Z', str(largura), '-s', 'format', 'jpeg', '-s', 'formatOptions', '70', tmp, '--out', destino], check=True, capture_output=True)
        return True
    except Exception as e:
        print('falhou', url, e); return False
    finally:
        if os.path.exists(tmp): os.remove(tmp)
mapa = {}
for p in D['produtos'].values():
    for i, u in enumerate(p['imagens_orig'][:3]):
        dst = f"img/produtos/{p['slug']}-{i+1}.jpg"
        if baixa(u, os.path.join(RAIZ, dst), 640): mapa.setdefault(p['id'], []).append(dst)
for p in D['posts']:
    dst = f"img/blog/{p['slug']}.jpg"
    baixa(p['img'], os.path.join(RAIZ, dst), 760)
# imagens dentro de páginas e posts
urls = set()
for t in [x['html'] for x in D['paginas'].values()] + [p['corpo_html'] for p in D['posts']]:
    urls.update(re.findall(r'<img[^>]+src="(https?://[^"]+)"', t))
urls.add('https://images.tcdn.com.br/img/img_prod/1121075/6ae4bccdb9f6b_BANNER_BLACK_FRIDAY_DESKTOP.jpg')
conteudo = {}
for u in sorted(urls):
    if 'enviar.gif' in u or 'loading' in u or 'gstatic' in u or 'logo_depoimento' in u: continue
    dst = 'img/conteudo/' + hashlib.md5(u.encode()).hexdigest()[:10] + '.jpg'
    if baixa(u, os.path.join(RAIZ, dst), 1600 if 'BANNER' in u else 1000): conteudo[u] = dst
json.dump(dict(produtos=mapa, conteudo=conteudo), open(os.path.join(AQUI, 'imagens.json'), 'w'), indent=1)
print(sum(len(v) for v in mapa.values()), 'fotos de produto;', len(conteudo), 'imagens de conteúdo')

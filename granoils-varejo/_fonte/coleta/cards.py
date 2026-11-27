import re,html,json,sys
def clean(x): return ' '.join(html.unescape(re.sub(r'<[^>]+>',' ',x)).split())
def cards(s):
    out=[]
    parts=re.split(r'<div\s+class="product\s',s)[1:]
    for p in parts:
        p=p[:p.find('g.actions')] if 'g.actions' in p else p[:8000]
        d={}
        m=re.search(r'class="product__link"\s+href="([^"]+)"\s*>(.*?)</a>',p,re.S)
        if not m: continue
        d['url']=m.group(1); d['nome']=clean(m.group(2))
        m=re.search(r'data-original="([^"]+)"',p); d['img']=m.group(1) if m else ''
        m=re.search(r'product__label--sale[^>]*>(.*?)<span',p,re.S); d['selo']=clean(m.group(1)) if m else ''
        d['a_partir']= 'A partir de' in p
        m=re.search(r'product__price--old.*?content="([\d.]+)"',p,re.S) or re.search(r'De:.*?R\$\s*([\d.,]+)',clean(p))
        d['de']=m.group(1) if m else ''
        m=re.search(r'product__price--special.*?content="([\d.]+)"',p,re.S) or re.search(r'product__price[^-"]*".*?content="([\d.]+)"',p,re.S)
        d['por']=m.group(1) if m else ''
        m=re.search(r"preco-avista precoAvista'>(.*?)</span>\s*</span>\s*</span>",p,re.S)
        d['avista']=clean(m.group(1)).replace(' ','') if m else ''
        m=re.search(r"data-variants='([^']*)'",p)
        try: d['var']=[(v['Sku'][0]['value'] if v.get('Sku') else '', v['price']) for v in json.loads(m.group(1))] if m else []
        except Exception: d['var']=[]
        m=re.search(r'Quantidade de avalia[^:]*:\s*</?[^>]*>?\s*(\d+)',p); 
        out.append(d)
    return out
if __name__=='__main__':
    for f in sys.argv[1:]:
        s=open(f).read()
        i=s.find('</header>'); j=s.find('<footer',i)
        c=cards(s[i:j] if j>0 else s[i:])
        print('##',f,len(c), 'paginacao:', sorted(set(re.findall(r'pg=(\d+)',s))))
        for d in c: print(json.dumps(d,ensure_ascii=False))

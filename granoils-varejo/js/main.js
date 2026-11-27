/* =====================================================================
   Gran Oils · amostra varejo — comportamento comum a todas as páginas
   Sacola simulada, compra rápida, menu do celular, página de produto,
   ordenação de categoria, busca, carrinho, quiz "Encontre seu óleo".
   Dados dos produtos: js/dados.js (gerado a partir da loja em 27/11/2026).
   Na Tray: sacola, busca, frete e checkout são nativos da plataforma;
   aqui são só simulação visual (ver _fonte/PORTAR-PARA-TRAY.md).
   ===================================================================== */
(function () {
  'use strict';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var GO = window.GO || { p: {}, apl: [] };
  var R = document.body.getAttribute('data-raiz') || '';
  var brl = function (n) { return 'R$ ' + Number(n).toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.'); };
  var parcelas = function (v) { return Math.max(1, Math.min(6, Math.floor(v / 20))); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var urlProd = function (p) { return R + 'produto/' + p.s + '.html'; };
  var img = function (p, i) { return R + (p.img[i || 0] || p.img[0]); };
  var opcoes = function (p) { return p.v.length ? p.v : [['', p.de, p.por, p.av]]; };

  /* ---------- armazenamento (sacola) com proteção para modo privado ---------- */
  var CH = 'granoils-amostra-sacola';
  function ler() { try { return JSON.parse(localStorage.getItem(CH)) || []; } catch (e) { return memo; } }
  var memo = [];
  function gravar(l) { memo = l; try { localStorage.setItem(CH, JSON.stringify(l)); } catch (e) {} contar(); }
  function contar() { var n = ler().reduce(function (a, i) { return a + i.q; }, 0); $$('.cont-sacola').forEach(function (c) { c.textContent = n; c.classList.remove('pula'); void c.offsetWidth; if (n) c.classList.add('pula'); }); }
  function adicionar(id, vi, q) {
    var l = ler(), k = id + ':' + vi, it = l.filter(function (x) { return x.k === k; })[0];
    if (it) it.q += q; else l.push({ k: k, id: id, vi: vi, q: q });
    gravar(l);
  }
  function itens() {
    return ler().filter(function (i) { return GO.p[i.id]; }).map(function (i) {
      var p = GO.p[i.id], o = opcoes(p)[i.vi] || opcoes(p)[0];
      return { i: i, p: p, tam: o[0], preco: o[2], av: o[3] };
    });
  }
  function subtotal() { return itens().reduce(function (a, x) { return a + x.preco * x.i.q; }, 0); }

  /* ---------- cabeçalho ---------- */
  var cab = $('.cab');
  if (cab) addEventListener('scroll', function () { cab.classList.toggle('solido', scrollY > 30); }, { passive: true });
  var veu = $('#veu'), gav = $('#gaveta'), mov = $('#movel');
  function fechaTudo() { [veu, gav, mov].forEach(function (e) { e && e.classList.remove('on'); }); document.body.style.overflow = ''; }
  function abre(el) { el.classList.add('on'); veu.classList.add('on'); document.body.style.overflow = 'hidden'; }
  if (veu) veu.addEventListener('click', fechaTudo);
  addEventListener('keydown', function (e) { if (e.key === 'Escape') fechaTudo(); });
  $$('[data-abre-menu]').forEach(function (b) { b.addEventListener('click', function () { abre(mov); }); });
  $$('[data-fecha]').forEach(function (b) { b.addEventListener('click', fechaTudo); });

  /* ---------- gaveta: sacola ---------- */
  function mostraSacola() {
    if (!gav) return;
    var l = itens(), st = subtotal(), falta = Math.max(0, 299 - st);
    $('#g-tit').textContent = 'Sua sacola';
    $('#g-miolo').innerHTML = l.length ? l.map(function (x) {
      return '<div class="g-item"><img src="' + img(x.p) + '" alt=""><div><b>' + esc(x.p.n) + '</b><small>' + (x.tam ? x.tam + ' · ' : '') + x.i.q + ' un.</small></div><strong>' + brl(x.preco * x.i.q) + '</strong></div>';
    }).join('') + '<p style="margin-top:16px;font-size:14px;color:var(--suave)">' + (falta ? 'Faltam <b style="color:var(--verde)">' + brl(falta) + '</b> para o frete grátis (Estado de SP).' : 'Você ganhou <b style="color:var(--verde)">frete grátis</b> para o Estado de SP.') + '</p><div class="barra-frete"><i style="width:' + Math.min(100, st / 299 * 100) + '%"></i></div>'
      : '<div class="vazio">Sua sacola está vazia.<br>Adicione produtos e eles aparecerão aqui.</div>';
    $('#g-base').innerHTML = l.length ? '<div style="display:flex;justify-content:space-between;font-weight:700;color:var(--verde)"><span>Subtotal</span><span>' + brl(st) + '</span></div><a class="btn btn-verde" href="' + R + 'checkout-amostra.html">Finalizar compra</a><a class="btn btn-linha" href="' + R + 'carrinho.html">Ver sacola completa</a><small>Amostra: na loja real, a sacola e o checkout são os da Tray.</small>'
      : '<a class="btn btn-verde" href="' + R + 'oleos-vegetais.html">Ver óleos vegetais</a>';
    abre(gav);
  }
  $$('[data-sacola]').forEach(function (b) { b.addEventListener('click', function (e) { e.preventDefault(); mostraSacola(); }); });

  /* gota voando até a sacola */
  function voa(de, fim) {
    var alvo = $$('.cont-sacola').filter(function (c) { return c.offsetParent; })[0];
    if (!alvo || !de.getBoundingClientRect || matchMedia('(prefers-reduced-motion:reduce)').matches) { fim && fim(); return; }
    var a = de.getBoundingClientRect(), b = alvo.getBoundingClientRect(), g = document.createElement('i');
    g.className = 'voa'; document.body.appendChild(g);
    var x0 = a.left + a.width / 2, y0 = a.top, x1 = b.left + b.width / 2, y1 = b.top + b.height / 2;
    var an = g.animate([{ transform: 'translate(' + x0 + 'px,' + y0 + 'px)' }, { transform: 'translate(' + (x0 + x1) / 2 + 'px,' + (Math.min(y0, y1) - 140) + 'px) scale(1.4)' }, { transform: 'translate(' + x1 + 'px,' + y1 + 'px) scale(.5)' }], { duration: 800, easing: 'cubic-bezier(.5,0,.3,1)' });
    an.onfinish = function () { g.remove(); fim && fim(); };
  }

  /* ---------- botões de tamanho (compra rápida e produto) ---------- */
  function botoesTam(p, sel) {
    if (!p.v.length) return '';
    return '<div class="tams" role="group" aria-label="Tamanho">' + p.v.map(function (o, i) {
      return '<button type="button" data-vi="' + i + '" aria-pressed="' + (i === sel) + '">' + esc(o[0]) + '<small>' + brl(o[2]) + '</small></button>';
    }).join('') + '</div>';
  }

  /* ---------- gaveta: compra rápida ---------- */
  function compraRapida(id) {
    var p = GO.p[id]; if (!p || !gav) return;
    var vi = 0;
    $('#g-tit').textContent = 'Compra rápida';
    function precoHtml() {
      var o = opcoes(p)[vi], n = parcelas(o[2]);
      return (o[1] > o[2] ? '<s>' + brl(o[1]) + '</s> ' : '') + '<strong>' + brl(o[2]) + '</strong><small>' + (o[3] ? brl(o[3]) + ' à vista no Pix' : '') + (n > 1 ? ' · ou ' + n + 'x de ' + brl(o[2] / n) + ' sem juros' : '') + '</small><small>Preço da loja em 27/11/2026</small>';
    }
    $('#g-miolo').innerHTML = '<div class="foto"><img src="' + img(p) + '" alt="' + esc(p.n) + '"></div><h3>' + esc(p.n) + '</h3>' + botoesTam(p, 0) + '<div class="g-pr" id="g-pr">' + precoHtml() + '</div>';
    $('#g-base').innerHTML = '<button class="btn btn-verde" id="g-add" type="button">Adicionar à sacola</button><a class="btn btn-linha" href="' + urlProd(p) + '">Ver detalhes do produto</a><small>Amostra: na loja real, o carrinho é o da Tray.</small>';
    zoom($('.foto', gav));
    $$('.tams button', gav).forEach(function (b) { b.addEventListener('click', function () { vi = +b.getAttribute('data-vi'); $$('.tams button', gav).forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); $('#g-pr').innerHTML = precoHtml(); }); });
    $('#g-add').addEventListener('click', function (e) { adicionar(id, vi, 1); voa(e.currentTarget, function () { mostraSacola(); }); });
    abre(gav);
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.rapido[data-id]');
    if (b) { e.preventDefault(); compraRapida(b.getAttribute('data-id')); }
  });

  function zoom(z) {
    if (!z) return;
    z.addEventListener('mousemove', function (e) { var r = z.getBoundingClientRect(); z.style.setProperty('--zx', (e.clientX - r.left) / r.width * 100 + '%'); z.style.setProperty('--zy', (e.clientY - r.top) / r.height * 100 + '%'); });
  }

  /* ---------- página de produto ---------- */
  var pg = $('[data-produto]');
  if (pg) {
    var p = GO.p[pg.getAttribute('data-produto')], vi = 0, foto = $('#foto-principal');
    zoom($('.foto', pg));
    $$('.miniaturas button', pg).forEach(function (b) {
      b.addEventListener('click', function () { foto.src = b.getAttribute('data-src'); $$('.miniaturas button', pg).forEach(function (x) { x.removeAttribute('aria-current'); }); b.setAttribute('aria-current', 'true'); });
    });
    var atualiza = function () {
      var o = opcoes(p)[vi], n = parcelas(o[2]);
      $('#pp-de').textContent = o[1] > o[2] ? 'De ' + brl(o[1]) : '';
      $('#pp-por').innerHTML = brl(o[2]) + (o[0] ? ' <small>· ' + esc(o[0]) + '</small>' : '');
      $('#pp-pix').innerHTML = o[3] ? '<b>' + brl(o[3]) + '</b> à vista no Pix' : '';
      $('#pp-parc').textContent = n > 1 ? 'ou ' + n + 'x de ' + brl(o[2] / n) + ' sem juros no cartão' : 'parcelamento em até 6x com parcela mínima de R$ 20,00';
      $('#pp-eco').textContent = o[1] > o[2] ? 'Economize ' + brl(o[1] - o[2]) + ' (' + Math.round((1 - o[2] / o[1]) * 100) + '% off)' : '';
      $('#pp-eco').hidden = !(o[1] > o[2]);
    };
    $$('.tams button', pg).forEach(function (b) { b.addEventListener('click', function () { vi = +b.getAttribute('data-vi'); $$('.tams button', pg).forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); atualiza(); }); });
    var q = $('#qtd');
    $$('[data-q]', pg).forEach(function (b) { b.addEventListener('click', function () { q.value = Math.max(1, (+q.value || 1) + (+b.getAttribute('data-q'))); }); });
    $('#bt-comprar').addEventListener('click', function (e) { adicionar(p.id, vi, Math.max(1, +q.value || 1)); voa(e.currentTarget, mostraSacola); });
    $('#bt-agora').addEventListener('click', function () { adicionar(p.id, vi, Math.max(1, +q.value || 1)); location.href = R + 'carrinho.html'; });
    atualiza();
  }
  /* abas (descrição / pagamento / avaliações) */
  $$('.abas').forEach(function (ab) {
    var tabs = $$('[role=tab]', ab);
    tabs.forEach(function (t) { t.addEventListener('click', function () { tabs.forEach(function (x) { x.setAttribute('aria-selected', x === t); $('#' + x.getAttribute('aria-controls')).hidden = x !== t; }); }); });
  });
  /* simulador de frete (visual) */
  $$('.frete form').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var cep = (f.cep.value || '').replace(/\D/g, '');
      $('.res', f.parentNode).textContent = cep.length === 8 ? 'Amostra: na loja real, a Tray calcula aqui as opções de Correios e transportadora para o CEP ' + cep.slice(0, 5) + '-' + cep.slice(5) + '. Frete grátis acima de R$ 299 para o Estado de SP.' : 'Digite um CEP com 8 números.';
    });
  });

  /* ---------- categoria: ordenar ---------- */
  var ord = $('#ordenar');
  if (ord) ord.addEventListener('change', function () {
    var g = $('#grade'), cs = $$('.pcard', g), k = ord.value;
    cs.sort(function (a, b) {
      var A = a.dataset, B = b.dataset;
      if (k === 'menor') return A.preco - B.preco;
      if (k === 'maior') return B.preco - A.preco;
      if (k === 'nome') return A.nome.localeCompare(B.nome, 'pt-BR');
      if (k === 'desconto') return B.desc - A.desc;
      return A.ordem - B.ordem;
    }).forEach(function (c) { g.appendChild(c); });
  });

  /* ---------- cards gerados no navegador (busca, quiz) ---------- */
  function card(p) {
    var o = opcoes(p)[0], n = parcelas(o[2]), pct = o[1] > o[2] ? Math.round((1 - o[2] / o[1]) * 100) : 0;
    return '<article class="pcard"><a class="img" href="' + urlProd(p) + '" tabindex="-1"><img src="' + img(p) + '" alt="" loading="lazy"></a>' + (pct ? '<span class="selo">' + (p.v.length ? 'Até ' : '') + '-' + pct + '%</span>' : '') + '<button class="rapido" data-id="' + p.id + '" type="button">Compra rápida</button><div class="corpo"><h3><a href="' + urlProd(p) + '">' + esc(p.n) + '</a></h3><div class="preco">' + (p.v.length ? '<small>A partir de</small>' : (o[1] > o[2] ? '<s>' + brl(o[1]) + '</s>' : '')) + '<strong>' + brl(o[2]) + '</strong>' + (o[3] ? '<em><b>' + brl(o[3]) + '</b> à vista no Pix</em>' : '') + (n > 1 ? '<span class="parc">ou ' + n + 'x de ' + brl(o[2] / n) + '</span>' : '') + '</div></div></article>';
  }
  window.GOcard = card;

  /* ---------- busca ---------- */
  var bres = $('#resultado-busca');
  if (bres) {
    var termo = (new URLSearchParams(location.search).get('q') || '').trim();
    var norm = function (s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); };
    $$('input[name=q]').forEach(function (i) { i.value = termo; });
    var achados = termo ? GO.ordem.map(function (id) { return GO.p[id]; }).filter(function (p) { return norm(p.n + ' ' + p.t).indexOf(norm(termo)) > -1; }) : [];
    $('#busca-titulo').textContent = termo ? achados.length + ' resultado' + (achados.length === 1 ? '' : 's') + ' para "' + termo + '"' : 'O que você procura?';
    bres.innerHTML = achados.length ? achados.map(card).join('') : (termo ? '<div class="vazio" style="grid-column:1/-1">Nenhum produto encontrado. Tente "argan", "alecrim", "30ml" ou "essencial".</div>' : '');
  }

  /* ---------- carrinho (página) ---------- */
  var cp = $('#carrinho');
  function pintaCarrinho() {
    var l = itens(), st = subtotal(), falta = Math.max(0, 299 - st);
    $('#c-itens').innerHTML = l.length ? l.map(function (x, k) {
      return '<div class="item"><img src="' + img(x.p) + '" alt=""><div><h3><a href="' + urlProd(x.p) + '">' + esc(x.p.n) + '</a></h3><small>' + (x.tam ? 'Tamanho ' + x.tam + ' · ' : '') + brl(x.preco) + ' cada</small></div><div class="lado"><div class="qtd-box"><button type="button" data-k="' + k + '" data-d="-1" aria-label="Menos">−</button><input value="' + x.i.q + '" aria-label="Quantidade" readonly><button type="button" data-k="' + k + '" data-d="1" aria-label="Mais">+</button></div><strong style="color:var(--verde)">' + brl(x.preco * x.i.q) + '</strong><button class="rem" type="button" data-rem="' + k + '">Remover</button></div></div>';
    }).join('') : '<div class="vazio">Sua sacola está vazia. <a href="' + R + 'oleos-vegetais.html" style="color:var(--verde);text-decoration:underline">Ver óleos vegetais</a></div>';
    $('#c-sub').textContent = brl(st);
    $('#c-pix').textContent = brl(l.reduce(function (a, x) { return a + (x.av || x.preco) * x.i.q; }, 0));
    $('#c-frete').innerHTML = falta ? 'Faltam <b>' + brl(falta) + '</b> para frete grátis (SP)' : '<b>Frete grátis</b> para o Estado de SP';
    $('#c-barra').style.width = Math.min(100, st / 299 * 100) + '%';
    $('#c-total').textContent = brl(st);
  }
  if (cp) {
    pintaCarrinho();
    cp.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      var l = ler();
      if (b.hasAttribute('data-rem')) { l.splice(+b.getAttribute('data-rem'), 1); gravar(l); pintaCarrinho(); }
      if (b.hasAttribute('data-d')) { var it = l[+b.getAttribute('data-k')]; it.q = Math.max(1, it.q + (+b.getAttribute('data-d'))); gravar(l); pintaCarrinho(); }
    });
  }

  /* ---------- formulários de amostra (contato, depoimento, conta, newsletter, CEP) ---------- */
  $$('form[data-amostra]').forEach(function (f) {
    f.addEventListener('submit', function (e) { e.preventDefault(); var ok = $('.ok', f); if (ok) ok.classList.add('on'); });
  });
  /* rastreio: mesmo destino configurado na loja (site dos Correios) */
  $$('form[data-rastreio]').forEach(function (f) {
    f.addEventListener('submit', function (e) { e.preventDefault(); var c = (f.codigo.value || '').trim(); if (c) window.open('https://www.sitecorreios.com.br/' + encodeURIComponent(c), '_blank', 'noopener'); });
  });

  /* ---------- quiz "Encontre seu óleo" (categorias "por aplicação" da própria loja) ---------- */
  var qt = $('#qt');
  if (qt && GO.apl) {
    var A = {}; GO.apl.forEach(function (a) { A[a.id] = a; });
    var ic = { cab: '<path d="M5 20c0-9 3-15 7-15s7 6 7 15"/><path d="M9 20c0-6 1-10 3-12M15 20c0-6-1-10-3-12"/>', rosto: '<circle cx="12" cy="11" r="7"/><path d="M9 10h.01M15 10h.01M9.5 14c1.5 1 3.5 1 5 0"/>', corpo: '<path d="M12 3c2 0 3 1.5 3 3s-1 3-3 3-3-1.5-3-3 1-3 3-3zM7 21l2-9h6l2 9"/>', aroma: '<path d="M12 21c-4 0-6-3-6-6 0-4 6-12 6-12s6 8 6 12c0 3-2 6-6 6z"/>', gota: '<path d="M12 3s-6 8-6 12a6 6 0 0 0 12 0c0-4-6-12-6-12z"/>' };
    var Q = {
      cab: { t: 'O que seus fios pedem?', o: [['62', 'Crescimento e força', 'raiz e fortalecimento'], ['68', 'Cachos e frizz', 'definição e controle'], ['70', 'Reconstrução', 'fios danificados'], ['60', 'Hidratação e nutrição', 'fios secos e opacos'], ['15', 'Ver todos para o cabelo', 'linha completa']] },
      rosto: { t: 'O que sua pele pede?', o: [['64', 'Antioxidante e anti-idade', 'pele madura'], ['72', 'Calmante e luminosidade', 'pele sensível'], ['66', 'Controle de oleosidade', 'pele mista e oleosa'], ['60', 'Hidratação e nutrição', 'pele seca'], ['17', 'Ver todos para a pele', 'linha completa']] },
      corpo: { t: 'Qual é o seu momento?', o: [['9', 'Massagem', 'óleos carreadores'], ['60', 'Hidratação profunda', 'pele bem seca'], ['17', 'Pós-banho', 'todos para a pele']] },
      aroma: { t: 'Óleos essenciais para aromaterapia', o: [['ess', 'Ver os 6 óleos essenciais', 'alecrim, lavanda, melaleuca e mais']] }
    };
    var passo1 = [['cab', 'Cabelo', 'força, cachos, nutrição'], ['rosto', 'Pele do rosto', 'anti-idade, oleosidade'], ['corpo', 'Corpo', 'massagem e hidratação'], ['aroma', 'Aromaterapia', 'óleos essenciais']];
    var qb = $('#qb'), qn = $('#qn'), qv = $('#qv'), hist = [];
    var troca = function (h) { qt.classList.add('sai'); setTimeout(function () { qt.innerHTML = h; qt.classList.remove('sai'); }, 200); };
    var t1 = function () { hist = []; qb.style.width = '33%'; qn.textContent = '1 de 2'; qv.style.visibility = 'hidden'; troca('<h3>O que você quer cuidar?</h3><div class="opcoes">' + passo1.map(function (o) { return '<button class="op" type="button" data-a="' + o[0] + '"><span class="ic"><svg viewBox="0 0 24 24">' + ic[o[0]] + '</svg></span><span><strong>' + o[1] + '</strong><small>' + o[2] + '</small></span></button>'; }).join('') + '</div>'); };
    var t2 = function (a) { hist = [a]; qb.style.width = '66%'; qn.textContent = '2 de 2'; qv.style.visibility = 'visible'; var q = Q[a]; troca('<h3>' + q.t + '</h3><div class="opcoes">' + q.o.map(function (o) { return '<button class="op" type="button" data-b="' + o[0] + '"><span class="ic"><svg viewBox="0 0 24 24">' + ic.gota + '</svg></span><span><strong>' + o[1] + '</strong><small>' + o[2] + '</small></span></button>'; }).join('') + '</div>'); };
    var t3 = function (cid) {
      qb.style.width = '100%'; qn.textContent = 'Pronto';
      var ids, nome, link;
      if (cid === 'ess') { ids = GO.cat.ess; nome = 'Óleos Essenciais'; link = R + 'oleos-essenciais.html'; }
      else { ids = A[cid].ids; nome = A[cid].nome; link = R + A[cid].slug + '.html'; }
      var ps = ids.slice(0, 4).map(function (i) { return GO.p[i]; });
      troca('<h3>' + esc(nome) + '</h3><div class="resultado">' + ps.map(function (p) { var o = opcoes(p)[0]; return '<div class="res"><img src="' + img(p) + '" alt="" loading="lazy"><div><strong>' + esc(p.n) + '</strong><span class="pr">' + (p.v.length ? 'a partir de ' : '') + brl(o[2]) + '</span><a class="ver" href="' + urlProd(p) + '">Ver produto →</a></div></div>'; }).join('') + '</div><p class="q-aviso">Produtos que a própria loja classifica em "' + esc(nome) + '". Uso cosmético: leia o rótulo e faça o teste de sensibilidade antes do primeiro uso.</p><div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:14px"><a class="btn btn-verde" href="' + link + '">Ver todos (' + ids.length + ')</a><button class="btn btn-linha" type="button" id="q-de-novo">Refazer</button></div>');
    };
    qt.addEventListener('click', function (e) { var a = e.target.closest('[data-a]'), b = e.target.closest('[data-b]'); if (a) t2(a.getAttribute('data-a')); if (b) t3(b.getAttribute('data-b')); if (e.target.id === 'q-de-novo') t1(); });
    qv.addEventListener('click', function () { qn.textContent === 'Pronto' ? t2(hist[0]) : t1(); });
    qt.innerHTML = ''; t1();
  }

  /* ---------- revelação ao rolar ---------- */
  var rv = $$('.rv');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(function (e) { io.observe(e); });
  } else rv.forEach(function (e) { e.classList.add('on'); });

  contar();
})();

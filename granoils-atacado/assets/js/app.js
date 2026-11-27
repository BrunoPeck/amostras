/* =====================================================================
   COMPORTAMENTOS — Gran Oils Atacado (amostra)
   Índice:
     1. Menu do celular + sombra do cabeçalho ao rolar
     2. Aparecer ao rolar (.revela) e contadores (data-conta)
     3. Slider do hero da home
     4. Cards de óleo (vitrine da home, catálogo, relacionados)
     5. Catálogo: busca por nome + filtro por letra
     6. Página de um óleo (produto.html?id=...)
     7. Ômega-3: seletor de concentração, barras, menu de âncoras
     8. Formulários → WhatsApp com a mensagem preenchida
     9. Links [data-wa] com mensagem própria
   Sem bibliotecas externas. Respeita "reduzir movimento".
   ===================================================================== */
(function () {
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var reduz = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* 1. MENU DO CELULAR + CABEÇALHO --------------------------------------- */
  var burguer = $("#burguer");
  if (burguer) {
    burguer.addEventListener("click", function () {
      var aberto = document.body.classList.toggle("menu-aberto");
      burguer.setAttribute("aria-expanded", aberto);
    });
    document.addEventListener("click", function (e) {
      if (document.body.classList.contains("menu-aberto") && !e.target.closest(".menu") && !e.target.closest("#burguer")) {
        document.body.classList.remove("menu-aberto");
        burguer.setAttribute("aria-expanded", false);
      }
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") document.body.classList.remove("menu-aberto"); });
  }
  var cab = $("#cabecalho");
  window.addEventListener("scroll", function () { if (cab) cab.classList.toggle("rolou", window.scrollY > 10); }, {passive:true});

  /* 4. CARDS DE ÓLEO (antes do .revela para que os cards também animem) -- */
  function porId(id) { return GO.oleos.filter(function (o) { return o.id === id; })[0]; }
  function cardOleo(o) {
    return '<article class="prod revela" data-nome="' + o.nome.toLowerCase() + '">' +
      '<a class="foto" href="produto.html?id=' + o.id + '"><img loading="lazy" src="img/oleos/' + o.id + '.jpg" alt="Óleo de ' + o.nome + '" width="640" height="480"></a>' +
      '<div class="info"><small class="de">Óleo de</small><h3><a href="produto.html?id=' + o.id + '">' + o.nome + '</a></h3><small class="en">' + o.en + '</small>' +
      '<div class="acoes-card"><a class="btn btn-ouro" target="_blank" rel="noopener" href="' + GO.wa("Olá! Gostaria de um orçamento de Óleo de " + o.nome + " no atacado.") + '">Solicitar Orçamento</a>' +
      '<a class="ver" href="produto.html?id=' + o.id + '">Ver detalhes →</a></div></div></article>';
  }
  var vitrine = $("#vitrine-home");
  if (vitrine) vitrine.innerHTML = GO.vitrineHome.map(function (id) { return cardOleo(porId(id)); }).join("");

  /* 5. CATÁLOGO ------------------------------------------------------------ */
  var catalogo = $("#catalogo");
  if (catalogo) {
    catalogo.innerHTML = GO.oleos.map(cardOleo).join("");
    var campo = $("#busca-oleo"), info = $("#busca-info"), vazio = $("#vazio"), letraAtiva = "";
    var semAcento = function (t) { return t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); };
    var letras = $("#letras");
    var iniciais = [];
    GO.oleos.forEach(function (o) { var l = semAcento(o.nome)[0].toUpperCase(); if (iniciais.indexOf(l) < 0) iniciais.push(l); });
    letras.innerHTML = '<button class="ativo" data-l="">Todos</button>' + iniciais.map(function (l) { return '<button data-l="' + l + '">' + l + "</button>"; }).join("");
    function filtra() {
      var q = semAcento(campo.value.trim()), n = 0;
      $$(".prod", catalogo).forEach(function (card) {
        var nome = semAcento(card.getAttribute("data-nome"));
        var ok = (!q || nome.indexOf(q) > -1) && (!letraAtiva || nome[0].toUpperCase() === letraAtiva);
        card.style.display = ok ? "" : "none";
        if (ok) { n++; card.classList.add("visivel"); }
      });
      info.textContent = n + (n === 1 ? " óleo encontrado" : " óleos vegetais") + (q || letraAtiva ? " no filtro" : " no portfólio");
      vazio.style.display = n ? "none" : "block";
    }
    campo.addEventListener("input", filtra);
    $("#limpar-busca").addEventListener("click", function () { campo.value = ""; letraAtiva = ""; $$("button", letras).forEach(function (b, i) { b.classList.toggle("ativo", i === 0); }); filtra(); campo.focus(); });
    letras.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      letraAtiva = b.getAttribute("data-l");
      $$("button", letras).forEach(function (x) { x.classList.toggle("ativo", x === b); });
      filtra();
    });
    filtra();
  }

  /* 6. PÁGINA DE UM ÓLEO --------------------------------------------------- */
  var pagProd = $("#pagina-produto");
  if (pagProd) {
    var id = new URLSearchParams(location.search).get("id") || "abacate";
    var o = porId(id) || porId("abacate");
    document.title = "Óleo de " + o.nome + " (" + o.en + ") no atacado | Gran Oils Atacado — amostra";
    $$("[data-p-nome]").forEach(function (el) { el.textContent = o.nome; });
    $$("[data-p-en]").forEach(function (el) { el.textContent = o.en; });
    var foto = $("#p-foto"); foto.src = "img/oleos/" + o.id + ".jpg"; foto.alt = "Óleo de " + o.nome;
    $$("[data-p-wa]").forEach(function (a) { a.href = GO.wa("Olá! Gostaria de um orçamento de Óleo de " + o.nome + " (" + o.en + ") no atacado."); });
    var campoOleo = $("#form-orc [name=oleos]"); if (campoOleo) campoOleo.value = "Óleo de " + o.nome;
    /* relacionados: os 4 seguintes na lista */
    var i = GO.oleos.indexOf(o), rel = [];
    for (var k = 1; rel.length < 4; k++) rel.push(GO.oleos[(i + k) % GO.oleos.length]);
    $("#relacionados").innerHTML = rel.map(cardOleo).join("");
  }

  /* 2. APARECER AO ROLAR + CONTADORES ------------------------------------- */
  function contar(el) {
    var alvo = parseFloat(el.getAttribute("data-conta")), pre = el.getAttribute("data-pre") || "", suf = el.getAttribute("data-suf") || "";
    if (reduz) { el.textContent = pre + alvo + suf; return; }
    var t0 = null, dur = 1400;
    function passo(t) { if (!t0) t0 = t; var p = Math.min((t - t0) / dur, 1); el.textContent = pre + Math.round(alvo * (1 - Math.pow(1 - p, 3))) + suf; if (p < 1) requestAnimationFrame(passo); }
    requestAnimationFrame(passo);
  }
  if ("IntersectionObserver" in window && !reduz) {
    var io = new IntersectionObserver(function (ents) {
      ents.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add("visivel");
        if (e.target.hasAttribute("data-conta")) contar(e.target);
        $$(".enche", e.target).forEach(function (b) { b.style.width = b.getAttribute("data-w"); });
        io.unobserve(e.target);
      });
    }, {threshold:.12, rootMargin:"0px 0px -40px 0px"});
    $$(".revela,[data-conta],.barras").forEach(function (el) { io.observe(el); });
  } else {
    $$(".revela").forEach(function (el) { el.classList.add("visivel"); });
    $$("[data-conta]").forEach(contar);
    $$(".enche").forEach(function (b) { b.style.width = b.getAttribute("data-w"); });
  }

  /* 3. SLIDER DO HERO ------------------------------------------------------ */
  var hero = $("#hero");
  if (hero) {
    var slides = $$(".hero-slide", hero), textos = $$(".hero-texto", hero), pontos = $("#pontos"), atual = 0, timer;
    pontos.innerHTML = slides.map(function (_, i) { return '<button aria-label="Slide ' + (i + 1) + '"' + (i ? "" : ' class="ativo"') + "></button>"; }).join("");
    function vai(n) {
      atual = (n + slides.length) % slides.length;
      slides.forEach(function (s, i) { s.classList.toggle("ativo", i === atual); });
      textos.forEach(function (s, i) { s.classList.toggle("ativo", i === atual); });
      $$("button", pontos).forEach(function (b, i) { b.classList.toggle("ativo", i === atual); });
    }
    function roda() { clearInterval(timer); if (!reduz) timer = setInterval(function () { vai(atual + 1); }, 6500); }
    pontos.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; vai($$("button", pontos).indexOf(b)); roda(); });
    roda();
  }

  /* 7. ÔMEGA-3 ------------------------------------------------------------- */
  /* 7a. seletor de concentração (home e página) */
  $$("[data-seletor-omega]").forEach(function (box) {
    var info = $("[data-omega-info]", box.parentNode) || $("[data-omega-info]");
    var cta = $$("[data-omega-cta]");
    box.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      $$("button", box).forEach(function (x) { x.classList.toggle("ativo", x === b); });
      var t = b.getAttribute("data-tipo"), p = t.split("/");
      if (info) info.innerHTML = "<b>Ômega " + t + "</b> · aproximadamente <b>" + p[0] + "% de EPA</b> e <b>" + p[1] + "% de DHA</b>." +
        (t === GO.omega.comFicha ? ' <a href="#especificacoes" style="text-decoration:underline">Ver especificação técnica</a>' : " Especificações completas com a equipe comercial.");
      cta.forEach(function (a) { a.href = GO.wa("Olá! Gostaria de uma cotação de Óleo de Peixe Ômega-3 " + t + " (EPA/DHA) para a minha empresa."); });
      var sel = $("#form-omega [name=tipo]"); if (sel) sel.value = t;
    });
  });
  /* 7b. menu de âncoras com item ativo */
  var anc = $(".omega-ancoras");
  if (anc && "IntersectionObserver" in window) {
    var links = $$("a[href^='#']", anc);
    var io2 = new IntersectionObserver(function (ents) {
      ents.forEach(function (e) {
        if (!e.isIntersecting) return;
        links.forEach(function (l) {
          var on = l.getAttribute("href") === "#" + e.target.id;
          l.classList.toggle("ativo", on);
          if (on) l.parentNode.scrollTo({left: l.offsetLeft - 16, behavior: reduz ? "auto" : "smooth"}); /* celular: mostra o item ativo */
        });
      });
    }, {rootMargin:"-45% 0px -50% 0px"});
    links.forEach(function (l) { var s = $(l.getAttribute("href")); if (s) io2.observe(s); });
  }

  /* 8. FORMULÁRIOS → WHATSAPP --------------------------------------------- */
  /* Amostra: cada campo vira uma linha da mensagem. No site real, ligar ao
     formulário do WordPress e disparar a conversão (ver notas de porte). */
  $$("form[data-wa-form]").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var linhas = [f.getAttribute("data-wa-form")];
      $$("input,select,textarea", f).forEach(function (c) {
        if (!c.name || !c.value.trim()) return;
        var rot = c.closest("label") ? c.closest("label").firstChild.textContent.trim() : c.name;
        linhas.push(rot + ": " + c.value.trim());
      });
      window.open(GO.wa(linhas.join("\n")), "_blank", "noopener");
    });
  });

  /* 9. LINKS COM MENSAGEM PRÓPRIA ----------------------------------------- */
  $$("[data-wa]").forEach(function (a) {
    a.href = GO.wa(a.getAttribute("data-wa") || undefined);
    a.target = "_blank"; a.rel = "noopener";
  });
})();

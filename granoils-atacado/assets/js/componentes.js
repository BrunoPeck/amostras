/* =====================================================================
   COMPONENTES REUTILIZÁVEIS — faixa de amostra, topo, cabeçalho,
   rodapé e WhatsApp flutuante.
   A faixa "Amostra de layout" fica fixa no HTML de cada página
   (aparece mesmo sem JavaScript). Cada página tem os marcadores:
     <div data-componente="cabecalho"></div>
     <div data-componente="rodape"></div>
   e o <body data-pagina="..."> para marcar o item ativo do menu.
   Ao virar tema WordPress: cabecalho() = header.php, rodape() = footer.php
   (o menu vira wp_nav_menu com os mesmos itens).
   ===================================================================== */
(function () {
  var C = GO.contato;

  /* Ícones SVG usados no cabeçalho/rodapé */
  var ICO = {
    insta: '<svg viewBox="0 0 24 24"><path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zM17.3 5.5a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4zM12 2.2c-2.7 0-3 0-4 .1-3.6.2-5.4 2-5.6 5.6-.1 1-.1 1.4-.1 4.1s0 3 .1 4c.2 3.6 2 5.4 5.6 5.6 1 .1 1.4.1 4 .1s3 0 4.1-.1c3.6-.2 5.4-2 5.6-5.6.1-1 .1-1.4.1-4s0-3.1-.1-4.1c-.2-3.6-2-5.4-5.6-5.6-1-.1-1.4-.1-4.1-.1zm0 1.8c2.6 0 2.9 0 4 .1 2.6.1 3.8 1.4 3.9 3.9.1 1 .1 1.3.1 4s0 2.9-.1 4c-.1 2.5-1.3 3.7-3.9 3.9-1 .1-1.4.1-4 .1s-2.9 0-4-.1c-2.6-.1-3.8-1.4-3.9-3.9-.1-1-.1-1.3-.1-4s0-2.9.1-4C4.2 5.4 5.4 4.2 8 4.1c1-.1 1.4-.1 4-.1z"/></svg>',
    face: '<svg viewBox="0 0 24 24"><path d="M14 8.5V6.6c0-.8.2-1.3 1.4-1.3H17V2.2c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.4-4 4.1v2.3H8v3.4h2.6v8.6H14v-8.6h2.6l.4-3.4z"/></svg>',
    linkedin: '<svg viewBox="0 0 24 24"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4v11H3zm7 0h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6v5.4h-4v-4.8c0-1.2 0-2.6-1.6-2.6s-1.9 1.2-1.9 2.5v4.9h-4z"/></svg>',
    wa: '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2s.2-1.1.1-1.2l-.4-.3z"/></svg>',
    externo: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>'
  };
  GO.ICO = ICO;

  /* Menu principal — MESMOS itens e ordem do site atual */
  var MENU = [
    {id:"home", rotulo:"Home", href:"index.html"},
    {id:"sobre", rotulo:"Um pouco sobre nós", href:"sobre-a-gran-oils.html"},
    {id:"produtos", rotulo:"Óleos Vegetais", href:"produtos.html"},
    {id:"omega", rotulo:"Óleos de Peixe", href:"oleos-de-peixe-omega-3.html", classe:"destaque-omega", selo:"Ômega-3"},
    {id:"racao", rotulo:"Ingredientes para Ração Animal", href:"ingredientes-para-racao-animal.html"},
    {id:"eco", rotulo:"Ecossustentabilidade", href:"ecossustentabilidade.html"},
    {id:"contato", rotulo:"Contato", href:"entre-em-contato.html"},
    {id:"varejo", rotulo:"Varejo", href:C.varejo, externo:true}
  ];
  GO.MENU = MENU;

  function itemMenu(m, atual) {
    var cls = [m.classe || "", m.id === atual ? "ativo" : "", m.externo ? "externo" : ""].join(" ").trim();
    return '<a href="' + m.href + '"' + (cls ? ' class="' + cls + '"' : "") +
      (m.externo ? ' target="_blank" rel="noopener"' : "") +
      (m.id === atual ? ' aria-current="page"' : "") + ">" + m.rotulo +
      (m.selo ? ' <span class="selo-novo">' + m.selo + "</span>" : "") +
      (m.externo ? " " + ICO.externo : "") + "</a>";
  }

  function cabecalho(atual) {
    return '' +
      '<div class="topo"><div class="wrap">' +
        '<span>Atendimento <b>segunda a sexta, 9h às 18h</b> · WhatsApp <a href="' + GO.wa() + '" target="_blank" rel="noopener"><b>' + C.telefone + '</b></a></span>' +
        '<span class="so-desk redes">Procurando para uso pessoal? <a href="' + C.varejo + '" target="_blank" rel="noopener" style="text-decoration:underline">Loja varejo</a>' +
          ' <a href="' + C.instagram + '" target="_blank" rel="noopener" aria-label="Instagram">' + ICO.insta + '</a>' +
          '<a href="' + C.facebook + '" target="_blank" rel="noopener" aria-label="Facebook">' + ICO.face + '</a>' +
          '<a href="' + C.linkedin + '" target="_blank" rel="noopener" aria-label="LinkedIn">' + ICO.linkedin + '</a></span>' +
      '</div></div>' +
      '<header class="cabecalho" id="cabecalho"><div class="wrap nav">' +
        '<a class="logo" href="index.html"><img src="img/logo-granoils.png" alt="Gran Oils — Natureza que transforma" width="156" height="50"></a>' +
        '<nav class="menu" id="menu" aria-label="Menu principal">' + MENU.map(function (m) { return itemMenu(m, atual); }).join("") + '</nav>' +
        '<a class="btn btn-ouro btn-cab" href="entre-em-contato.html#formulario">Solicitar orçamento</a>' +
        '<button class="burguer" id="burguer" aria-label="Abrir menu" aria-expanded="false" aria-controls="menu"><span></span></button>' +
      '</div></header>';
  }

  function rodape() {
    var nav = MENU.map(function (m) {
      return '<li><a href="' + m.href + '"' + (m.externo ? ' target="_blank" rel="noopener"' : "") + ">" + m.rotulo + "</a></li>";
    }).join("");
    return '' +
      '<footer class="rodape"><div class="wrap colunas">' +
        '<div><div class="logo-rod"><img src="img/logo-granoils.png" alt="Gran Oils" width="130" height="42"></div>' +
          '<p><b style="color:#fff">Soluções personalizadas para cada cliente.</b><br>Somos uma empresa brasileira especializada em óleos vegetais 100% naturais que são extraídos por prensagem a frio.</p>' +
          '<div class="redes"><a href="' + C.instagram + '" target="_blank" rel="noopener" aria-label="Instagram">' + ICO.insta + '</a>' +
          '<a href="' + C.facebook + '" target="_blank" rel="noopener" aria-label="Facebook">' + ICO.face + '</a>' +
          '<a href="' + C.linkedin + '" target="_blank" rel="noopener" aria-label="LinkedIn">' + ICO.linkedin + '</a></div></div>' +
        '<div><h4>Navegue</h4><ul>' + nav + '</ul></div>' +
        '<div><h4>Linhas</h4><ul><li><a href="produtos.html">Óleos vegetais prensados a frio</a></li><li><a href="oleos-de-peixe-omega-3.html">Óleos de peixe Ômega-3</a></li><li><a href="ingredientes-para-racao-animal.html">Óleos e farinhas de peixe para ração</a></li><li><a href="produtos.html#envases">Bombonas e tambores</a></li></ul></div>' +
        '<div><h4>Contato</h4><ul>' +
          '<li><a href="' + GO.wa() + '" target="_blank" rel="noopener">' + C.telefone + '</a></li>' +
          '<li><a href="mailto:' + C.email + '">' + C.email + '</a></li>' +
          '<li>' + C.endereco + '<br>' + C.cidade + '</li>' +
          '<li>' + C.horario + '</li></ul></div>' +
      '</div>' +
      '<div class="copy">© 2026 Gran Oils Atacado · ' + C.razaoSocial + ' · CNPJ ' + C.cnpj + ' · Todos os direitos reservados</div></footer>' +
      '<a class="wa-flut" href="' + GO.wa() + '" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">' + ICO.wa + '</a>';
  }

  /* Injeta os componentes nos marcadores da página */
  var atual = document.body.getAttribute("data-pagina") || "";
  document.querySelectorAll('[data-componente="cabecalho"]').forEach(function (el) { el.outerHTML = cabecalho(atual); });
  document.querySelectorAll('[data-componente="rodape"]').forEach(function (el) { el.outerHTML = rodape(); });
})();

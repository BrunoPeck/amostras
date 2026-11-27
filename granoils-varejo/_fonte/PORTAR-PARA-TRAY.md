# Gran Oils varejo: como esta amostra vira tema da Tray

Amostra estática gerada a partir da loja real (granoils.com.br, tema 152, loja 1121075) em 27/11/2026.
Para regerar as páginas: `python3 _fonte/build.py`. Para atualizar fotos: `python3 _fonte/baixar_imagens.py`.
Os dados (produtos, preços, posts, textos) estão em `_fonte/dados.json`. Os scripts de coleta (`_fonte/coleta/`) leem as páginas públicas e a `web_api` pública da loja.

## Como o código está organizado
| Peça | Arquivo | No tema da Tray |
|---|---|---|
| Cores, fontes, botões, cabeçalho, rodapé, cards, produto, blog, institucional | `css/base.css` | CSS do tema (Editor de tema > arquivos `css/`), substitui `theme.min.css` |
| Seções exclusivas da home | `css/home.css`, `js/home.js` | CSS/JS carregados só na `home.html` do tema |
| Sacola, compra rápida, menu do celular, abas, quiz | `js/main.js` | JS do tema; trocar a sacola simulada pela da Tray (ver abaixo) |
| Cabeçalho, rodapé, menu do celular | funções `cabecalho()`, `rodape()`, `menu_movel()` em `_fonte/build.py` | `elements/header.html`, `elements/footer.html` (includes do tema) |
| Card de produto (vitrine) | função `card()` | `elements/snippets/product.html` (laço `{% for product in products %}`) |
| Página de produto | função `pg_produtos()` | `pages/product.html` |
| Categoria / busca | `pg_categorias()`, `busca.html` | `pages/catalog.html` (lista, ordenação e filtros nativos) |
| Blog | `pg_blog()` | `pages/news.html` e `pages/news_item.html` (Notícias da Tray) |
| Institucionais | `pg_institucionais()` | Páginas extras do painel (Conteúdo > Páginas); o HTML do miolo cola direto no editor |
| Catálogo em JS | `js/dados.js` | Não existe no tema: os dados vêm das variáveis Twig da Tray |

## O que entra no editor de tema
- Todo o CSS e as animações (GSAP 3.12.5 + ScrollTrigger via cdnjs, só na home).
- Cabeçalho com menu de rótulos em duas linhas, busca, conta, sacola, barra de avisos.
- Card, página de produto, categoria, blog, rodapé, gaveta lateral.
- Quiz "Encontre seu óleo": usa as categorias "Por aplicação" que já existem na loja (ids 9, 15, 17, 60–72). No tema, montar a lista de produtos pelas URLs dessas categorias ou por uma vitrine Twig.
- Banner da home: hoje é o banner do painel (Black Friday). Continua sendo gerenciado em Banners.

## O que é fixo da plataforma (não muda com o layout)
- Carrinho, cálculo de frete, cupom, checkout (identificação, entrega, pagamento), login, cadastro, "Minha conta" e "Meus pedidos". Na amostra são páginas de simulação (`carrinho.html`, `checkout-amostra.html`, `conta.html`).
- Botões "Adicionar à sacola"/"Comprar": no tema, trocar o `adicionar()` do `main.js` pelo carrinho da Tray (`/loja/cartService.php?...&acao=incluir&IdProd=` ou o componente de compra rápida do tema 152).
- Formulários de contato, depoimento, avaliação de produto e newsletter: são nativos (aqui só mostram aviso).
- Preços, parcelamento e desconto no Pix: vêm da Tray. Regra usada na amostra: até 6x, parcela mínima R$ 20, Pix com o valor "à vista" informado pela loja.

## Pontos de atenção
- Testar no editor de tema em modo de visualização antes de publicar; nada vai ao ar sem o ok do Bruno.
- Manter as URLs atuais da loja (categorias, produtos, posts). A amostra usa nomes de arquivo iguais aos slugs da Tray para facilitar.
- Fontes: Bai Jamjuree (Google Fonts), a mesma do tema atual.
- Tag Manager (GTM-WBGBP88), pixel e conversões ficam como estão no tema atual; não foram copiados para a amostra.
- Retirar a faixa "Amostra de layout", o selo flutuante e o `noindex` quando virar tema.

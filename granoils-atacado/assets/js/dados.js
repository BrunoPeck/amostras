/* =====================================================================
   DADOS DO SITE (fonte única) — Gran Oils Atacado
   Tudo aqui foi tirado de granoils-atacado.com.br (lido em 27/11/2026).
   Ao virar tema, estes dados viram: Configurações do tema (contato)
   e um tipo de conteúdo "Óleo" (catálogo).
   ===================================================================== */
window.GO = window.GO || {};

/* Contato e empresa (rodapé, página Contato, botões de WhatsApp) */
GO.contato = {
  whatsapp: "5511934674007",
  telefone: "+55 11 9 3467-4007",
  email: "contact@granoils.com",
  endereco: "Rua Nilo Peçanha, 77 - Vila América",
  cidade: "Santo André, SP · CEP 09110-310 · Brasil",
  horario: "Segunda a sexta, das 09:00 às 18:00",
  razaoSocial: "SNF - Comercial e Industrial de Cosméticos e Alimentos Ltda",
  cnpj: "39.257.750/0001-89",
  instagram: "https://www.instagram.com/granoils/",
  facebook: "https://www.facebook.com/granoils",
  linkedin: "https://br.linkedin.com/company/gran-oils-co-brazil",
  varejo: "https://www.granoils.com.br/"
};

/* Monta o link do WhatsApp com mensagem pronta */
GO.wa = function (msg) {
  return "https://api.whatsapp.com/send?phone=" + GO.contato.whatsapp +
    "&text=" + encodeURIComponent(msg || "Olá! Gostaria de um orçamento no atacado.");
};

/* Catálogo de óleos vegetais.
   - 49 itens da página /produtos/ + Óleo de Coco (aparece na home e não na lista).
   - "en": nome em inglês do site, com grafia corrigida (Lemom → Lemon etc.);
     os 6 que não tinham nome em inglês receberam a tradução simples.
   - "home": true = aparece na vitrine da home (mesmos 9 do site atual).
   - Fotos: as mesmas dos cards do site atual (img/oleos/<id>.jpg). */
GO.oleos = [
  {id:"abacate", nome:"Abacate", en:"Avocado Oil", home:true},
  {id:"acafrao", nome:"Açafrão", en:"Saffron Oil"},
  {id:"acai", nome:"Açaí", en:"Açaí Oil", home:true},
  {id:"alecrim", nome:"Alecrim", en:"Rosemary Oil", home:true},
  {id:"alfazema", nome:"Alfazema", en:"Lavender Oil", home:true},
  {id:"algas-marinhas", nome:"Algas Marinhas", en:"Seaweed Oil"},
  {id:"algodao", nome:"Algodão", en:"Cotton Oil", home:true},
  {id:"alho", nome:"Alho", en:"Garlic Oil"},
  {id:"amendoas-doce", nome:"Amêndoas Doce", en:"Sweet Almond Oil"},
  {id:"argan", nome:"Argan", en:"Argan Oil"},
  {id:"arnica", nome:"Arnica", en:"Arnica Oil"},
  {id:"arroz", nome:"Arroz", en:"Rice Oil"},
  {id:"borragem", nome:"Borragem", en:"Borage Oil"},
  {id:"cafe-verde", nome:"Café Verde", en:"Green Coffee Oil"},
  {id:"calendula", nome:"Calêndula", en:"Calendula Oil"},
  {id:"camomila", nome:"Camomila", en:"Chamomile Oil"},
  {id:"canela", nome:"Canela", en:"Cinnamon Oil", home:true},
  {id:"capsicum", nome:"Capsicum", en:"Capsicum Oil", home:true},
  {id:"cartamo", nome:"Cártamo", en:"Safflower Oil"},
  {id:"castanha-do-para", nome:"Castanha do Pará", en:"Brazil Nut Oil"},
  {id:"centella-asiatica", nome:"Centella Asiática", en:"Centella Asiatica Oil"},
  {id:"cereja", nome:"Cereja", en:"Cherry Oil"},
  {id:"cha-verde", nome:"Chá Verde", en:"Green Tea Oil"},
  {id:"chia", nome:"Chia", en:"Chia Oil"},
  {id:"coco", nome:"Coco", en:"Coconut Oil", home:true},
  {id:"damasco", nome:"Damasco", en:"Apricot Oil"},
  {id:"gengibre", nome:"Gengibre", en:"Ginger Oil"},
  {id:"gergelim", nome:"Gergelim", en:"Sesame Oil"},
  {id:"germen-de-trigo", nome:"Gérmen de Trigo", en:"Wheat Germ Oil"},
  {id:"girassol", nome:"Girassol", en:"Sunflower Oil", home:true},
  {id:"groselha-negra", nome:"Groselha Negra", en:"Blackcurrant Oil"},
  {id:"jaborandi", nome:"Jaborandi", en:"Jaborandi Oil"},
  {id:"laranja", nome:"Laranja", en:"Orange Oil"},
  {id:"limao", nome:"Limão", en:"Lemon Oil"},
  {id:"linhaca-dourada", nome:"Linhaça Dourada", en:"Golden Linseed Oil"},
  {id:"macadamia", nome:"Macadâmia", en:"Macadamia Oil"},
  {id:"mamona", nome:"Mamona", en:"Castor Oil"},
  {id:"manga", nome:"Manga", en:"Mango Oil"},
  {id:"maracuja", nome:"Maracujá", en:"Passion Fruit Oil"},
  {id:"melaleuca", nome:"Melaleuca", en:"Tea Tree Oil"},
  {id:"menta-hortela", nome:"Menta Hortelã", en:"Mint Oil"},
  {id:"ojon-batana", nome:"Ojon / Batana", en:"Batana Oil"},
  {id:"pequi", nome:"Pequi", en:"Pequi Oil"},
  {id:"pimenta-rosa", nome:"Pimenta Rosa", en:"Pink Pepper Oil"},
  {id:"pracaxi", nome:"Pracaxi", en:"Pracaxi Oil"},
  {id:"roma", nome:"Romã", en:"Pomegranate Oil"},
  {id:"rosa-mosqueta", nome:"Rosa Mosqueta", en:"Rosehip Oil"},
  {id:"semente-de-abobora", nome:"Semente de Abóbora", en:"Pumpkin Seed Oil"},
  {id:"semente-de-uva", nome:"Semente de Uva", en:"Grape Seed Oil"},
  {id:"urucum", nome:"Urucum", en:"Annatto (Urucum) Oil"}
];

/* Ordem da vitrine da home (igual ao site atual) */
GO.vitrineHome = ["abacate","coco","acai","alecrim","alfazema","algodao","canela","capsicum","girassol"];

/* Ômega-3: concentrações EPA/DHA publicadas na página /oleos-de-peixe-omega-3/ */
GO.omega = {
  tipos: ["18/12","36/24","33/22","50/20","20/50","15/50"],
  comFicha: "18/12" /* só esta tem especificação técnica publicada no site */
};

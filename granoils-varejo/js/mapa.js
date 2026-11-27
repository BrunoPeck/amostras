/* Onde encontrar: mapa dos pontos de venda (mesma lógica da página da loja:
   Leaflet + OpenStreetMap; CEP → ViaCEP → Nominatim → pontos mais próximos). */
(function () {
  'use strict';
  var lis = [].slice.call(document.querySelectorAll('#pontos li'));
  var pts = lis.map(function (li) { return { li: li, lat: +li.dataset.lat, lng: +li.dataset.lng, html: li.innerHTML }; });
  var mapa = null, msg = document.getElementById('cep-msg');
  if (window.L) {
    mapa = L.map('mapa-gran', { scrollWheelZoom: false }).setView([-23.6, -46.3], 8);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap' }).addTo(mapa);
    pts.forEach(function (p) { p.m = L.marker([p.lat, p.lng]).addTo(mapa).bindPopup(p.html); });
  }
  function dist(a, b, c, d) { var r = Math.PI / 180, x = Math.sin((c - a) * r / 2), y = Math.sin((d - b) * r / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * r) * Math.cos(c * r) * y * y)); }
  var f = document.getElementById('cep-mapa');
  if (f) f.addEventListener('submit', function (e) {
    e.preventDefault();
    var cep = (f.cep.value || '').replace(/\D/g, '');
    if (cep.length !== 8) { msg.textContent = 'Digite um CEP com 8 números.'; return; }
    msg.textContent = 'Buscando...';
    fetch('https://viacep.com.br/ws/' + cep + '/json/').then(function (r) { return r.json(); }).then(function (c) {
      if (c.erro) throw new Error('cep');
      return fetch('https://nominatim.openstreetmap.org/search?format=json&q=' + encodeURIComponent(c.logradouro + ', ' + c.localidade + ', ' + c.uf)).then(function (r) { return r.json(); }).then(function (g) {
        if (!g.length) throw new Error('geo');
        var la = +g[0].lat, lo = +g[0].lon;
        pts.forEach(function (p) { p.d = dist(la, lo, p.lat, p.lng); });
        var perto = pts.slice().sort(function (a, b) { return a.d - b.d; });
        perto.forEach(function (p) { p.li.parentNode.appendChild(p.li); });
        msg.textContent = 'Mais perto de ' + c.localidade + ': ' + perto[0].li.querySelector('b').textContent + ' (cerca de ' + Math.round(perto[0].d) + ' km). Lista ordenada pela distância.';
        if (mapa) { mapa.setView([perto[0].lat, perto[0].lng], 13); perto[0].m.openPopup(); }
      });
    }).catch(function () { msg.textContent = 'Não foi possível localizar esse CEP agora.'; });
  });
})();

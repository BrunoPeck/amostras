/* =====================================================================
   Gran Oils · amostra varejo — animações da HOME (GSAP 3.12.5 + ScrollTrigger)
   Abertura com gota, parallax do hero, manifesto palavra a palavra,
   "da semente ao frasco" fixo na rolagem, trilho dos mais vendidos,
   carrossel 3D da linha 30 ml. Sem GSAP ou com "reduzir movimento", tudo aparece parado.
   ===================================================================== */
(function(){
'use strict';
const $=(s,c=document)=>c.querySelector(s), $$=(s,c=document)=>[...c.querySelectorAll(s)];
const GO=window.GO, R=document.body.dataset.raiz||'';
const brl=n=>'R$ '+Number(n).toFixed(2).replace('.',',');
/* MAIS VENDIDOS: ordem "Mais vendido" da categoria Óleos Vegetais na loja */
const vend=GO.cat.vegetais.slice(0,8).map(id=>GO.p[id]);
$('#vfila').innerHTML=vend.map((p,i)=>{const o=p.v[0]||['',p.de,p.por,p.av];const pct=Math.round((1-o[2]/o[1])*100);
 return `<article class="card"><div class="img"><a href="${R}produto/${p.s}.html" tabindex="-1"><img src="${R}${p.img[0]}" alt="${p.n}" loading="lazy"></a>${pct?`<span class="selo">Até -${pct}%</span>`:''}<span class="rank">${String(i+1).padStart(2,'0')}</span><button class="rapido" type="button" data-id="${p.id}">Compra rápida</button></div><div class="corpo"><h3><a href="${R}produto/${p.s}.html">${p.n}</a></h3><div class="uso">60 ml · 250 ml · 1 litro${p.nota?' · <span class="est">★★★★★</span>':''}</div><div class="pr"><small>a partir de</small><strong>${brl(o[2])}</strong>${o[3]?`<em>${brl(o[3])} à vista no Pix</em>`:''}</div></div></article>`}).join('')+`<a class="card ver-todos" href="${R}oleos-vegetais.html"><span class="olho">Toda a linha</span><h3>Ver todos os ${GO.cat.vegetais.length} óleos vegetais</h3><span class="btn btn-ouro">Ir para a categoria</span></a>`;
/* manifesto: palavras */
const m=$('#manif');(function quebra(el){[...el.childNodes].forEach(nd=>{if(nd.nodeType===3){const f=document.createDocumentFragment();nd.textContent.split(/(\s+)/).forEach(w=>{if(!w.trim())f.append(w);else{const s=document.createElement('span');s.className='p';s.textContent=w;f.append(s)}});nd.replaceWith(f)}else if(nd.classList&&nd.classList.contains('d')){nd.classList.add('p')}})})(m);

/* partículas douradas no hero (leve) */
(function(){const c=$('#particulas'),x=c.getContext('2d');let W,H,ps=[],vis=true;const dpr=Math.min(devicePixelRatio||1,1.5);
 function tam(){W=c.clientWidth;H=c.clientHeight;c.width=W*dpr;c.height=H*dpr;x.setTransform(dpr,0,0,dpr,0,0);const q=innerWidth<700?28:60;ps=Array.from({length:q},()=>({x:Math.random()*W,y:Math.random()*H,r:Math.random()*2.2+.6,v:Math.random()*.35+.1,a:Math.random()*Math.PI*2,o:Math.random()*.5+.2}))}
 tam();addEventListener('resize',tam);new IntersectionObserver(e=>vis=e[0].isIntersecting).observe(c);
 const red=matchMedia('(prefers-reduced-motion:reduce)').matches;
 (function loop(){if(vis){x.clearRect(0,0,W,H);ps.forEach(p=>{p.y-=p.v;p.a+=.01;p.x+=Math.sin(p.a)*.3;if(p.y<-10){p.y=H+10;p.x=Math.random()*W}const g=x.createRadialGradient(p.x,p.y,0,p.x,p.y,p.r*4);g.addColorStop(0,`rgba(240,215,126,${p.o})`);g.addColorStop(1,'rgba(240,215,126,0)');x.fillStyle=g;x.beginPath();x.arc(p.x,p.y,p.r*4,0,7);x.fill()})}if(!red)requestAnimationFrame(loop)})();})();


/* ANIMAÇÕES (GSAP). Sem GSAP, tudo continua visível. */
function semGsap(){const ab=$('.abertura');ab&&ab.remove();$$('.sobe').forEach(e=>{e.style.opacity=1;e.style.transform='none'});$$('.passo').forEach(e=>e.style.opacity=1);$$('.manifesto .p').forEach(e=>e.classList.add('on'))}
if(!window.gsap||matchMedia('(prefers-reduced-motion:reduce)').matches){semGsap()}else{
gsap.registerPlugin(ScrollTrigger);
/* segurança: se a abertura travar por algum motivo, some em 3 s */
setTimeout(()=>{const ab=$('.abertura');if(ab&&getComputedStyle(ab).display!=='none'){ab.style.display='none';gsap.set('.hero h1 .l span,.sobe-h,.disco,.anel,.frasco,.folha',{clearProps:'all'})}},3000);
const mm=gsap.matchMedia();
/* abertura + entrada do hero */
const tl=gsap.timeline();
tl.from('.gota-f',{scaleY:0,scale:.2,duration:.5,ease:'back.out(2)'})
  .to('.gota-f',{y:60,scaleY:.2,scaleX:2.2,opacity:0,duration:.35,ease:'power2.in'})
  .to('.abertura',{clipPath:'circle(0% at 50% 60%)',duration:.7,ease:'power3.inOut'},'-=.1')
  .set('.abertura',{display:'none'})
  .from('.hero h1 .l span',{yPercent:110,duration:1,stagger:.12,ease:'power4.out'},'-=.4')
  .from('.sobe-h',{y:30,opacity:0,duration:.8,stagger:.1,ease:'power3.out'},'-=.7')
  .from('.disco',{scale:.4,opacity:0,duration:1.2,ease:'expo.out'},'-=1.1')
  .from('.anel',{rotate:-120,opacity:0,duration:1.6,ease:'expo.out'},'<')
  .from('.frasco',{y:160,opacity:0,rotate:i=>[-8,6,-4,10][i],duration:1.1,stagger:.1,ease:'expo.out'},'-=1.3')
  .from('.folha',{scale:0,rotate:-90,duration:.8,stagger:.1,ease:'back.out(2)'},'-=.8');
gsap.to('.anel',{rotate:360,duration:40,repeat:-1,ease:'none'});
/* parallax do mouse em camadas */
const palco=$('#palco');
mm.add('(hover:hover) and (min-width:1001px)',()=>{const q=$$('[data-p]',palco).map(e=>({e,p:+e.dataset.p,x:gsap.quickTo(e,'x',{duration:.8,ease:'power3'}),y:gsap.quickTo(e,'y',{duration:.8,ease:'power3'})}));
 const mv=e=>{const dx=e.clientX/innerWidth-.5,dy=e.clientY/innerHeight-.5;q.forEach(o=>{o.x(dx*o.p*-22);o.y(dy*o.p*-16)})};addEventListener('mousemove',mv);return()=>removeEventListener('mousemove',mv)});
/* parallax de rolagem do hero: camadas se afastam */
gsap.timeline({scrollTrigger:{trigger:'#hero',start:'top top',end:'bottom top',scrub:true}})
 .to('.f2',{yPercent:-18,scale:1.08},0).to('.f1',{yPercent:-40,xPercent:-30},0).to('.f3',{yPercent:-60,xPercent:20},0).to('.f4',{yPercent:-90},0)
 .to('.disco',{scale:1.25,opacity:.4},0).to('.hero .texto',{yPercent:20,opacity:0},0);
/* manifesto acende palavra a palavra */
const ps=$$('.manifesto .p');ScrollTrigger.create({trigger:'.manifesto',start:'top 75%',end:'bottom 55%',scrub:true,onUpdate:s=>{const k=Math.round(s.progress*ps.length);ps.forEach((p,i)=>p.classList.toggle('on',i<k))}});
/* PROCESSO fixo: semente → prensa → frasco */
const passos=$$('.passo'),barras=$$('.trilho-pts i');
const tp=gsap.timeline({scrollTrigger:{trigger:'#processo',start:'top top',end:'bottom bottom',scrub:.6}});
const muda=(i,t)=>{tp.to(passos[i-1],{opacity:0,y:-30,duration:.3},t).fromTo(passos[i],{opacity:0,y:30},{opacity:1,y:0,duration:.3},t+.15)};
tp.to(barras[0],{scaleX:1,duration:1,ease:'none'},0)
  .to('#sementes ellipse',{attr:{cx:300,cy:150},opacity:.9,duration:.8,stagger:.02,ease:'power2.in'},.1)
  .to('#prensa',{opacity:1,duration:.3},.7);
muda(1,1);
tp.to(barras[1],{scaleX:1,duration:1,ease:'none'},1)
  .to('#placa-cima',{attr:{y:180},duration:.5,ease:'power2.in'},1.1)
  .to('#sementes',{scaleY:.1,transformOrigin:'300px 220px',opacity:0,duration:.4},1.4)
  .fromTo('#gotas path',{y:0,opacity:1},{y:260,opacity:0,duration:.6,stagger:.1,ease:'power1.in'},1.5)
  .to('#nivel',{attr:{y:380},duration:.6},1.6);
muda(2,2);
tp.to(barras[2],{scaleX:1,duration:1,ease:'none'},2)
  .to('#prensa',{opacity:0,y:-80,duration:.4},2)
  .to('#nivel',{attr:{y:205},duration:.7,ease:'power1.inOut'},2.1)
  .to('#rotulo',{opacity:1,duration:.4},2.6);
muda(3,3);
tp.to(barras[3],{scaleX:1,duration:1,ease:'none'},3)
  .to('#cena',{scale:.85,opacity:0,duration:.5},3.1)
  .fromTo('.foto-final',{opacity:0,scale:.7,rotate:-6},{opacity:1,scale:1,rotate:0,duration:.6,ease:'back.out(1.6)'},3.3)
  .to({},{duration:.4});
/* MAIS VENDIDOS: rolagem horizontal fixa */
mm.add('(min-width:701px)',()=>{const fila=$('#vfila');const dist=()=>fila.scrollWidth-innerWidth;
 $('#vtrilho').style.height='auto';$('.v-fixo').style.position='relative';
 const tw=gsap.to(fila,{x:()=>-dist(),ease:'none',scrollTrigger:{trigger:'.v-fixo',pin:true,start:'top top',end:()=>'+='+dist(),scrub:.8,invalidateOnRefresh:true}});
 return()=>tw.kill()});
mm.add('(max-width:700px)',()=>{$('#vtrilho').style.height='auto';Object.assign($('.v-fixo').style,{position:'relative',height:'auto',padding:'90px 0'});Object.assign($('#vfila').style,{overflowX:'auto',width:'auto',scrollSnapType:'x mandatory',paddingBottom:'10px'});$$('.card').forEach(c=>c.style.scrollSnapAlign='center')});
/* inclinação 3D dos cards no mouse */
mm.add('(hover:hover)',()=>{$$('.card').forEach(c=>{const rx=gsap.quickTo(c,'rotationX',{duration:.5}),ry=gsap.quickTo(c,'rotationY',{duration:.5});c.addEventListener('mousemove',e=>{const r=c.getBoundingClientRect();ry(((e.clientX-r.left)/r.width-.5)*12);rx(((e.clientY-r.top)/r.height-.5)*-12)});c.addEventListener('mouseleave',()=>{rx(0);ry(0)})})});
/* CARROSSEL 3D: gira com a rolagem */
const faces=$$('.face'),R=()=>innerWidth<640?240:330;
const pos=()=>faces.forEach((f,i)=>f.style.transform=`rotateY(${i*360/faces.length}deg) translateZ(${R()}px)`);pos();addEventListener('resize',pos);
gsap.fromTo('#roda',{rotationY:30},{rotationY:-330,ease:'none',scrollTrigger:{trigger:'#linha',start:'top bottom',end:'bottom top',scrub:1}});
/* revelações gerais */
$$('.sobe').forEach(e=>gsap.to(e,{opacity:1,y:0,duration:1,ease:'power3.out',scrollTrigger:{trigger:e,start:'top 88%'}}));
gsap.from('.i-grade .ing',{clipPath:'inset(100% 0 0 0 round 22px)',duration:1.1,stagger:.08,ease:'power4.out',scrollTrigger:{trigger:'.i-grade',start:'top 80%'}});
/* números contando */
$$('[data-n]').forEach(e=>{const o={v:0};gsap.to(o,{v:+e.dataset.n,duration:1.6,ease:'power2.out',scrollTrigger:{trigger:e,start:'top 90%'},onUpdate:()=>e.textContent=Math.round(o.v)})});
/* rodapé: nome gigante desliza */
gsap.fromTo('.gigante',{xPercent:12},{xPercent:-12,ease:'none',scrollTrigger:{trigger:'footer',start:'top bottom',end:'bottom bottom',scrub:true}});
gsap.from('.r-2x',{scale:.5,opacity:0,rotate:-12,duration:1,ease:'back.out(2)',scrollTrigger:{trigger:'.r-caixa',start:'top 75%'}});
addEventListener('load',()=>ScrollTrigger.refresh());
}
})();

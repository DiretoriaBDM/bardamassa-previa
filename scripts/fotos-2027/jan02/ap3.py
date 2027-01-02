import re,cv2
p='mix/tour/index.html';s=open(p,encoding='utf8').read()
def t(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
# endereço
t("  var h=decodeURIComponent(location.hash.slice(1)),m;","  var h=location.hash.slice(1),m;try{h=decodeURIComponent(h)}catch(e){}h=h.toLowerCase().replace(/\\/+$/,'');")
t("if(m=h.match(/^node(\\d+)/)){m[1]=TROCOU[m[1]]||m[1];if(NOS[m[1]]){ir(+m[1]);return true}}","if(m=h.match(/^node(\\d+)(?:_(-?\\d+)_(-?\\d+)_(\\d+))?/)){canto=null;var nv=TROCOU[m[1]]||m[1];if(NOS[nv]){ir(+nv,m[2]!=null&&nv==m[1]?alvo(+nv,+m[2],Math.max(-60,Math.min(60,+m[3])),Math.max(30,Math.min(zoom()+15,+m[4]))):null);return true}}")
t("d.s]||'daqui')+' do Bar da Massa: ',u=location.href;","d.s]||'daqui')+' do Bar da Massa: ',u=location.href.split('#')[0]+'#node'+atual+'_'+Math.round(((pano.getPan()+180)%360+360)%360-180)+'_'+Math.round(pano.getTilt())+'_'+hfov();")
t("function alvo(n,pan,tilt,h)","function hfov(){var r=innerWidth/innerHeight;return Math.round(2*Math.atan(Math.tan(pano.getFov()*Math.PI/360)/Math.sqrt(1+1/(r*r)))*360/Math.PI/1)/1|0}\nfunction alvo(n,pan,tilt,h)")
s=s.replace("*360/Math.PI/1)/1|0}","*180/Math.PI)}")
# rede
t("function marca(n){","/* A foto não veio: avisa e deixa tentar de novo, no mesmo lugar */\nfunction avisa(on){var a=$('aviso');if(!on){if(a)a.remove();return}if(a)return;a=document.createElement('div');a.id='aviso';a.className='aviso';a.setAttribute('role','alert');a.innerHTML='<b>A vista não carregou</b><span>Confira a sua internet.</span><button class=\"btn\">Tentar de novo</button>';a.lastChild.onclick=function(){location.reload()};document.body.appendChild(a)}\nfunction marca(n){avisa(0);")
t("if(ok||t>20000){clearInterval(esp);$('carrega').hidden=true}else if(t>400)$('carrega').hidden=false}","if(ok){clearInterval(esp);$('carrega').hidden=true;avisa(0)}else{$('carrega').hidden=t<400||t>20000;if(t>20000)avisa(1)}}")
i=s.index("sc.onerror=function(){");j=s.index("};",i)+2;s=s[:i]+"sc.onerror=function(){clearInterval(esp);$('carrega').hidden=true;avisa(1)};"+s[j:]
# teclado e foco
t("addEventListener('keydown',function(e){var f=e.key=='ArrowUp'","addEventListener('keydown',function(e){var g=e.key=='ArrowLeft'?6:e.key=='ArrowRight'?-6:0,z=e.key=='+'||e.key=='='?.92:e.key=='-'?1.08:0;if(!g&&!z||e.ctrlKey||e.metaKey||e.altKey||!pronto||!$('folha').hidden||!$('abre').classList.contains('sai'))return;e.preventDefault();pano.setPanTiltFov(pano.getPan()+g,pano.getTilt(),z?Math.max(30,Math.min(119,pano.getFov()*z)):pano.getFov())});\naddEventListener('keydown',function(e){var f=e.key=='ArrowUp'")
t("  ['painel','olhar','setores'].forEach(function(i){$(i).hidden=false})}","  ['painel','olhar','setores'].forEach(function(i){$(i).hidden=false});trava(false);$('pNome').focus({preventScroll:true})}\nfunction trava(on){[document.querySelector('.bar'),$('chao'),$('container')].forEach(function(e){if(e)e.inert=on})}\ntrava(true);")
t('<h1 id="pNome"></h1>','<h1 id="pNome" tabindex="-1" style="outline:0"></h1>')
t("  cx.innerHTML='<svg width=\"0\"","  var fo=cx.contains(document.activeElement);cx.innerHTML='<svg width=\"0\"")
t("em.onmouseleave=function(){el.classList.remove('mira')}}SETAS.push(s)});","em.onmouseleave=function(){el.classList.remove('mira')}}SETAS.push(s)});\n  if(fo&&SETAS.length){var pn=pano.getPan(),dd=function(x){return Math.abs(((x[1]-pn+180)%360+360)%360-180)};SETAS.slice().sort(function(a,b){return dd(a)-dd(b)})[0][0].focus({preventScroll:true})}")
t('id="painel" aria-live="polite" hidden>','id="painel" hidden>\n  <span id="leitor" role="status" style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)"></span>')
t("$('pNome').textContent=c?c[0]:s.nm;","$('pNome').textContent=c?c[0]:s.nm;$('leitor').textContent=c?c[0]:s.nm+', '+d.n+(ix<0?'':', lugar '+(ix+1)+' de '+o.length);")
t("if(+atual===+n){pano.moveTo(","if(+atual===+n){if(calmo)pano.setPanTiltFov(v.pan,v.tilt,vfov(v.h));else pano.moveTo(")
# tela girada
t("$('olhar').style.bottom=cel.matches?($('painel').offsetHeight+82)+'px':'';roda();poe();","olharPoe();roda();poe();")
t("/* \"Fazer meu evento aqui\"","function olharPoe(){$('olhar').style.bottom=cel.matches?($('painel').offsetHeight+82)+'px':''}\n/* \"Fazer meu evento aqui\"")
t("setTimeout(function(){roda();poe();mini()},50)","setTimeout(function(){olharPoe();roda();poe();mini()},50)")
t("RODA=cel.matches?[","RODA=innerHeight<=500&&innerWidth>innerHeight?[W/2,H-118,70]:cel.matches?[")
# capas leves
t("img/'+k+'.jpg?v=20270101m\"","img/'+k+'.webp?v=20270102a\"'+(intro?'':' loading=\"lazy\"')+'")
t("$('escolha').innerHTML=Object.keys(SET).map(function(k){return cartao(k,1)}).join('');","$('escolha').innerHTML=Object.keys(SET).map(function(k){var c=cartao(k,1);return location.hash.length>1?c.replace(' src=',' data-src='):c}).join(''); // quem chega por link direto não baixa as capas")
t("\ndoEndereco();\n","\nif(!doEndereco())document.querySelectorAll('#escolha img[data-src]').forEach(function(i){i.src=i.dataset.src});\n")
# tema com a planta aberta
t("function imagens(el,a,g){","addEventListener('bdm-tema',function(){document.querySelectorAll('.pl.t,.pl.s').forEach(function(e){if(!e.childElementCount)return;var a=e.classList.contains('t')?'t':'s';Object.keys(e).forEach(function(k){if(/^c/.test(k))delete e[k]});e.innerHTML='';e.style.cssText='';imagens(e,a,e.closest('.folha')&&!$('folha').hidden)})});\nfunction imagens(el,a,g){")
# css
c=open('ag3/corr.py').read();css=c[c.index("CSS='''")+7:c.index("</style>",c.index("CSS='''"))]
ex='''.aviso{display:flex;flex-direction:column;gap:8px;align-items:center;text-align:center;z-index:70!important;left:50%;top:42%;right:auto;bottom:auto;transform:translate(-50%,-50%);width:max-content;max-width:86vw;padding:22px 26px;border-radius:18px}.aviso b{font:900 26px/1 var(--display);text-transform:uppercase}.aviso .btn{margin-top:6px;padding:0 22px}
@media (max-width:860px){.painel .nota.ev{display:block;grid-column:1/-1;font-size:12px;margin:8px 0 0;text-align:center}.painel .nota.ev[hidden]{display:none}.painel .nota.ev::before{content:"Imagem do telão ilustrativa \\00b7  "}}
@media (max-width:860px) and (max-height:700px){.lado{top:24%}}
'''
k=s.index('</style>\n</head>');s=s[:k]+'\n'+ex+css+s[k:]
open(p,'w',encoding='utf8').write(s)
for k in 'esplanada geral tribuna arquibancada camarote kids arcade casa'.split():
    i=cv2.imread(f'mix/tour/img/{k}.jpg');cv2.imwrite(f'mix/tour/img/{k}.webp',cv2.resize(i,(560,368),interpolation=3),[64,74])

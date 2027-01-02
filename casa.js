/* casa.js: modo claro/escuro e menu iguais em todas as páginas; ingressos, dia de jogo e "Salvar na agenda" */
(function(){
  var r=document.documentElement, eu=document.currentScript, base=(eu&&eu.dataset.base)||'', g=null, volta=null;
  var RES='https://reserva.tagme.com.br/bar-da-massa', CARD=base+'cardapio/cardapio-bar-da-massa.pdf',
      ZAP='https://wa.me/5531983309415?text=Ol%C3%A1!%20Quero%20saber%20mais%20sobre%20eventos%20e%20reservas%20no%20Bar%20da%20Massa.';
  function escuro(){return r.getAttribute('data-bdm')==='dark'}
  function cor(){var m=document.querySelector('meta[name=theme-color]');if(m)m.content=escuro()?'#0d0d0f':'#ffffff';document.querySelectorAll('[data-tema]').forEach(function(b){b.setAttribute('aria-label',escuro()?'Mudar para o modo claro':'Mudar para o modo escuro');if(b.dataset.tema==='txt')b.textContent=escuro()?'Modo claro':'Modo escuro'})}
  function troca(){var n=escuro()?'light':'dark';if(n==='dark')r.setAttribute('data-bdm','dark');else r.removeAttribute('data-bdm');try{localStorage.setItem('bdm-theme',n)}catch(e){}cor();dispatchEvent(new CustomEvent('bdm-tema',{detail:n}))}
  function fora(u){return ' href="'+u+'" target="_blank" rel="noopener"'}
  function monta(){
    g=document.createElement('div');g.className='gaveta';g.id='gaveta';g.hidden=true;
    var S=[['#programacao','Programação'],['#cardapio','Cardápio'],['jogos-do-galo/','Jogos do Galo'],['eventos/','Eventos'],['#duvidas','Dúvidas'],['#visite','Como chegar']];
    g.innerHTML='<button class="g-v" tabindex="-1" aria-hidden="true"></button><div class="g-c" role="dialog" aria-modal="true" aria-label="Menu"><div class="g-t"><b>Menu</b><button class="g-x" aria-label="Fechar o menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M5 5l14 14M19 5L5 19"/></svg></button></div>'
      +'<nav class="g-n" aria-label="Seções">'+S.map(function(s){return '<a href="'+base+s[0]+'">'+s[1]+'</a>'}).join('')+'</nav>'
      +'<div class="g-d"><a href="'+base+'caminhada/"><img src="'+base+'img/caminhada-'+(escuro()?'escuro':'claro')+'-m.webp" alt="" loading="lazy"><b>Caminhada</b></a><a href="'+base+'tour/"><img src="'+base+'img/giro-560.webp" alt="" loading="lazy"><b>Tour 360°</b></a></div>'
      +'<div class="g-a"><a class="g-o"'+fora(RES)+'>Reservar mesa</a><a'+fora(CARD)+'>Ver o cardápio</a><a'+fora(ZAP)+'>WhatsApp</a><a'+fora('https://www.instagram.com/bardamassaoficial')+'>Instagram</a><button type="button" data-tema="txt"></button></div></div>';
    document.body.appendChild(g);cor();reserva();
    g.addEventListener('click',function(e){if(e.target.closest('[data-tema]')){troca();return}if(e.target.closest('.g-v,.g-x')||(e.target.closest('a')&&!e.target.closest('a').target))fecha()});
    g.addEventListener('keydown',function(e){
      if(e.key==='Escape'){fecha();return}if(e.key!=='Tab')return;
      var f=[].slice.call(g.querySelectorAll('.g-c a,.g-c button')),a=f[0],b=f[f.length-1];
      if(e.shiftKey&&document.activeElement===a){e.preventDefault();b.focus()}else if(!e.shiftKey&&document.activeElement===b){e.preventDefault();a.focus()}});
  }
  function abre(){if(!g)monta();volta=document.activeElement;g.hidden=false;r.style.overflow='hidden';document.querySelectorAll('.casa-menu').forEach(function(b){b.setAttribute('aria-expanded','true')});g.querySelector('.g-x').focus({preventScroll:true})}
  function fecha(){if(!g||g.hidden)return;g.hidden=true;r.style.overflow='';document.querySelectorAll('.casa-menu').forEach(function(b){b.setAttribute('aria-expanded','false')});if(volta)volta.focus({preventScroll:true})}
  document.addEventListener('click',function(e){var b=e.target.closest('.casa [data-tema]');if(b)troca();else if(e.target.closest('.casa-menu'))abre()});
  addEventListener('storage',function(e){if(e.key==='bdm-theme'&&(e.newValue==='dark')!==escuro()){if(e.newValue==='dark')r.setAttribute('data-bdm','dark');else r.removeAttribute('data-bdm');cor();dispatchEvent(new CustomEvent('bdm-tema',{detail:e.newValue}))}});

  /* ---------- ingressos: venda aberta na Ticketwork (eventos.json) cruzada com os jogos do Galo (programacao.json) ---------- */
  var SITE='https://bardamassa.com.br/',ING='https://ingressos.bardamassa.com.br',ANTES=240,DURA=115,hoje=null, // ANTES: minutos antes do jogo em que a entrada passa a ser por ingresso
      prova=/^(localhost|127\.0\.0\.1|.*github\.io)$/.test(location.hostname)&&(/[?&]agora=(\d{4}-\d\d-\d\d)T(\d\d):(\d\d)/.exec(location.search)),
      LOCAL={'@type':'BarOrPub','@id':SITE+'#bar',name:'Bar da Massa',url:SITE,address:{'@type':'PostalAddress',streetAddress:'Av. Olegário Maciel, 1516',addressLocality:'Belo Horizonte',addressRegion:'MG',postalCode:'30180-112',addressCountry:'BR'}};
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function agora(){
    if(prova)return {d:prova[1],m:+prova[2]*60+ +prova[3]};
    var p={};new Intl.DateTimeFormat('en-CA',{timeZone:'America/Sao_Paulo',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).forEach(function(x){p[x.type]=x.value});
    return {d:p.year+'-'+p.month+'-'+p.day,m:+p.hour*60+ +p.minute};
  }
  function mins(h){var m=/^(\d+)h(\d\d)?$/.exec(h);return m?+m[1]*60+ +(m[2]||0):null}
  function quando(iso){var m=/^(\d{4}-\d\d-\d\d)T(\d\d):(\d\d)/.exec(iso||'');return m?{d:m[1],m:+m[2]*60+ +m[3]}:null}
  function limpa(s){return String(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,' ')}
  function futuros(EV,n){return EV.filter(function(e){var f=quando(e.fim)||quando(e.inicio);return f&&(f.d>n.d||(f.d===n.d&&f.m>n.m))})}
  function vende(g,EV,n){var r=limpa(g.casa==='Galo'?g.fora:g.casa);return futuros(EV,n).filter(function(e){var a=quando(e.inicio);return a&&a.d===g.d&&/ x /i.test(e.titulo)&&limpa(e.titulo).indexOf(r)>-1})[0]}
  function venda(e){return e&&e.vendas!=='em breve'?e.url:null}
  function reserva(){ // no dia do jogo, "Reservar mesa" vira "Comprar ingresso"; depois do jogo, volta
    document.querySelectorAll('.casa-reserva,.ba .p,.ab-b .bt.o,.gaveta .g-o').forEach(function(a){
      if(!a.dataset.res){if(a.getAttribute('href')!==RES)return;a.dataset.res='1'}
      var t=hoje?'Comprar ingresso':'Reservar mesa';a.href=hoje||RES;if(a.textContent!==t)a.textContent=t;
    });
  }
  function ingressos(P,EV,n,leu){ // devolve o link de ingresso quando é hora de jogo
    var on=!leu||futuros(EV,n).some(venda),ali=!base?'#jogos':document.getElementById('agenda')?'#agenda':base+'jogos-do-galo/';
    document.querySelectorAll('[data-ing]').forEach(function(a){a.href=on?ING:ali;if(on)a.target='_blank';else a.removeAttribute('target')});
    hoje=null;if(P)P.galo.forEach(function(g){var i=mins(g.h);if(g.d===n.d&&n.m>=i-ANTES&&n.m<i+DURA)hoje=venda(vende(g,EV,n))||hoje});
    reserva();return hoje;
  }

  /* ---------- "Salvar na agenda": o arquivo .ics é feito aqui mesmo, no navegador ---------- */
  function hora(d,m){var x=new Date(d+'T00:00:00Z');x.setUTCMinutes(m);return x.toISOString().slice(0,16)}
  function nome(x){return x==='Galo'?'Atlético':x}
  function agenda(o){ // o = {t:título, d:dia, m:início em minutos, f:fim em ISO, x:descrição}
    return '<button type="button" class="bt" data-ics="'+esc(JSON.stringify(o))+'" aria-label="Salvar na agenda: '+esc(o.t)+'">Salvar na agenda</button>';
  }
  function agendaJogo(g){return agenda({t:nome(g.casa)+' x '+nome(g.fora),d:g.d,m:mins(g.h),x:'Jogo no telão do Bar da Massa. Confira os ingressos em bardamassa.com.br/jogos-do-galo/'})}
  function ics(o){
    var q=quando(o.f),i=hora(o.d,o.m),f=q?hora(q.d,q.m):'';if(!(f>i))f=hora(o.d,o.m+DURA);
    function tx(s){return String(s).replace(/([\\;,])/g,'\\$1').replace(/\n/g,'\\n')}
    function dt(x){return x.replace(/[-:]/g,'')+'00'}
    function dobra(l){var r='',b=0,c;for(c of l){var k=new Blob([c]).size;if(b+k>74){r+='\r\n ';b=1}r+=c;b+=k}return r}
    return ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Bar da Massa//Site//PT-BR','CALSCALE:GREGORIAN','METHOD:PUBLISH',
      'BEGIN:VTIMEZONE','TZID:America/Sao_Paulo','BEGIN:STANDARD','DTSTART:19700101T000000','TZOFFSETFROM:-0300','TZOFFSETTO:-0300','TZNAME:-03','END:STANDARD','END:VTIMEZONE',
      'BEGIN:VEVENT','UID:'+o.d+'-'+limpa(o.t).trim().replace(/ /g,'-')+'@bardamassa.com.br','DTSTAMP:'+new Date().toISOString().slice(0,19).replace(/[-:]/g,'')+'Z',
      'DTSTART;TZID=America/Sao_Paulo:'+dt(i),'DTEND;TZID=America/Sao_Paulo:'+dt(f),'SUMMARY:'+tx(o.t),'LOCATION:'+tx('Bar da Massa, Av. Olegário Maciel, 1516, Lourdes, Belo Horizonte, MG'),
      'DESCRIPTION:'+tx(o.x||'Evento no Bar da Massa. Confira em bardamassa.com.br'),'END:VEVENT','END:VCALENDAR',''].map(dobra).join('\r\n');
  }
  document.addEventListener('click',function(e){
    var b=e.target.closest('[data-ics]');if(!b)return;var o=JSON.parse(b.dataset.ics),a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([ics(o)],{type:'text/calendar;charset=utf-8'}));a.download='bar-da-massa-'+o.d+'.ics';document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},6e4);
  });
  function evento(g,P,url){ // jogo no telão do bar, para a busca do Google
    var i=mins(g.h);return {'@type':'Event',name:g.casa+' x '+g.fora+' no telão do Bar da Massa',description:P.ligas[g.liga].n+' ao vivo no maior telão de LED indoor da América Latina, em Lourdes, BH.',startDate:hora(g.d,i)+':00-03:00',endDate:hora(g.d,i+DURA)+':00-03:00',eventStatus:'https://schema.org/EventScheduled',eventAttendanceMode:'https://schema.org/OfflineEventAttendanceMode',location:LOCAL,image:[SITE+'og-bardamassa.jpg'],url:url,organizer:{'@type':'Organization',name:'Bar da Massa',url:SITE}};
  }

  cor();window.bdmSite={escuro:escuro,troca:troca,fecha:fecha,RES:RES,CARD:CARD,ZAP:ZAP,ANTES:ANTES,DURA:DURA,LOCAL:LOCAL,esc:esc,agora:agora,mins:mins,quando:quando,futuros:futuros,vende:vende,venda:venda,ingressos:ingressos,agenda:agenda,agendaJogo:agendaJogo,evento:evento};

  /* ---------- fora da inicial, os dados são lidos aqui (a inicial lê os dela) e avisados pelo evento "bdm-dados" ---------- */
  if(base)(function(){
    var P=null,EV=[],leu=false;
    function pinta(){var n=agora();ingressos(P,EV,n,leu);
      if(P&&P.google){document.querySelectorAll('[data-gn]').forEach(function(x){x.textContent=P.google.nota});document.querySelectorAll('[data-gq]').forEach(function(x){x.textContent=P.google.avaliacoes})}
      if(P)document.querySelectorAll('[data-av="k"]').forEach(function(x){x.hidden=!(P.casa.avisos||[]).some(function(a){return a.i==='k'&&n.d>=a.de&&n.d<=a.ate})});
      dispatchEvent(new CustomEvent('bdm-dados',{detail:{P:P,EV:EV,n:n,leu:leu}}))}
    function pega(us){return us.reduce(function(p,u){return p.catch(function(){return fetch(u,{cache:'no-store'}).then(function(x){if(!x.ok)throw 0;return x.json()})})},Promise.reject())}
    function vai(){
      pega([base+'programacao.json?t='+Math.floor(Date.now()/36e5),SITE+'programacao.json']).then(function(j){P=j;pinta()}).catch(function(){});
      pega(['https://raw.githubusercontent.com/DiretoriaBDM/bardamassa-site/main/eventos.json?t='+Date.now(),SITE+'eventos.json?t='+Date.now()]).then(function(j){EV=(j&&j.eventos)||[];leu=true;pinta()}).catch(function(){});
      setInterval(pinta,60000);document.addEventListener('visibilitychange',function(){if(!document.hidden)pinta()});
    }
    if(document.readyState==='complete'||document.getElementById('tj'))setTimeout(vai,0);else addEventListener('load',vai);
  })();
})();

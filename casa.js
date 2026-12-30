/* casa.js: modo claro/escuro e menu iguais nas três páginas do site */
(function(){
  var r=document.documentElement, eu=document.currentScript, base=(eu&&eu.dataset.base)||'', g=null, volta=null;
  var RES='https://reserva.tagme.com.br/bar-da-massa', CARD='https://drive.google.com/file/d/1hqHA38wv0pZjnBODD_zX5GMTVFR5onuY/view?usp=sharing',
      ZAP='https://wa.me/5531983309415?text=Ol%C3%A1!%20Quero%20saber%20mais%20sobre%20eventos%20e%20reservas%20no%20Bar%20da%20Massa.';
  function escuro(){return r.getAttribute('data-bdm')==='dark'}
  function cor(){var m=document.querySelector('meta[name=theme-color]');if(m)m.content=escuro()?'#0d0d0f':'#ffffff';document.querySelectorAll('[data-tema]').forEach(function(b){b.setAttribute('aria-label',escuro()?'Mudar para o modo claro':'Mudar para o modo escuro');if(b.dataset.tema==='txt')b.textContent=escuro()?'Modo claro':'Modo escuro'})}
  function troca(){var n=escuro()?'light':'dark';if(n==='dark')r.setAttribute('data-bdm','dark');else r.removeAttribute('data-bdm');try{localStorage.setItem('bdm-theme',n)}catch(e){}cor();dispatchEvent(new CustomEvent('bdm-tema',{detail:n}))}
  function fora(u){return ' href="'+u+'" target="_blank" rel="noopener"'}
  function monta(){
    g=document.createElement('div');g.className='gaveta';g.id='gaveta';g.hidden=true;
    var S=[['programacao','Programação'],['cardapio','Cardápio'],['jogos','Jogos do Galo'],['eventos','Eventos'],['duvidas','Dúvidas'],['visite','Como chegar']];
    g.innerHTML='<button class="g-v" tabindex="-1" aria-hidden="true"></button><div class="g-c" role="dialog" aria-modal="true" aria-label="Menu"><div class="g-t"><b>Menu</b><button class="g-x" aria-label="Fechar o menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M5 5l14 14M19 5L5 19"/></svg></button></div>'
      +'<nav class="g-n" aria-label="Seções">'+S.map(function(s){return '<a href="'+base+'#'+s[0]+'">'+s[1]+'</a>'}).join('')+'</nav>'
      +'<div class="g-d"><a href="'+base+'caminhada/"><img src="'+base+'img/caminhada-'+(escuro()?'escuro':'claro')+'-m.webp" alt="" loading="lazy"><b>Caminhada</b></a><a href="'+base+'tour/"><img src="'+base+'img/giro-560.webp" alt="" loading="lazy"><b>Tour 360°</b></a></div>'
      +'<div class="g-a"><a class="g-o"'+fora(RES)+'>Reservar mesa</a><a'+fora(CARD)+'>Ver o cardápio</a><a'+fora(ZAP)+'>WhatsApp</a><a'+fora('https://www.instagram.com/bardamassaoficial')+'>Instagram</a><button type="button" data-tema="txt"></button></div></div>';
    document.body.appendChild(g);cor();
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
  cor();window.bdmSite={escuro:escuro,troca:troca,fecha:fecha,RES:RES,CARD:CARD,ZAP:ZAP};
})();

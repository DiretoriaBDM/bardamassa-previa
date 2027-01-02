# Gera cardapio/, eventos/, aniversario/, empresas/ e jogos-do-galo/ (index.html de cada uma) com o visual da página inicial. Rodar na raiz: python3 scripts/paginas.py
import re,json,os
import datetime as dt
from html import escape
from urllib.parse import quote
V='20270101i' # versão de casa.css e casa.js, igual à do index.html
s=open('index.html').read()
css=re.search(r'<style>(.*?)</style>',s,re.S)[1]
css=css.replace('url(fontes/','url(../fontes/').replace('url(img/','url(../img/')
defs=re.search(r'<svg width="0".*?</defs></svg>',s,re.S)[0]
def rel(h):
    h=re.sub(r'(href|src)="(?!https?:|#|/|data:|\.\./|\./)([^"]+)"',r'\1="../\2"',h)
    h=re.sub(r'href="#(programacao|cardapio|jogos|visite|duvidas|estrutura)"',r'href="../#\1"',h)
    h=re.sub(r'href="\./','href="../',h)
    return re.sub(r'srcset="([^"]+)"',lambda m:'srcset="'+', '.join('../'+x.strip() for x in m[1].split(','))+'"',h)
head=rel(re.search(r'<header class="casa">.*?</header>',s,re.S)[0]).replace(' aria-current="page"','')
foot=rel(re.search(r'<footer class="rp">.*?</footer>',s,re.S)[0])
barra=rel(re.search(r'<nav class="ba".*?</nav>',s,re.S)[0])
visite=rel(re.search(r'<section class="sc" id="visite">.*?</section>',s,re.S)[0])
setores=rel(re.search(r'<div class="st">.*?\n  </div>',s,re.S)[0])
EX='''
.hp{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:clamp(24px,4vw,80px);align-items:center;padding-top:clamp(28px,3.4vw,64px);padding-bottom:clamp(28px,3.4vw,64px)}
@media (max-width:350px){.hp h1{font-size:39px!important}}.hp h1{font-size:clamp(46px,5vw,98px);line-height:1}.hp .ld{margin:20px 0 26px}.hp-f{position:relative;border-radius:30px;overflow:hidden;aspect-ratio:3/2}.hp-f img{width:100%;height:100%;object-fit:cover}
.hp-f small{position:absolute;right:14px;bottom:12px;padding:4px 10px;border-radius:999px;background:rgba(12,12,13,.62);color:#fff}
.mg{font-size:15px;color:var(--mt);margin-bottom:16px}.mg a{text-decoration:underline;text-underline-offset:3px}
.k3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(12px,1.4vw,26px)}.k3>*{border:1px solid var(--ln);border-radius:var(--r);background:var(--cd);padding:clamp(22px,2vw,36px)}.k3 h3{font-size:clamp(30px,2.4vw,42px);margin-bottom:10px}.k3 p{color:var(--mt)}.k3>*{display:flex;flex-direction:column;align-items:flex-start}.k3 .bt,.k3 .lk{margin-top:auto}.k3:has(.bt) p,.k3:has(.lk) p{margin-bottom:20px}
.pr{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:clamp(28px,5vw,96px);align-items:start;grid-template-rows:auto 1fr;row-gap:28px}.pr .ps{grid-column:1}.pr .fo{grid-column:2;grid-row:1/span 2}
.ps{list-style:none;margin:0;padding:0;counter-reset:p}.ps li{counter-increment:p;display:grid;grid-template-columns:44px minmax(0,1fr);padding:18px 0;border-top:1px solid var(--l2);color:var(--mt)}.ps li::before{content:counter(p);font:900 38px/1 var(--dp);color:var(--ot)}.ps b{display:block;color:var(--fg)}
.fo{display:grid;grid-template-columns:1fr 1fr;gap:20px 16px;padding:clamp(20px,2.4vw,44px);border:1px solid var(--ln);border-radius:26px;background:var(--cd);box-shadow:var(--sb)}.fo>div{min-width:0}.fo .tt{grid-column:1/-1}
.fo label{display:block;font-weight:600;margin-bottom:8px}.fo label i{font-style:normal;font-weight:400;color:var(--mt)}
.fo select,.fo input{-webkit-appearance:none;appearance:none;display:block;width:100%;min-width:0;height:54px;padding:0 16px;border:1px solid var(--mt);border-radius:12px;background:var(--bg);color:var(--fg);font:500 17px/1.2 "Space Grotesk",system-ui,sans-serif;text-align:left}.fo select{padding-right:40px;background:linear-gradient(45deg,transparent 50%,var(--ot) 50%) right 22px center/7px 7px no-repeat,linear-gradient(-45deg,transparent 50%,var(--ot) 50%) right 15px center/7px 7px no-repeat,var(--bg)}
.fo [aria-invalid]{border:2px solid var(--ot)}.fo .er{margin-top:8px;font-size:15px;font-weight:600;color:var(--ot)}.fo .bt{width:100%}.sg{margin-top:10px;padding:12px 16px;border-left:3px solid var(--ou);background:var(--b2);font-size:16px;line-height:1.45}.fo small{display:block;margin-top:12px;font-size:15px;color:var(--mt)}
.tc{width:100%;border-collapse:collapse}.tc th{text-align:left}.tc thead th{font-size:15px;font-weight:600;color:var(--ot);padding:0 20px 12px 0}.tc tbody th,.tc td{padding:20px 20px 20px 0;border-top:1px solid var(--l2);vertical-align:top}.tc tbody th b{display:block;font:900 clamp(27px,2vw,36px)/1 var(--dp);text-transform:uppercase;margin-bottom:8px}.tc .lk{font-size:15px;white-space:nowrap}.tc td:nth-child(3) b{font:900 32px/1 var(--dp)}.tc td{color:var(--mt)}.tc td b{color:var(--fg)}
.tb{width:100%;border-collapse:collapse;font-size:clamp(16px,1.2vw,19px)}.tb th{text-align:left;font-size:15px;font-weight:600;color:var(--ot);padding:0 14px 12px 0}.tb td{padding:18px 14px 18px 0;border-top:1px solid var(--l2);vertical-align:top}.tb td:first-child{font-weight:700;white-space:nowrap}.tb td small{display:block;font-size:14px;color:var(--mt);font-weight:400}
.st p b{color:var(--fg)}
.cf{display:inline-flex;align-items:center;gap:8px;margin-right:14px;vertical-align:middle}.cf img{width:44px;height:44px;object-fit:contain}.cf img.ri{width:32px;height:32px;filter:grayscale(1)}.jx{display:flex;align-items:center}.jx .cf{flex:none}.tb td{vertical-align:middle}.tb td:last-child{padding-right:0;text-align:right}.tb th:last-child{text-align:right;padding-right:0}.tb .aj{flex-direction:row;align-items:center;justify-content:flex-end;gap:16px}.tb .aj small{display:inline}.tb .bt{min-height:46px;padding:0 18px;font-size:15px}
@media (max-width:820px){.hp{grid-template-columns:minmax(0,1fr)}.hp-f{border-radius:24px;order:-1}.hp .bts{display:grid}.k3{grid-template-columns:minmax(0,1fr)}
 .tb,.tb tbody{display:block}.tb thead,.tc thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.tb tr{display:grid;grid-template-columns:96px minmax(0,1fr);padding:16px 0;border-top:1px solid var(--l2)}.tb td{padding:0;border:0}.tb td:nth-child(3){display:none}.tb td:last-child{grid-column:1/-1;margin-top:14px;text-align:left}.tb .aj{justify-content:space-between}.tb td:last-child>.bt{width:100%}
 .pr{grid-template-columns:minmax(0,1fr)}.pr .fo{grid-column:1;grid-row:2}.fo{grid-template-columns:minmax(0,1fr);border-radius:22px}.k3 .bt{width:100%}
 .tc,.tc tbody{display:block}.tc tr{display:grid;gap:8px;padding:20px 0;border-top:1px solid var(--l2)}.tc tbody th,.tc td{padding:0;border:0}.tc tbody th{display:flex;align-items:baseline;justify-content:space-between;gap:12px}.tc tbody th b{font-size:32px;margin:0}.tc td:nth-child(3),.tc td:nth-child(4){display:grid;grid-template-columns:142px minmax(0,1fr);align-items:baseline}.tc td:nth-child(3)::before,.tc td:nth-child(4)::before{content:attr(data-l);font-size:15px;font-weight:600;color:var(--ot)}.tc td:nth-child(3) b{font-size:26px}
 .cf{margin-right:10px;gap:4px}.cf img{width:32px;height:32px}.cf img.ri{width:24px;height:24px}}
'''
def page(dir,title,desc,main,js='',extra='',pai=None,pede=False):
    url=f'https://bardamassa.com.br/{dir}/'
    nome=re.sub(r' \|.*','',title)
    trilha=[('Bar da Massa','')]+([pai] if pai else [])+[(nome,dir+'/')]
    bc=json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":'https://bardamassa.com.br/'+u} for i,(n,u) in enumerate(trilha)]},ensure_ascii=False)
    cab=head.replace(f'<a href="../{dir}/">',f'<a href="../{dir}/" aria-current="page">')
    ba=barra
    if pede: # nas páginas de evento, o botão dourado do celular leva ao pedido de proposta
        ba,n=re.subn(r'<a class="p"[^>]*>.*?</a>','<a class="p" href="#proposta">Pedir proposta</a>',ba);assert n==1
    h=f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="../favicon.ico" sizes="48x48">
<link rel="icon" href="../icone-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="../icone-180.png">
<script>try{{if(localStorage.getItem('bdm-theme')==='dark')document.documentElement.setAttribute('data-bdm','dark')}}catch(e){{}}if(/github\\.io$/.test(location.hostname)){{var m=document.createElement('meta');m.name='robots';m.content='noindex';document.head.appendChild(m)}}</script>
<link rel="preload" href="../fontes/big-shoulders.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="../fontes/space-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../casa.css?v={V}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Bar da Massa">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://bardamassa.com.br/og-bardamassa.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{bc}</script>{extra}
<style>{css}{EX}</style>
</head>
<body>
<a class="pula" href="#inicio">Pular para o conteúdo</a>
{defs}
{cab}
<main id="inicio" tabindex="-1">
{main}
{visite}
</main>
{ba}
{foot}
<script src="../casa.js?v={V}" data-base="../"></script>
{js}
</body>
</html>
'''
    if pede: h=re.sub(r'href="https://wa\.me/5531983309415\?text=[^"]+"',f'href="{ZAP}"',h)
    os.makedirs(dir,exist_ok=True);open(dir+'/index.html','w').write(h)
ZAP='https://wa.me/5531983309415?text='+quote('Olá! Vi no site e quero fazer um evento no Bar da Massa.\nOcasião: \nData: \nNúmero de pessoas: ')
def faq(l): return '<div class="dv">'+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in l)+'</div>'
# ---- cartões de setor, com a lotação
st=setores
for nome,txt in {'Esplanada':'<b>Até 60 pessoas sentadas.</b> Ao ar livre, com telão externo. Pets são bem-vindos.','Geral':'<b>Até 96 pessoas sentadas.</b> Ao lado do bar, com 14 TVs ao redor e as camisas do Galo nas paredes.','Tribuna':'<b>Até 60 pessoas sentadas.</b> De frente para o telão principal, com mesas para a turma.','Arquibancada':'<b>Até 120 pessoas sentadas.</b> Degraus de estádio, bem de frente para o telão.','Camarote':'<b>Até 44 pessoas sentadas.</b> No alto, com vista exclusiva do telão e 4 TVs só para ele.'}.items():
    st,n=re.subn(rf'(<h4>{nome}</h4><p>).*?(</p>)',rf'\g<1>{txt}\2',st);assert n==1
st,setores=[x.replace('<h4>','<h3>').replace('</h4>','</h3>') for x in (st,setores)] # título logo abaixo do h2 da página
# lotação de cada setor, usada no formulário e no comparador
LUG={'Esplanada':60,'Geral':96,'Tribuna':60,'Arquibancada':120,'Camarote':44}
assert all(f'<b>Até {q} pessoas sentadas.</b>' in st for q in LUG.values())
RES='https://reserva.tagme.com.br/bar-da-massa'
COMBINA='Conte ao nosso time no WhatsApp e combinamos antes da data.'
OC=['Aniversário','Confraternização','Evento de empresa','Jogo com a turma']
def proposta(oc='',fim='à festa'):
    op=''.join(f'<option{" selected" if o==oc else ""}>{o}</option>' for o in OC)
    am=''.join(f'<option>{a}</option>' for a in ['Ainda não sei',*LUG,'A casa toda'])
    return f"""<section class="sc" id="proposta"><div class="w pr">
  <div><p class="eb">Pedir proposta</p><h2>Do primeiro contato {fim}</h2></div>
  <ol class="ps"><li><span><b>Conte a ideia</b>Ocasião, data e número de pessoas.</span></li><li><span><b>Receba a proposta em até 2 dias</b>Nosso time indica o espaço e monta opções de cardápio e bebidas para o seu grupo.</span></li><li><span><b>Garanta a data</b>Com o aceite da proposta e o sinal, o espaço é seu. Aí é só chamar a turma.</span></li></ol>
  <form class="fo" id="fo" action="https://wa.me/5531983309415" target="_blank" novalidate>
    <div class="tt"><label for="f-oc">Ocasião</label><select id="f-oc" required><option value="">Escolha</option>{op}</select><p class="er" id="e-oc" hidden>Escolha a ocasião.</p></div>
    <div><label for="f-dt">Data <i>(se já souber)</i></label><input id="f-dt" type="date"><p class="er" id="e-dt" hidden>Escolha uma data a partir de hoje.</p></div>
    <div><label for="f-pe">Número de pessoas</label><input id="f-pe" type="number" inputmode="numeric" min="1" step="1" required><p class="er" id="e-pe" hidden>Informe quantas pessoas, só com números.</p></div>
    <div class="tt"><label for="f-am">Ambiente</label><select id="f-am">{am}</select><p class="sg" id="f-sg" aria-live="polite" hidden></p></div>
    <div class="tt"><button class="bt o" type="submit"><svg aria-hidden="true"><use href="#i-w"/></svg>Enviar pelo WhatsApp</button><small>O WhatsApp abre com a mensagem pronta, e a proposta chega em até 2 dias. O site não guarda nada.</small></div>
  </form>
</div></section>"""
FJ="""<script>(function(){var f=document.getElementById('fo'),c=function(k){return document.getElementById('f-'+k)};c('dt').min=bdmSite.agora().d;
function erro(k,on){var i=c(k),e=document.getElementById('e-'+k);e.hidden=!on;if(on){i.setAttribute('aria-invalid','true');i.setAttribute('aria-describedby',e.id)}else{i.removeAttribute('aria-invalid');i.removeAttribute('aria-describedby')}return on}
var T={oc:function(){return !c('oc').value},dt:function(){var i=c('dt');return i.validity.badInput||!!i.value&&i.value<bdmSite.agora().d},pe:function(){return !/^[1-9]\\d*$/.test(c('pe').value)}};
Object.keys(T).forEach(function(k){c(k).addEventListener('input',function(){if(c(k).hasAttribute('aria-invalid'))erro(k,T[k]())})});
var L=LUGARES,sg=document.getElementById('f-sg');
function sugere(){var n=/^[1-9]\\d*$/.test(c('pe').value)?+c('pe').value:0,a=c('am').value,k=Object.keys(L).filter(function(x){return L[x]>=n}),t='';
if(n){var q=k.map(function(x){return x+' (até '+L[x]+')'}),de=n>1?'Para '+n+' pessoas sentadas':'Para você';
t=n<=10?'Para um grupo deste tamanho, uma mesa reservada também resolve.':k.length===5?'Qualquer um dos cinco ambientes recebe o seu grupo sentado.':k.length?de+': '+(q.length>1?q.slice(0,-1).join(', ')+' ou '+q[q.length-1]:q[0])+'.':n<=350?de+', dá para juntar ambientes ou ter a casa toda, com mais de 350 lugares.':'Para um grupo deste tamanho, conte a ideia e montamos o formato com você.';
if(L[a]&&L[a]<n)t=(a==='Camarote'?'O ':'A ')+a+' recebe até '+L[a]+' pessoas sentadas. '+t}
sg.hidden=!t;sg.textContent=t}
c('pe').addEventListener('input',sugere);c('am').addEventListener('change',sugere);
document.addEventListener('click',function(e){var a=e.target.closest('[data-oc],[data-am]');if(!a)return;if(a.dataset.oc)c('oc').value=a.dataset.oc;if(a.dataset.am){c('am').value=a.dataset.am;sugere()}});
f.addEventListener('submit',function(e){e.preventDefault();var r=Object.keys(T).filter(function(k){return erro(k,T[k]())});if(r.length){c(r[0]).focus();return}
var d=c('dt').value,m='Olá! Vi no site e quero fazer um evento no Bar da Massa.\\nOcasião: '+c('oc').value+'\\nData: '+(d?d.split('-').reverse().join('/'):'a combinar')+'\\nNúmero de pessoas: '+c('pe').value+'\\nAmbiente: '+c('am').value,a=document.createElement('a');
a.href='https://wa.me/5531983309415?text='+encodeURIComponent(m);a.target='_blank';a.rel='noopener';document.body.appendChild(a);a.click();a.remove()})})()</script>""".replace('LUGARES',json.dumps(LUG,ensure_ascii=False))
def nota(): # nota do Google, lida do programacao.json e atualizada pelo casa.js
    g=json.load(open('programacao.json')).get('google')
    return f'<a class="nt" href="https://share.google/WZ9gRr5jdPyuctLF1" target="_blank" rel="noopener"><span aria-hidden="true">★★★★★</span><b><span data-gn>{g["nota"]}</span> no Google</b><em><span data-gq>{g["avaliacoes"]}</span> avaliações</em></a>' if g else ''
def topo(mg,h1,ld,bts,foto,alt):
    return f"""<section class="w hp">
  <div><p class="mg"><a href="../">Início</a> / {mg}</p><h1>{h1}</h1>
  <p class="ld">{ld}</p>
  <div class="bts">{bts}</div>{nota()}</div>
  <div class="hp-f">{foto.replace('ALT',alt)}</div>
</section>"""
F_PLATEIA='<img src="../img/plateia-900.webp" srcset="../img/plateia-900.webp 900w, ../img/plateia-1600.webp 1600w, ../img/plateia-2200.webp 2200w" sizes="(max-width:820px) 100vw, 55vw" alt="ALT" width="2200" height="1466" fetchpriority="high"><small>Imagem do telão ilustrativa</small>'
F_CHOPP='<img src="../img/happy-hour-900.webp" srcset="../img/happy-hour-480.webp 480w, ../img/happy-hour-900.webp 900w" sizes="(max-width:820px) 100vw, 55vw" alt="ALT" width="900" height="600" fetchpriority="high">'
F_ABERTURA='<img src="../img/abertura-1600.webp" srcset="../img/abertura-1200.webp 1200w, ../img/abertura-1600.webp 1600w, ../img/abertura-2200.webp 2200w" sizes="(max-width:820px) 100vw, 55vw" alt="ALT" width="2200" height="1146" style="object-position:85% 50%" fetchpriority="high"><small>Imagem do telão ilustrativa</small>'
BP='<a class="bt o" href="#proposta">Pedir proposta</a>'
BE='<a class="bt" href="#espacos">Ver os espaços</a>'
BR=f'<a class="bt" href="{RES}" target="_blank" rel="noopener">Reservar mesa</a>'
def cards(l): return '<div class="k3">'+''.join(f'\n    <div><h3>{h}</h3><p>{x}</p>{b}</div>' for h,x,b in l)+'\n  </div>'
def bloco(eb,h2,corpo,cls='sc',id='',lado=''):
    return f'<section class="{cls}"'+(f' id="{id}"' if id else '')+f'><div class="w">\n  <div class="hd"><div><p class="eb">{eb}</p><h2>{h2}</h2></div>'+(f'<p class="in">{lado}</p>' if lado else '')+f'</div>\n  {corpo}\n</div></section>'
def espacos(cls='sc'):
    return bloco('Espaços','Cinco ambientes, do grupo pequeno à casa toda',st+'\n  <p class="ob">Imagem do telão ilustrativa. A disponibilidade muda em dia de jogo do Galo.</p>',cls,'espacos','Toque e veja cada espaço em 360°. Dá para juntar ambientes ou reservar a casa inteira, com mais de 350 lugares.')
JOGO='<p class="ob">Em dia de jogo do Galo, a entrada é por ingresso do setor.</p>'
CAB=('Quantas pessoas cabem?','Sentadas, até 60 na Esplanada, 96 na Geral, 60 na Tribuna, 120 na Arquibancada e 44 no Camarote. A casa toda tem mais de 350 lugares.')
TELAO=('Dá para usar o telão no meu evento?','Dá. Conte ao nosso time o que você quer mostrar e combinamos o formato antes da data.')
KIDS=('Tem espaço para as crianças?','Tem. O Espaço Kids recebe crianças de até 12 anos, sem custo, ou a R$ 29,90 por criança quando houver recreador.<span data-av="k" hidden> <b>Em janeiro, esse valor é isento de segunda a sexta.</b></span> O Arcade tem fliperamas para todas as idades (menores de 10 anos, acompanhados dos pais).')
ACESSO=('O espaço é acessível?','Sim, exceto o Camarote e alguns lugares da Arquibancada.')
ONDE='Na Av. Olegário Maciel, 1516, em Lourdes, Belo Horizonte, na sede histórica do Galo.'
# ---- eventos
ev='\n'.join([
 topo('Eventos','Aniversário, confraternização e eventos em BH','Comemore de frente para um telão de LED de 150 m², em Lourdes. De uma mesa a um setor inteiro, ou a casa toda só para o seu grupo, com cardápio e bebidas no formato que você precisa.',BP+BE,F_PLATEIA,'Espaço para eventos do Bar da Massa, em Belo Horizonte, de frente para o telão'),
 bloco('Por onde começar','Quantos vocês são?',cards([
  ('Uma mesa com a turma','Para comemorar junto, sem fechar um espaço. Escolha o dia e reserve.',BR),
  ('Um setor para o grupo','Um ambiente só de vocês. São cinco, de 44 a 120 pessoas sentadas.',BE),
  ('A casa toda','Mais de 350 lugares, telão de 150 m², 18 TVs 4K e palco para o seu evento.','<a class="bt o" href="#proposta" data-am="A casa toda">Pedir proposta</a>')])+'\n  '+JOGO,'sc al'),
 espacos(),
 bloco('Para a sua ocasião','O que você quer comemorar?',cards([
  ('Aniversário','Reúna a turma em volta da mesa, do palco ou do telão. Tem chopp Brahma, petiscos, drinks e Espaço Kids para as crianças de até 12 anos.','<a class="lk" href="../aniversario/">Aniversário no Bar da Massa</a>'),
  ('Confraternização','Da equipe pequena à festa da firma: escolha um setor só para o grupo e deixe a comida e a bebida combinadas antes.','<a class="lk" href="#proposta" data-oc="Confraternização">Pedir proposta</a>'),
  ('Evento de empresa','Lançamento, encontro com clientes ou convenção, com telão de 150 m², 18 TVs 4K e palco, no coração de Lourdes.','<a class="lk" href="../empresas/">Evento de empresa no Bar da Massa</a>')]),'sc al'),
 proposta(),
 bloco('Dúvidas','Antes de fechar',faq([('Posso reservar só um ambiente?','Pode, e dá para juntar dois ou mais. Conte o número de pessoas e indicamos o melhor.'),CAB,TELAO,
  ('Somos poucos. Preciso fechar um espaço?',f'Não. Para um grupo menor, é só <a class="lk" href="{RES}" target="_blank" rel="noopener">reservar uma mesa</a>. Em dia de jogo do Galo, a entrada é por ingresso do setor.'),KIDS,ACESSO]),'sc al')])
page('eventos','Espaço para aniversário, confraternização e eventos em BH | Bar da Massa','Aniversário, confraternização ou evento de empresa em Lourdes, BH: cinco ambientes, telão de LED de 150 m², cardápio e bebidas para o seu grupo. Peça a proposta.',ev,FJ,pede=True)
# ---- aniversário
an='\n'.join([
 topo('<a href="../eventos/">Eventos</a> / Aniversário','Aniversário em BH com telão de estádio','Chame a turma para comemorar na sede histórica do Galo, em Lourdes. Tem telão de LED de 150 m², chopp Brahma gelado, petiscos e cozinha aberta todos os dias.',BP+BR,F_CHOPP,'Turma brindando com chopp Brahma no Bar da Massa'),
 bloco('Do seu jeito','Mesa, setor ou a casa toda',cards([
  ('Na mesa','Reserve uma mesa e comemore com o cardápio da casa. Na semana do aniversário, reservas acima de 10 pessoas ganham uma <b>torta de cortesia</b>, com 24 horas de antecedência.',BR),
  ('Num setor só de vocês','Cinco ambientes, de 44 a 120 pessoas sentadas, com cardápio e bebidas combinados para o grupo.',BE),
  ('Em dia de jogo','Aniversário com o Galo no telão. A entrada é por ingresso do setor, e cada um garante o seu.','<a class="bt" href="../jogos-do-galo/">Ver os próximos jogos</a>')]),'sc al'),
 bloco('Escolha o dia','O que tem em cada dia',cards([
  ('Segunda a sexta','Happy hour das 16h30 às 19h30, com chopp Brahma em dobro e vinho em taça a R$ 19,90. Não vale em feriados. Em dia de jogo do Galo, só no Campeonato Mineiro.',''),
  ('Sábado','Feijoada no almoço, em buffet liberado com frios, queijos, massas e proteínas.',''),
  ('Domingo e feriado','Buffet premium no almoço, para juntar a família antes ou depois do jogo.','')])+'\n  <p class="ob">A música ao vivo e os jogos de cada dia estão na <a class="lk" href="../#programacao">programação</a>.</p>'),
 espacos('sc al'),
 proposta('Aniversário'),
 bloco('Dúvidas','Antes da festa',faq([
  ('Preciso fechar um espaço?',f'Não. Para um grupo menor, é só <a class="lk" href="{RES}" target="_blank" rel="noopener">reservar uma mesa</a>. Para ter um ambiente só de vocês, peça a proposta.'),
  ('Posso levar bolo ou decoração?',COMBINA),
  ('Dá para mostrar fotos ou vídeo no telão?',TELAO[1]),
  KIDS,
  ('Tem couvert?','Sim, em dias de jogo, eventos especiais e noites com música ao vivo.'),
  ('Onde fica?',ONDE)]),'sc al')])
page('aniversario','Aniversário em BH com telão de estádio | Bar da Massa','Comemore o aniversário em Lourdes, BH, de frente para um telão de LED de 150 m². Reserve uma mesa ou peça proposta de um setor só para a sua turma.',an,FJ,pai=('Eventos','eventos/'),pede=True)
# ---- empresas
nu=re.search(r'<dl class="nu">.*?</dl>',s,re.S)[0]
em='\n'.join([
 topo('<a href="../eventos/">Eventos</a> / Empresas','Evento de empresa em Lourdes, com telão de 150 m²','Lançamento, encontro com clientes, convenção ou a festa da equipe. Um setor só para o grupo ou a casa toda, com cardápio e bebidas combinados antes.',BP+BE,F_ABERTURA,'Salão do Bar da Massa de frente para o telão, pronto para evento de empresa'),
 '<section class="sc al"><div class="w">\n  <div class="hd"><div><p class="eb">Estrutura</p><h2>Tela grande e lugar para todo mundo</h2></div><p class="in">Com palco e cozinha aberta todos os dias, na sede histórica do Galo, em Lourdes.</p></div>\n  '+nu.replace('class="nu"','class="nu" style="margin-bottom:0"')+'\n</div></section>',
 bloco('Formatos','Qual é o encontro?',cards([
  ('Lançamento e convenção','A plateia fica de frente para o telão: a Tribuna e a Arquibancada recebem até 180 pessoas sentadas.','<a class="lk" href="#proposta" data-oc="Evento de empresa">Pedir proposta</a>'),
  ('Encontro com clientes','O Camarote fica no alto, com vista exclusiva do telão, 4 TVs só para ele e até 44 pessoas sentadas.','<a class="lk" href="#proposta" data-oc="Evento de empresa" data-am="Camarote">Pedir proposta do Camarote</a>'),
  ('Confraternização','Da equipe pequena à festa da firma: um setor só para o grupo, com comida e bebida combinadas antes.','<a class="lk" href="#proposta" data-oc="Confraternização">Pedir proposta</a>')])),
 espacos('sc al'),
 proposta('Evento de empresa','ao evento'),
 bloco('Dúvidas','Antes de fechar',faq([CAB,
  ('Dá para usar o telão na apresentação?',TELAO[1]),
  ('E nota fiscal e forma de pagamento?',COMBINA),
  ('Dá para levar a equipe só para almoçar?',f'Dá. De segunda a sexta tem almoço executivo, com buffet liberado, das 11h30 às 15h. Se quiser, <a class="lk" href="{RES}" target="_blank" rel="noopener">reserve a mesa</a>.'),
  ACESSO,('Onde fica?',ONDE)]),'sc al')])
page('empresas','Evento de empresa em Lourdes, com telão de 150 m² | Bar da Massa','Lançamento, convenção, encontro com clientes ou confraternização em Lourdes, BH: telão de LED de 150 m², 18 TVs 4K, palco e mais de 350 lugares.',em,FJ,pai=('Eventos','eventos/'),pede=True)
# ---- jogos
P=json.load(open('programacao.json'));D=['Seg','Ter','Qua','Qui','Sex','Sáb','Dom']
HOJE=str(dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).date())
GALO=[g for g in P['galo'] if g['d']>=HOJE]
def esc(x):
    return '<img src="../img/galo.webp" alt="" width="44" height="44">' if x=='Galo' else f'<img class="ri" src="../{P["times"][x]["l"][0]}" alt="" width="32" height="32">'
def minutos(h): m=re.fullmatch(r'(\d+)h(\d\d)?',h);return int(m[1])*60+int(m[2] or 0)
def time(x): return 'Atlético' if x=='Galo' else x
def linha(g): # mesma linha que o script da página monta
    d=dt.date.fromisoformat(g['d']);tit=f'{time(g["casa"])} x {time(g["fora"])}'
    o=escape(json.dumps({'t':tit,'d':g['d'],'m':minutos(g['h']),'x':'Jogo no telão do Bar da Massa. Confira os ingressos em bardamassa.com.br/jogos-do-galo/'},ensure_ascii=False))
    return f'<tr role="row" data-d="{g["d"]}"><td role="cell">{D[d.weekday()]} {d:%d/%m}<small>{g["h"]}</small></td><td role="cell"><div class="jx"><span class="cf">{esc(g["casa"])}{esc(g["fora"])}</span><div><b>{tit}</b><small>{P["ligas"][g["liga"]]["n"]}, {g.get("det","")}</small></div></div></td><td role="cell">{g.get("local","")}</td><td role="cell"><span class="aj"><button type="button" class="bt" data-ics="{o}" aria-label="Salvar na agenda: {tit}">Salvar na agenda</button></span></td></tr>'
def evento(g): # mesmo modelo de bdmSite.evento, no casa.js
    i=dt.datetime.fromisoformat(g['d'])+dt.timedelta(minutes=minutos(g['h']));f=i+dt.timedelta(minutes=115);S='https://bardamassa.com.br/'
    return {'@type':'Event','name':f'{g["casa"]} x {g["fora"]} no telão do Bar da Massa','description':P['ligas'][g['liga']]['n']+' ao vivo no maior telão de LED indoor da América Latina, em Lourdes, BH.','startDate':f'{i:%Y-%m-%dT%H:%M}:00-03:00','endDate':f'{f:%Y-%m-%dT%H:%M}:00-03:00','eventStatus':'https://schema.org/EventScheduled','eventAttendanceMode':'https://schema.org/OfflineEventAttendanceMode','location':{'@type':'BarOrPub','@id':S+'#bar','name':'Bar da Massa','url':S,'address':{'@type':'PostalAddress','streetAddress':'Av. Olegário Maciel, 1516','addressLocality':'Belo Horizonte','addressRegion':'MG','postalCode':'30180-112','addressCountry':'BR'}},'image':[S+'og-bardamassa.jpg'],'url':S+'jogos-do-galo/','organizer':{'@type':'Organization','name':'Bar da Massa','url':S}}
LD='\n<script type="application/ld+json" id="ldj">'+json.dumps({'@context':'https://schema.org','@graph':[evento(g) for g in GALO]},ensure_ascii=False).replace('</','<\\/')+'</script>'
COMP=[('Esplanada','Ao ar livre, com telão externo de 12 m².','Pets são bem-vindos.'),
 ('Geral','No meio da torcida, ao lado do bar, com 14 TVs ao redor.','As camisas do Galo ficam nas paredes.'),
 ('Tribuna','De frente para o telão principal.','Tem mesas para a turma.'),
 ('Arquibancada','Degraus de estádio, bem de frente para o telão.','Alguns lugares não são acessíveis.'),
 ('Camarote','No alto, com vista exclusiva do telão e 4 TVs só para ele.','Pode ter Open Bar, conforme o jogo. Não é acessível.')]
comp='<table class="tc" role="table"><caption class="sr">Comparação dos cinco setores</caption><thead role="rowgroup"><tr role="row">'+''.join(f'<th role="columnheader" scope="col">{x}</th>' for x in ['Setor','Como é','Lugares sentados','Bom saber'])+'</tr></thead><tbody role="rowgroup">'+''.join(f'<tr role="row"><th role="rowheader" scope="row"><b>{n}</b><a class="lk" href="../tour/#{n.lower()}" aria-label="Ver em 360°: {n}">Ver em 360°</a></th><td role="cell">{a}</td><td role="cell" data-l="Lugares sentados"><span>Até <b>{LUG[n]}</b></span></td><td role="cell" data-l="Bom saber"><span>{b}</span></td></tr>' for n,a,b in COMP)+'</tbody></table>'
jg=f'''<section class="w hp">
  <div><p class="mg"><a href="../">Início</a> / Jogos do Galo</p><h1>Onde assistir ao jogo do Galo em BH</h1>
  <p class="ld">Todos os jogos do Atlético em um telão de LED de 150 m², com arquibancada, chopp Brahma e a Massa reunida na sede histórica do clube, em Lourdes.</p>
  <div class="bts"><a class="bt o" id="gIng" href="#agenda">Ver os próximos jogos</a><a class="bt" href="#setores">Comparar os setores</a></div>{nota()}</div>
  <div class="hp-f"><img src="../img/abertura-1600.webp" srcset="../img/abertura-1200.webp 1200w, ../img/abertura-1600.webp 1600w, ../img/abertura-2200.webp 2200w" sizes="(max-width:820px) 100vw, 55vw" alt="Arquibancada do Bar da Massa de frente para o telão, em Belo Horizonte" width="2200" height="1146" style="object-position:85% 50%" fetchpriority="high"><small>Imagem do telão ilustrativa</small></div>
</section>
<section class="sc al" id="agenda"><div class="w">
  <div class="hd"><div><p class="eb">Agenda do Galo</p><h2>Próximos jogos no telão</h2></div><p class="in">O jogo é no estádio, a torcida é aqui. Horários de Brasília, sujeitos a mudança pela organização do campeonato.</p></div>
  <table class="tb" role="table"><thead role="rowgroup"><tr role="row"><th role="columnheader">Dia e hora</th><th role="columnheader">Jogo</th><th role="columnheader">Estádio</th><th role="columnheader">Ingresso</th></tr></thead><tbody id="tj" role="rowgroup">{''.join(linha(g) for g in GALO)}</tbody></table>
  <p class="ob">Os ingressos de cada jogo entram aqui mesmo. Salve a data na agenda e acompanhe o <a class="lk" href="https://www.instagram.com/bardamassaoficial" target="_blank" rel="noopener">@bardamassaoficial</a>.</p>
  <p class="ob" id="sj" hidden>Os próximos jogos entram aqui assim que forem confirmados. Acompanhe também no <a class="lk" href="https://www.instagram.com/bardamassaoficial" target="_blank" rel="noopener">Instagram</a>.</p>
</div></section>
<section class="sc" id="setores"><div class="w">
  <div class="hd"><div><p class="eb">Setores</p><h2>Escolha de onde você quer ver</h2></div><p class="in">Toque e veja a vista de cada setor em 360°, antes de garantir o seu lugar.</p></div>
  {setores}
  <p class="ob">O que vem no ingresso muda a cada jogo: alguns têm Open Food, e o Camarote pode ter Open Bar. Imagem do telão ilustrativa.</p>
  <div class="hs" style="margin-top:clamp(44px,5vw,88px)"><h3>Qual é o seu lugar?</h3><p>Compare os setores e veja a vista de cada um.</p></div>
  {comp}
</div></section>
<section class="sc al"><div class="w">
  <div class="hd"><div><p class="eb">Dúvidas</p><h2>Antes do apito</h2></div></div>
  {faq([('O Bar da Massa passa todos os jogos do Galo?','Passa, em casa e fora. Em dia de jogo, o Galo tem prioridade em todas as telas.'),
  ('Precisa de ingresso?','Em dia de jogo do Galo, a entrada é por ingresso do setor. A compra abre em <a class="lk" href="https://ingressos.bardamassa.com.br" target="_blank" rel="noopener">ingressos.bardamassa.com.br</a>.'),
  ('Criança paga?','Até 3 anos é isento. De 4 a 9 anos paga 50% do valor. A partir de 10 anos, valor integral.'),
  ('Onde fica?','Na Av. Olegário Maciel, 1516, em Lourdes, Belo Horizonte, na sede histórica do Galo.'),
  ('Dá para levar a turma toda?','Dá. Para grupos e eventos, veja os <a class="lk" href="../eventos/">espaços e como pedir uma proposta</a>.'),
  ('E quando o Galo não joga?','Tem futebol do mundo todo, NBA, NFL, UFC, tênis e Fórmula 1. Veja a <a class="lk" href="../#programacao">programação</a>.')])}
</div></section>'''
js='''<script>(function(){var b=document.getElementById('tj'),S=bdmSite,e=S.esc,W=['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'];
function passou(d,f,n){return d<n.d||(d===n.d&&n.m>=f)}
function vazio(){var n=!b.rows.length;b.parentNode.hidden=n;document.getElementById('sj').hidden=!n}
function im(P,x){var l=x==='Galo'?['img/galo.webp']:(P.times[x]||{}).l;return l?'<img'+(x==='Galo'?'':' class="ri"')+' src="../'+e(l[0])+'" alt="" width="44" height="44">':''}
function acao(g,x){var n=x.n,i=S.mins(g.h),u=S.venda(S.vende(g,x.EV,n));return g.d===n.d&&n.m>=i?'<span class="vv">Ao vivo</span>':u?'<a class="bt o" href="'+e(u)+'" target="_blank" rel="noopener">Comprar ingresso</a>':'<span class="aj">'+(x.leu?'<small>Reservas em breve</small>':'')+S.agendaJogo(g)+'</span>'}
var antes=null;
function pinta(x){var P=x.P,n=x.n,t=function(q){return q==='Galo'?'Atlético':q};if(!P||!P.galo)return;
var l=P.galo.filter(function(g){return !passou(g.d,S.mins(g.h)+S.DURA,n)}),h=l.map(function(g){var p=g.d.split('-');return '<tr role="row" data-d="'+g.d+'"><td role="cell">'+W[new Date(g.d+'T12:00:00Z').getUTCDay()]+' '+p[2]+'/'+p[1]+'<small>'+e(g.h)+'</small></td><td role="cell"><div class="jx"><span class="cf">'+im(P,g.casa)+im(P,g.fora)+'</span><div><b>'+e(t(g.casa)+' x '+t(g.fora))+'</b><small>'+e([(P.ligas[g.liga]||{}).n,g.det].filter(Boolean).join(', '))+'</small></div></div></td><td role="cell">'+e(g.local)+'</td><td role="cell">'+acao(g,x)+'</td></tr>'}).join('');
var v=l.map(function(g){return S.venda(S.vende(g,x.EV,n))}).filter(Boolean)[0],q=document.getElementById('gIng');q.href=v||'#agenda';q.textContent=v?'Comprar ingresso':'Ver os próximos jogos';if(v){q.target='_blank';q.rel='noopener'}else q.removeAttribute('target');
if(h===antes)return;antes=h;b.innerHTML=h;vazio();document.getElementById('ldj').textContent=JSON.stringify({'@context':'https://schema.org','@graph':l.map(function(g){return S.evento(g,P,'https://bardamassa.com.br/jogos-do-galo/')})})}
var n=S.agora();[].slice.call(b.rows).forEach(function(r){if(r.dataset.d<n.d)r.remove()});vazio();
b.addEventListener('error',function(x){x.target.remove()},true);
addEventListener('bdm-dados',function(x){pinta(x.detail)})})()</script>'''
page('jogos-do-galo','Onde assistir ao jogo do Galo em BH | Bar da Massa','Todos os jogos do Atlético em telão de LED de 150 m², com arquibancada e chopp Brahma, em Lourdes, BH. Veja os próximos jogos e escolha o seu setor.',jg,js,LD)
# ---- cardápio: todos os links abrem cardapio/cardapio-bar-da-massa.pdf; /cardapio/ só leva ao PDF
os.makedirs('cardapio',exist_ok=True);open('cardapio/index.html','w').write('''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cardápio | Bar da Massa</title>
<link rel="canonical" href="https://bardamassa.com.br/cardapio/cardapio-bar-da-massa.pdf">
<meta http-equiv="refresh" content="0;url=cardapio-bar-da-massa.pdf">
<script>location.replace('cardapio-bar-da-massa.pdf')</script></head>
<body style="font-family:sans-serif;background:#0f0f0f;color:#fff;text-align:center;padding:40px 20px"><a style="color:#c9a646" href="cardapio-bar-da-massa.pdf">Abrir o cardápio</a></body></html>
''')

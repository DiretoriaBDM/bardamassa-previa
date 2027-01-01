# Gera eventos/index.html e jogos-do-galo/index.html com o visual da página inicial. Rodar na raiz: python3 scripts/paginas.py
import re,json,os
V='20270101'
s=open('index.html').read()
css=re.search(r'<style>(.*?)</style>',s,re.S)[1]
css=css.replace('url(fontes/','url(../fontes/').replace('url(img/','url(../img/')
defs=re.search(r'<svg width="0".*?</defs></svg>',s,re.S)[0]
def rel(h):
    h=re.sub(r'(href|src)="(?!https?:|#|/|data:|\.\./|\./)([^"]+)"',r'\1="../\2"',h)
    h=re.sub(r'href="#(programacao|cardapio|jogos|eventos|visite|duvidas|estrutura)"',r'href="../#\1"',h)
    h=re.sub(r'href="\./','href="../',h)
    return re.sub(r'srcset="([^"]+)"',lambda m:'srcset="'+', '.join('../'+x.strip() for x in m[1].split(','))+'"',h)
head=rel(re.search(r'<header class="casa">.*?</header>',s,re.S)[0]).replace(' aria-current="page"','')
foot=rel(re.search(r'<footer class="rp">.*?</footer>',s,re.S)[0])
barra=rel(re.search(r'<nav class="ba".*?</nav>',s,re.S)[0])
visite=rel(re.search(r'<section class="sc" id="visite">.*?</section>',s,re.S)[0])
setores=rel(re.search(r'<div class="st">.*?\n  </div>',s,re.S)[0])
EX='''
.hp{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:clamp(24px,4vw,80px);align-items:center;padding-top:clamp(28px,3.4vw,64px);padding-bottom:clamp(28px,3.4vw,64px)}
.hp h1{font-size:clamp(46px,5vw,98px);line-height:1}.hp .ld{margin:20px 0 26px}.hp-f{position:relative;border-radius:30px;overflow:hidden;aspect-ratio:3/2}.hp-f img{width:100%;height:100%;object-fit:cover}
.hp-f small{position:absolute;right:14px;bottom:12px;padding:4px 10px;border-radius:999px;background:rgba(12,12,13,.62);color:#fff}
.mg{font-size:15px;color:var(--mt);margin-bottom:16px}.mg a{text-decoration:underline;text-underline-offset:3px}
.k3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(12px,1.4vw,26px)}.k3>*{border:1px solid var(--ln);border-radius:var(--r);background:var(--cd);padding:clamp(22px,2vw,36px)}.k3 h3{font-size:clamp(30px,2.4vw,42px);margin-bottom:10px}.k3 p{color:var(--mt)}
.tb{width:100%;border-collapse:collapse;font-size:clamp(16px,1.2vw,19px)}.tb th{text-align:left;font-size:15px;font-weight:600;color:var(--ot);padding:0 14px 12px 0}.tb td{padding:18px 14px 18px 0;border-top:1px solid var(--l2);vertical-align:top}.tb td:first-child{font-weight:700;white-space:nowrap}.tb td small{display:block;font-size:14px;color:var(--mt);font-weight:400}
.st p b{color:var(--fg)}
.cf{display:inline-flex;align-items:center;gap:8px;margin-right:14px;vertical-align:middle}.cf img{width:44px;height:44px;object-fit:contain}.cf img.ri{width:32px;height:32px;filter:grayscale(1)}.tb td:nth-child(2){display:flex;align-items:center}.tb td:nth-child(2) .cf{flex:none}
@media (max-width:820px){.hp{grid-template-columns:minmax(0,1fr)}.hp-f{border-radius:24px;order:-1}.hp .bts{display:grid}.k3{grid-template-columns:minmax(0,1fr)}.tb td{padding:14px 8px 14px 0}.tb td:nth-child(3),.tb th:nth-child(3){display:none}.cf{margin-right:10px;gap:4px}.cf img{width:32px;height:32px}.cf img.ri{width:24px;height:24px}}
'''
def page(dir,title,desc,og,main,js=''):
    url=f'https://bardamassa.com.br/{dir}/'
    nome=re.sub(r' \|.*','',title)
    bc=json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Bar da Massa","item":"https://bardamassa.com.br/"},{"@type":"ListItem","position":2,"name":nome,"item":url}]},ensure_ascii=False)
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
<link rel="stylesheet" href="../casa.css?v=20261230b">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Bar da Massa">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://bardamassa.com.br/og-bardamassa.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{bc}</script>
<style>{css}{EX}</style>
</head>
<body>
{defs}
{head}
<main id="inicio">
{main}
{visite}
</main>
{barra}
{foot}
<script src="../casa.js?v=20261230b" data-base="../"></script>
{js}
</body>
</html>
'''
    if 'eventos'==dir: h=h.replace(ZG,ZAP)
    os.makedirs(dir,exist_ok=True);open(dir+'/index.html','w').write(h)
ZG=re.search(r'https://wa\.me/5531983309415\?text=[^"]+',s)[0]
from urllib.parse import quote
ZAP='https://wa.me/5531983309415?text='+quote('Olá! Vi no site e quero fazer um evento no Bar da Massa.\nOcasião: \nData: \nNúmero de pessoas: ')
def faq(l): return '<div class="dv">'+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in l)+'</div>'
# ---- eventos
st=setores
for nome,txt in {'Esplanada':'<b>Até 60 pessoas sentadas.</b> Ao ar livre, com telão externo. Pets são bem-vindos.','Geral':'<b>Até 96 pessoas sentadas.</b> Ao lado do bar, com 14 TVs ao redor e as camisas do Galo nas paredes.','Tribuna':'<b>Até 60 pessoas sentadas.</b> De frente para o telão principal, com mesas para a turma.','Arquibancada':'<b>Até 120 pessoas sentadas.</b> Degraus de estádio, bem de frente para o telão.','Camarote':'<b>Até 44 pessoas sentadas.</b> No alto, com vista exclusiva do telão e 4 TVs só para ele.'}.items():
    st,n=re.subn(rf'(<h4>{nome}</h4><p>).*?(</p>)',rf'\g<1>{txt}\2',st);assert n==1
bt=f'<a class="bt o" href="{ZAP}" target="_blank" rel="noopener"><svg><use href="#i-w"/></svg>Pedir proposta no WhatsApp</a>'
ev=f'''<section class="w hp">
  <div><p class="mg"><a href="../">Início</a> / Eventos</p><h1>Aniversário, confraternização e eventos em BH</h1>
  <p class="ld">Comemore de frente para um telão de LED de 150 m², em Lourdes. De uma mesa a um setor inteiro, ou a casa toda só para o seu grupo, com cardápio e bebidas no formato que você precisa.</p>
  <div class="bts">{bt}<a class="bt" href="#espacos">Ver os espaços</a></div></div>
  <div class="hp-f"><img src="../img/plateia-900.webp" srcset="../img/plateia-900.webp 900w, ../img/plateia-1600.webp 1600w, ../img/plateia-2200.webp 2200w" sizes="(max-width:820px) 100vw, 55vw" alt="Espaço para eventos do Bar da Massa, em Belo Horizonte, de frente para o telão" width="2200" height="1466" fetchpriority="high"><small>Imagem do telão ilustrativa</small></div>
</section>
<section class="sc al"><div class="w">
  <div class="hd"><div><p class="eb">Para a sua ocasião</p><h2>O que você quer comemorar?</h2></div></div>
  <div class="k3">
    <div><h3>Aniversário</h3><p>Reúna a turma em volta da mesa, do palco ou do telão. Tem chopp Brahma, petiscos, drinks e Espaço Kids para as crianças de até 12 anos.</p></div>
    <div><h3>Confraternização</h3><p>Da equipe pequena à festa da firma: escolha um setor só para o grupo e deixe a comida e a bebida combinadas antes.</p></div>
    <div><h3>Evento de empresa</h3><p>Lançamento, encontro com clientes ou convenção, com telão de 150 m², 18 TVs 4K e palco, no coração de Lourdes.</p></div>
  </div>
</div></section>
<section class="sc" id="espacos"><div class="w">
  <div class="hd"><div><p class="eb">Espaços</p><h2>Cinco ambientes, do grupo pequeno à casa toda</h2></div><p class="in">Toque e veja cada espaço em 360°. Dá para juntar ambientes ou reservar a casa inteira, com mais de 350 lugares.</p></div>
  {st}
  <p class="ob">Imagem do telão ilustrativa. A disponibilidade muda em dia de jogo do Galo.</p>
</div></section>
<section class="sc al"><div class="w">
  <div class="hd"><div><p class="eb">Como funciona</p><h2>Do primeiro contato à festa</h2></div></div>
  <div class="k3">
    <div><h3>1. Conte a ideia</h3><p>Mande no WhatsApp a ocasião, a data e o número de pessoas.</p></div>
    <div><h3>2. Receba a proposta</h3><p>Nosso time indica o espaço e monta opções de cardápio e bebidas para o seu grupo.</p></div>
    <div><h3>3. Garanta a data</h3><p>Com o aceite da proposta e o sinal, o espaço é seu. Aí é só chamar a turma.</p></div>
  </div>
  <div class="bts" style="margin-top:32px">{bt}</div>
</div></section>
<section class="sc"><div class="w">
  <div class="hd"><div><p class="eb">Dúvidas</p><h2>Antes de fechar</h2></div></div>
  {faq([('Posso reservar só um ambiente?','Pode, e dá para juntar dois ou mais. Conte o número de pessoas e indicamos o melhor.'),
  ('Quantas pessoas cabem?','Sentadas, até 60 na Esplanada, 96 na Geral, 60 na Tribuna, 120 na Arquibancada e 44 no Camarote. A casa toda tem mais de 350 lugares.'),
  ('Dá para usar o telão no meu evento?','Dá. Conte ao nosso time o que você quer mostrar e combinamos o formato antes da data.'),
  ('Somos poucos. Preciso fechar um espaço?','Não. Para um grupo menor, é só <a class="lk" href="https://reserva.tagme.com.br/bar-da-massa" target="_blank" rel="noopener">reservar uma mesa</a>. Em dia de jogo do Galo, a entrada é por ingresso do setor.'),
  ('Tem espaço para as crianças?','Tem. O Espaço Kids recebe crianças de até 12 anos, e o Arcade tem fliperamas para todas as idades (menores de 10 anos, acompanhados dos pais).'),
  ('O espaço é acessível?','Sim, exceto o Camarote e alguns lugares da Arquibancada.')])}
</div></section>'''
page('eventos','Espaço para aniversário, confraternização e eventos em BH | Bar da Massa','Aniversário, confraternização ou evento de empresa em Lourdes, BH: cinco ambientes, telão de LED de 150 m², cardápio e bebidas para o seu grupo. Peça a proposta.','',ev)
# ---- jogos
P=json.load(open('programacao.json'));D=['Seg','Ter','Qua','Qui','Sex','Sáb','Dom']
import datetime as dt
def esc(x):
    return '<img src="../img/galo.webp" alt="" width="44" height="44">' if x=='Galo' else f'<img class="ri" src="../{P["times"][x]["l"][0]}" alt="" width="32" height="32">'
def linha(g):
    d=dt.date.fromisoformat(g['d']);a=lambda x:'Atlético' if x=='Galo' else x
    return f'<tr data-d="{g["d"]}"><td>{D[d.weekday()]} {d:%d/%m}<small>{g["h"]}</small></td><td><span class="cf">{esc(g["casa"])}{esc(g["fora"])}</span><div><b>{a(g["casa"])} x {a(g["fora"])}</b><small>{P["ligas"][g["liga"]]["n"]}, {g.get("det","")}</small></div></td><td>{g.get("local","")}</td></tr>'
jg=f'''<section class="w hp">
  <div><p class="mg"><a href="../">Início</a> / Jogos do Galo</p><h1>Onde assistir ao jogo do Galo em BH</h1>
  <p class="ld">Todos os jogos do Atlético em um telão de LED de 150 m², com arquibancada, chopp Brahma e a Massa reunida na sede histórica do clube, em Lourdes.</p>
  <div class="bts"><a class="bt o" href="../#jogos">Garantir meu lugar</a><a class="bt" href="#agenda">Próximos jogos</a></div></div>
  <div class="hp-f"><img src="../img/abertura-1600.webp" srcset="../img/abertura-1200.webp 1200w, ../img/abertura-1600.webp 1600w, ../img/abertura-2200.webp 2200w" sizes="(max-width:820px) 100vw, 55vw" alt="Arquibancada do Bar da Massa de frente para o telão, em Belo Horizonte" width="2200" height="1146" style="object-position:85% 50%" fetchpriority="high"><small>Imagem do telão ilustrativa</small></div>
</section>
<section class="sc al" id="agenda"><div class="w">
  <div class="hd"><div><p class="eb">Agenda do Galo</p><h2>Próximos jogos no telão</h2></div><p class="in">O jogo é no estádio, a torcida é aqui. Horários de Brasília, sujeitos a mudança pela organização do campeonato.</p></div>
  <table class="tb"><thead><tr><th>Dia e hora</th><th>Jogo</th><th>Estádio</th></tr></thead><tbody id="tj">{''.join(linha(g) for g in P['galo'] if g['d']>='2027-01-01')}</tbody></table>
  <p class="ob" id="sj" hidden>Os próximos jogos entram aqui assim que forem confirmados. Acompanhe também no <a class="lk" href="https://www.instagram.com/bardamassaoficial" target="_blank" rel="noopener">Instagram</a>.</p>
</div></section>
<section class="sc"><div class="w">
  <div class="hd"><div><p class="eb">Setores</p><h2>Escolha de onde você quer ver</h2></div><p class="in">Toque e veja a vista de cada setor em 360°, antes de garantir o seu lugar.</p></div>
  {setores}
  <p class="ob">O que vem no ingresso muda a cada jogo: alguns têm Open Food, e o Camarote pode ter Open Bar. Imagem do telão ilustrativa.</p>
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
js='''<script>(function(){var b=document.getElementById('tj');if(!b)return;
function hoje(){var p=new Intl.DateTimeFormat('en-CA',{timeZone:'America/Sao_Paulo'}).format(new Date());return p}
function limpa(){var n=0;b.querySelectorAll('tr').forEach(function(t){if(t.dataset.d<hoje())t.remove();else n++});b.parentNode.hidden=!n;document.getElementById('sj').hidden=!!n}
limpa();fetch('../programacao.json?t='+Math.floor(Date.now()/36e5)).then(function(r){return r.json()}).then(function(P){
var W=['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'],a=function(x){return x==='Galo'?'Atlético':x};if(!P.galo)return;b.textContent='';
P.galo.forEach(function(g){var t=b.insertRow(),p=g.d.split('-');t.dataset.d=g.d;
function im(x){var i=new Image(),l=x==='Galo'?'img/galo.webp':((P.times[x]||{}).l||[])[0];if(!l)return null;i.src='../'+l;i.alt='';if(x!=='Galo')i.className='ri';return i}
function c(x,y,f){var q=t.insertCell(),d=q;if(f){var z=document.createElement('span');z.className='cf';[g.casa,g.fora].forEach(function(n){var i=im(n);if(i)z.appendChild(i)});q.appendChild(z);d=document.createElement('div');q.appendChild(d)}var e=f?document.createElement('b'):document.createTextNode(x);if(f)e.textContent=x;d.appendChild(e);if(y){var s=document.createElement('small');s.textContent=y;d.appendChild(s)}}
c(W[new Date(g.d+'T12:00:00').getDay()]+' '+p[2]+'/'+p[1],g.h);c(a(g.casa)+' x '+a(g.fora),[(P.ligas[g.liga]||{}).n,g.det].filter(Boolean).join(', '),1);c(g.local||'')});limpa()}).catch(function(){})})()</script>'''
page('jogos-do-galo','Onde assistir ao jogo do Galo em BH | Bar da Massa','Todos os jogos do Atlético em telão de LED de 150 m², com arquibancada e chopp Brahma, em Lourdes, BH. Veja os próximos jogos e escolha o seu setor.','',jg,js)

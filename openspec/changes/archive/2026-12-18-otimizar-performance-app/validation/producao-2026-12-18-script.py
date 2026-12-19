"""Medição reduzida no site publicado (otimizar-performance-app, 18/12/2026). Sem nomes, tokens ou conteúdo.
A conta de teste vem de um arquivo local fora do repositório (../contas/contas-teste.json), nunca versionado."""
import json, statistics, sys, time
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
D=json.load(open('../contas/contas-teste.json',encoding='utf-8'))
U='https://codeboxds.netlify.app'
SAMPLES=int(sys.argv[1]) if len(sys.argv)>1 else 3
PAUSE=20
J=[('home-anonima',False,'/','.home-spotlight img, .catalog-rail img'),
   ('home',True,'/','.home-spotlight img, .catalog-rail img'),
   ('ficha-obra',True,'/obra/278','h1, h2'),
   ('feed',True,'/feed','article, .empty-state'),
   ('biblioteca',True,'/biblioteca','main'),
   ('listas',True,'/listas','main'),
   ('perfil',True,'/conta','.activity-card, .empty-state'),
   ('comunidade',True,'/comunidade','main')]
READY="""(sel)=>{ if(!document.querySelector(sel)) return false; return !/Carregando/i.test(document.body.innerText); }"""
WARN="""()=>/Muitas solicita|Não foi possível conectar/i.test(document.body.innerText)"""
def svc(u):
    h=urlsplit(u).hostname or ''
    if 'netlify.app' in h: return 'app'
    if 'onrender.com' in h: return 'backend'
    for k in ('tmdb','cloudinary','openlibrary','kitsu'):
        if k in h: return k
    return 'outros'
res=[]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, channel='chrome')
    for vp,w,h in [('desktop',1440,900),('celular',390,844)]:
        for logged in (False,True):
            ctx=b.new_context(viewport={'width':w,'height':h}); pg=ctx.new_page()
            cdp=ctx.new_cdp_session(pg); cdp.send('Network.enable')
            if logged:
                pg.goto(U+'/login',wait_until='domcontentloaded',timeout=90000); time.sleep(3)
                pg.fill('input[name=email]',list(D['contas'].values())[0]['email']); pg.fill('input[name=password]',D['password'])
                pg.click('button[type=submit]'); pg.wait_for_function("()=>!location.pathname.startsWith('/login')",timeout=60000); time.sleep(PAUSE)
            for name,need,route,sel in J:
                if need!=logged: continue
                for cache in ('vazio','aquecido'):
                    for i in range(SAMPLES):
                        if cache=='vazio': cdp.send('Network.clearBrowserCache')
                        reqs=[]; hnd=lambda r: reqs.append(svc(r.url)); pg.on('request',hnd)
                        t=time.perf_counter(); ok=True
                        try:
                            pg.goto(U+route,wait_until='commit',timeout=60000)
                            pg.wait_for_function(READY,arg=sel,timeout=45000,polling=100)
                        except Exception: ok=False
                        ms=round((time.perf_counter()-t)*1000); warn=pg.evaluate(WARN)
                        pg.remove_listener('request',hnd)
                        res.append(dict(jornada=name,viewport=vp,cache=cache,ms=ms,pronto=ok,aviso=warn,
                                        requests={k:reqs.count(k) for k in set(reqs)}))
                        print(name,vp,cache,ms,ok,warn,flush=True)
                        time.sleep(PAUSE)
            ctx.close()
    b.close()
json.dump(res,open('perf_prod_resultado.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
print('FIM')

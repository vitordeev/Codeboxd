"""Linha de base de performance (otimizar-performance-app 1.3), somente leitura.

Mede tempo até a tela ficar pronta, requisições por domínio e tráfego WebSocket.
Não registra nomes, conteúdo, cookies ou tokens. As chamadas Python do servidor
ao Xano não são visíveis ao navegador e não são contadas aqui.
"""
import json
import statistics
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

D = Path(__file__).parent
B = 'http://localhost:3030'
SAMPLES = int(sys.argv[1]) if len(sys.argv) > 1 else 5
ONLY = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
OUT = sys.argv[3] if len(sys.argv) > 3 else 'baseline-resultado.json'
PAUSE = 10

# (jornada, perfil, rota, seletor que indica conteúdo pronto)
JOURNEYS = [
    ('home-anonima', None, '/', '.home-spotlight img, .catalog-rail img'),
    ('home', 'perfil-teste', '/', '.home-spotlight img, .catalog-rail img'),
    ('ficha-obra', 'perfil-teste', '/obra/{media_id}', 'h1, h2'),
    ('feed', 'perfil-teste', '/feed', 'article, .empty-state'),
    ('biblioteca', 'perfil-teste', '/biblioteca', 'main'),
    ('listas', 'perfil-teste', '/listas', 'main'),
    ('perfil', 'perfil-teste', '/conta', '.activity-card, .empty-state'),
    ('comunidade', 'perfil-teste', '/comunidade', 'main'),
    ('admin-dashboard', 'perfil-admin', '/admin', 'main'),
    ('admin-usuarios', 'perfil-admin', '/admin/users', 'article, li, .admin-user-card, main'),
    ('admin-filmes', 'perfil-admin', '/admin/catalog/movies', 'img, main'),
]
VIEWPORTS = [('desktop', 1440, 900), ('celular', 390, 844)]

READY_JS = """(sel) => {
  if (!document.querySelector(sel)) return false;
  const t = document.body.innerText;
  return !/Carregando/i.test(t);
}"""


def service(url):
    host = urlsplit(url).hostname or ''
    if host in ('localhost', '127.0.0.1'):
        return 'app'
    if 'tmdb' in host:
        return 'tmdb'
    if 'cloudinary' in host:
        return 'cloudinary'
    if 'xano' in host:
        return 'xano'
    if 'openlibrary' in host or 'archive.org' in host:
        return 'openlibrary'
    if 'kitsu' in host or 'jikan' in host or 'myanimelist' in host:
        return 'anime'
    return 'outros'


def measure(page, cdp, url, selector, cold):
    reqs, ws = {}, {'frames_in': 0, 'bytes_in': 0, 'frames_out': 0}
    statuses = {'429': 0, '5xx': 0}

    def on_req(r):
        k = service(r.url)
        reqs[k] = reqs.get(k, 0) + 1

    def on_resp(r):
        if r.status == 429:
            statuses['429'] += 1
        elif r.status >= 500:
            statuses['5xx'] += 1

    def on_ws(w):
        def recv(payload):
            ws['frames_in'] += 1
            ws['bytes_in'] += len(payload) if payload else 0
        w.on('framereceived', recv)
        w.on('framesent', lambda _: ws.__setitem__('frames_out', ws['frames_out'] + 1))

    page.on('request', on_req)
    page.on('response', on_resp)
    page.on('websocket', on_ws)
    if cold:
        cdp.send('Network.clearBrowserCache')
    t0 = time.perf_counter()
    page.goto(url, wait_until='commit')
    ok = True
    try:
        page.wait_for_function(READY_JS, arg=selector, timeout=45000, polling=100)
    except Exception:
        ok = False
    elapsed = time.perf_counter() - t0
    page.wait_for_timeout(1500)  # captura chamadas tardias da mesma tela
    page.remove_listener('request', on_req)
    page.remove_listener('response', on_resp)
    page.remove_listener('websocket', on_ws)
    return {'ms': round(elapsed * 1000), 'ok': ok, 'reqs': reqs, 'ws': ws, **statuses}


def summarize(samples):
    ms = [s['ms'] for s in samples if s['ok']]
    agg = {}
    for s in samples:
        for k, v in s['reqs'].items():
            agg.setdefault(k, []).append(v)
    return {
        'amostras': len(samples), 'falhas': sum(not s['ok'] for s in samples),
        'mediana_ms': round(statistics.median(ms)) if ms else None, 'pior_ms': max(ms) if ms else None,
        'reqs_mediana': {k: statistics.median(v) for k, v in agg.items()},
        'ws_frames_in_mediana': statistics.median([s['ws']['frames_in'] for s in samples]),
        'ws_kb_in_mediana': round(statistics.median([s['ws']['bytes_in'] for s in samples]) / 1024, 1),
        'http_429': sum(s['429'] for s in samples), 'http_5xx': sum(s['5xx'] for s in samples),
    }


def main():
    media_id = (D / 'media_id_baseline.txt').read_text().strip()
    results = []
    with sync_playwright() as p:
        for profile in [None, 'perfil-teste', 'perfil-admin']:
            journeys = [j for j in JOURNEYS if j[1] == profile and (ONLY is None or j[0] in ONLY)]
            if not journeys:
                continue
            if profile:
                ctx = p.chromium.launch_persistent_context(str(D / profile), channel='chrome', headless=True)
            else:
                browser = p.chromium.launch(channel='chrome', headless=True)
                ctx = browser.new_context()
            for name, _, route, selector in journeys:
                url = B + route.format(media_id=media_id)
                for vname, w, h in VIEWPORTS:
                    cold_s, warm_s = [], []
                    for i in range(SAMPLES):
                        page = ctx.new_page()
                        page.set_viewport_size({'width': w, 'height': h})
                        cdp = ctx.new_cdp_session(page)
                        cold_s.append(measure(page, cdp, url, selector, cold=True))
                        time.sleep(PAUSE / 2)
                        warm_s.append(measure(page, cdp, url, selector, cold=False))
                        page.close()
                        time.sleep(PAUSE)
                    for cache, s in (('vazio', cold_s), ('aquecido', warm_s)):
                        row = {'jornada': name, 'dispositivo': vname, 'cache': cache, **summarize(s)}
                        results.append(row)
                        print(json.dumps(row, ensure_ascii=True), flush=True)
            ctx.close()
    (D / OUT).write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf-8')
    print('FIM', flush=True)


if __name__ == '__main__':
    main()

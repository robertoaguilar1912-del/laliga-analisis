"""Diagnóstico de FotMob (2 dic 2026): desde el 30 nov 'matches?date=' no trae partidos. Prueba variantes de la dirección
y escribe solo códigos HTTP, tipo de contenido, tamaño y claves de primer nivel (nada de cuentas ni claves)."""
import json, requests
from datetime import datetime, timezone
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'}
hoy = datetime.now(timezone.utc).strftime('%Y%m%d')
pruebas = [
    ('data/matches', 'https://www.fotmob.com/api/data/matches', {'date': hoy}),
    ('data/matches+tz', 'https://www.fotmob.com/api/data/matches', {'date': hoy, 'timezone': 'UTC', 'ccode3': 'USA'}),
    ('matches', 'https://www.fotmob.com/api/matches', {'date': hoy}),
    ('matches+tz', 'https://www.fotmob.com/api/matches', {'date': hoy, 'timezone': 'UTC', 'ccode3': 'USA'}),
    ('data/leagues 87', 'https://www.fotmob.com/api/data/leagues', {'id': 87}),
    ('leagues 87', 'https://www.fotmob.com/api/leagues', {'id': 87}),
]
out = []
for nombre, url, params in pruebas:
    for h in ({}, {'Referer': 'https://www.fotmob.com/', 'Accept': 'application/json'}):
        try:
            r = requests.get(url, params=params, headers={**UA, **h}, timeout=30)
            ct = r.headers.get('content-type', '')
            info = {'prueba': nombre, 'cabeceras_extra': bool(h), 'http': r.status_code, 'tipo': ct[:40], 'bytes': len(r.content)}
            if 'json' in ct:
                j = r.json()
                info['claves'] = list(j.keys())[:12] if isinstance(j, dict) else type(j).__name__
                if isinstance(j, dict) and 'leagues' in j:
                    info['ligas'] = len(j['leagues'] or [])
            else:
                info['inicio'] = r.text[:120]
        except Exception as e:
            info = {'prueba': nombre, 'error': repr(e)[:150]}
        print(info, flush=True)
        out.append(info)
json.dump(out, open('../data/raw/fotmob_diag.json', 'w'), indent=1, ensure_ascii=False)

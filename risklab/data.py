"""Carga de CSV y descarga opcional de la serie oficial."""
import csv, io, json, math, urllib.request
from datetime import date, datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SERIES='PD04638PD'
MONTHS={'ene':1,'feb':2,'mar':3,'abr':4,'may':5,'jun':6,'jul':7,'ago':8,'set':9,'sep':9,'oct':10,'nov':11,'dic':12}

def parse_csv(content):
    reader=csv.DictReader(io.StringIO(content.lstrip('\ufeff')))
    if not reader.fieldnames or not {'fecha','tipo_cambio'} <= set(reader.fieldnames):
        raise ValueError('CSV requerido: columnas fecha,tipo_cambio (AAAA-MM-DD y decimal con punto).')
    result={}; skipped=0
    for row in reader:
        try:
            day=date.fromisoformat(row['fecha'].strip()).isoformat()
            value=float(row['tipo_cambio'])
            if not math.isfinite(value) or not 0.01 <= value <= 1000: raise ValueError()
        except (ValueError,TypeError,AttributeError):
            skipped+=1; continue
        if day in result: raise ValueError('Fecha duplicada: '+day)
        result[day]=value
    if len(result)<30: raise ValueError('Se necesitan al menos 30 cotizaciones válidas.')
    return sorted(result.items()),skipped


def parse_period(name):
    try: return date.fromisoformat(name).isoformat()
    except ValueError: pass
    s=name.replace('.','').replace('-','').replace(' ','')
    return date(int(s[5:])+ (2000 if len(s[5:])==2 else 0),MONTHS[s[2:5].lower()],int(s[:2])).isoformat()


def fetch_bcrp(start='2020-01-01',end='2025-12-31'):
    """Consulta por año, omite n.d.; devuelve CSV normalizado. Requiere internet."""
    a=date.fromisoformat(start); b=date.fromisoformat(end)
    if a>b or b.year-a.year>20: raise ValueError('Rango inválido (máximo 21 años calendario).')
    rows=[]
    for year in range(a.year,b.year+1):
        lo=max(a,date(year,1,1)); hi=min(b,date(year,12,31))
        url=f'https://estadisticas.bcrp.gob.pe/estadisticas/series/api/{SERIES}/json/{lo}/{hi}/esp'
        req=urllib.request.Request(url,headers={'User-Agent':'RiskLab-Peru/1.0 (academic project)'})
        with urllib.request.urlopen(req,timeout=25) as response: payload=json.load(response)
        for p in payload['periods']:
            try:
                v=float(p['values'][0]); d=parse_period(p['name'])
                if math.isfinite(v) and 0.01<=v<=1000: rows.append((d,v))
            except (ValueError,KeyError,TypeError): continue
    out=io.StringIO(); w=csv.writer(out); w.writerow(['fecha','tipo_cambio']); w.writerows(sorted(set(rows)))
    parse_csv(out.getvalue()); return out.getvalue()

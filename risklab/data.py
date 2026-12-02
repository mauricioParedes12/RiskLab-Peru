"""Carga de CSV y descarga opcional de la serie oficial."""
import csv, io, json, math, re, urllib.request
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
    name = str(name).strip()
    try:
        return date.fromisoformat(name).isoformat()
    except ValueError:
        pass
    for fmt in ('%d/%m/%Y', '%d-%m-%Y', '%d/%m/%y', '%d-%m-%y'):
        try:
            return datetime.strptime(name, fmt).date().isoformat()
        except ValueError:
            pass
    m = re.fullmatch(r'(\d{1,2})[.\s/-]*([a-zA-Z]{3})[.\s/-]*(\d{2}|\d{4})', name)
    if not m:
        raise ValueError('Fecha no reconocida: ' + name)
    day, month, year = m.groups()
    year = int(year)
    if len(m.group(3)) == 2:
        year += 1900 if year >= 97 else 2000
    months = {**MONTHS, 'jan':1, 'apr':4, 'aug':8, 'dec':12}
    if month.lower() not in months:
        raise ValueError('Mes no reconocido: ' + month)
    return date(year, months[month.lower()], int(day)).isoformat()


def _decode(raw):
    try:
        return raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        return raw.decode('cp1252')


def _rate(value):
    v = float(str(value).strip().replace(',', '.'))
    if not math.isfinite(v) or not 0.01 <= v <= 1000:
        raise ValueError('Cotización inválida')
    return v


def _csv_rows(content):
    if content.lstrip().startswith('<'):
        raise ValueError('El contenido es HTML, no CSV.')
    # BCRP exporta fecha y valor; admite delimitadores comunes de Excel.
    candidates = []
    for delimiter in (',', ';', '\t'):
        rows = []
        for row in csv.reader(io.StringIO(content), delimiter=delimiter):
            if len(row) != 2:
                continue
            try:
                rows.append((parse_period(row[0]), _rate(row[1])))
            except (ValueError, TypeError):
                continue
        candidates.append(rows)
    rows = max(candidates, key=len)
    if not rows:
        raise ValueError('No se encontraron fechas y cotizaciones en dos columnas. Descargue únicamente PD04638PD.')
    return rows


def _normalized(rows, start, end):
    result = {}
    for day, value in rows:
        if start.isoformat() <= day <= end.isoformat():
            if day in result and result[day] != value:
                raise ValueError('Cotizaciones contradictorias para ' + day)
            result[day] = value
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(['fecha', 'tipo_cambio'])
    writer.writerows(sorted(result.items()))
    content = out.getvalue()
    parse_csv(content)
    return content


def import_bcrp_csv(path, start='2020-01-01', end='2025-12-31'):
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    if a > b:
        raise ValueError('Rango inválido.')
    return _normalized(_csv_rows(_decode(Path(path).read_bytes())), a, b)


def fetch_bcrp(start='2020-01-01',end='2025-12-31'):
    """Consulta anual JSON/CSV; no genera datos ni acepta años vacíos."""
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    if a > b or b.year-a.year > 20:
        raise ValueError('Rango inválido (máximo 21 años calendario).')
    rows = []
    for year in range(a.year,b.year+1):
        lo, hi = max(a,date(year,1,1)), min(b,date(year,12,31))
        errors = []
        for fmt in ('json', 'csv'):
            url = f'https://estadisticas.bcrp.gob.pe/estadisticas/series/api/{SERIES}/{fmt}/{lo}/{hi}/esp'
            req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0', 'Accept':'application/json,text/csv,*/*'})
            try:
                with urllib.request.urlopen(req,timeout=25) as response:
                    content = _decode(response.read())
                if fmt == 'json':
                    payload = json.loads(content)
                    chunk = []
                    for p in payload['periods']:
                        try:
                            chunk.append((parse_period(p['name']), _rate(p['values'][0])))
                        except (ValueError, KeyError, TypeError, IndexError):
                            continue
                else:
                    chunk = _csv_rows(content)
                chunk = [(d,v) for d,v in chunk if lo.isoformat() <= d <= hi.isoformat()]
                if not chunk:
                    raise ValueError('La respuesta no contiene cotizaciones válidas del periodo.')
                rows.extend(chunk)
                break
            except (OSError, ValueError, KeyError, TypeError) as exc:
                errors.append(f'{fmt}: {exc}')
        else:
            raise ValueError(f'No se pudo descargar {year}. ' + ' | '.join(errors) + '. Utilice --from-csv con el archivo oficial descargado manualmente.')
    return _normalized(rows, a, b)

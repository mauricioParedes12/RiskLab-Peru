"""Descarga o normaliza el CSV oficial BCRP PD04638PD."""
import argparse
from pathlib import Path
from risklab.data import ROOT, fetch_bcrp, import_bcrp_csv, parse_csv


def main():
    p = argparse.ArgumentParser(description='Serie BCRP PD04638PD: TC interbancario venta')
    p.add_argument('--start', default='2020-01-01')
    p.add_argument('--end', default='2025-12-31')
    p.add_argument('--out', type=Path, default=ROOT/'data/tipo_cambio_bcrp.csv')
    p.add_argument('--from-csv', type=Path, help='CSV oficial de la serie PD04638PD descargado manualmente')
    a = p.parse_args()
    try:
        content = import_bcrp_csv(a.from_csv, a.start, a.end) if a.from_csv else fetch_bcrp(a.start, a.end)
        rows, _ = parse_csv(content)
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(content, encoding='utf-8')
    except (OSError, ValueError) as exc:
        p.exit(1, f'Error: {exc}\nDescarga manual: https://estadisticas.bcrp.gob.pe/estadisticas/series/diarias/tipo-de-cambio-nominal\n')
    print('Guardado:', a.out)
    print(f'Cotizaciones: {len(rows)} | Primera: {rows[0]} | Última: {rows[-1]}')
    if a.from_csv:
        print('Origen: archivo local indicado por el usuario. Verifique que sea PD04638PD y cubra el periodo solicitado.')


if __name__ == '__main__':
    main()

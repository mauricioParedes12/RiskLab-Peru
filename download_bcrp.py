import argparse
from pathlib import Path
from risklab.data import fetch_bcrp,ROOT
p=argparse.ArgumentParser(description='Descarga la serie BCRP PD04638PD');p.add_argument('--start',default='2020-01-01');p.add_argument('--end',default='2025-12-31');p.add_argument('--out',type=Path,default=ROOT/'data/tipo_cambio_bcrp.csv');a=p.parse_args();a.out.write_text(fetch_bcrp(a.start,a.end),encoding='utf-8');print('Guardado:',a.out)

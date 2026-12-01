"""Regenera la serie sintética de demostración, no datos oficiales."""
from pathlib import Path
import csv,random,math,datetime
root=Path(__file__).resolve().parents[1]; rng=random.Random(2026); day=datetime.date(2024,1,1); s=3.72; lag=0
with (root/'data/demo_sintetico.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['fecha','tipo_cambio'])
    for i in range(730):
        if day.weekday()<5:
            lag=.00005+.13*lag+rng.gauss(0,.004);s*=math.exp(lag);w.writerow([day.isoformat(),f'{s:.5f}'])
        day+=datetime.timedelta(days=1)

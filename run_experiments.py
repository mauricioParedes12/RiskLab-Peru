"""Reproduce las tablas del informe; acepta CSV alternativo."""
import argparse,csv,json
from pathlib import Path
from risklab.model import analyze
from risklab.data import ROOT

def main():
 p=argparse.ArgumentParser();p.add_argument('--csv',type=Path,default=ROOT/'data/demo_sintetico.csv');p.add_argument('--amount',type=float,default=20000);p.add_argument('--budget',type=float,default=74800);p.add_argument('--out',type=Path,default=ROOT/'results');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);s=a.csv.read_text(encoding='utf-8-sig');d=analyze(s,amount=a.amount,budget=a.budget,scenario=.05);d['source_file']=a.csv.name
 (a.out/'analysis.json').write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
 for key in ('conv','taylor','history','test'):
  with (a.out/(key+'.csv')).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(d[key][0]));w.writeheader();w.writerows(d[key])
 scenarios=[]
 for stress in (1,2,4):
  r=analyze(s,amount=a.amount,budget=a.budget,stress=stress,scenario=.05);scenarios.append({'stress':stress,'probability':r['prob'],'expected_excess':r['loss']})
 with (a.out/'scenarios.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(scenarios[0]));w.writeheader();w.writerows(scenarios)
 print('Resultados:',a.out)
if __name__=='__main__':main()

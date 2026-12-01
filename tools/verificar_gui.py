from playwright.sync_api import sync_playwright
from pathlib import Path
from risklab.model import analyze
import json
root=Path.cwd(); demo=(root/'data/demo_sintetico.csv').read_text()
def api(path,body):
 if path=='/api/demo':return {'ok':True,'text':demo}
 try:return {'ok':True,'json':analyze(**({'content':body.pop('csv')}|body))}
 except Exception as e:return {'ok':False,'json':{'error':str(e)}}
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1050});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.expose_function('localApi',api)
 page.set_content((root/'web/index.html').read_text().replace('<link rel="stylesheet" href="/style.css">','').replace('<script src="/app.js"></script>',''));page.add_style_tag(content=(root/'web/style.css').read_text());page.evaluate('window.fetch=async (path,opts)=>{const r=await localApi(path,opts?JSON.parse(opts.body):{});return {ok:r.ok,text:async()=>r.text,json:async()=>r.json}}');page.add_script_tag(content=(root/'web/app.js').read_text());page.wait_for_function("document.querySelector('#prob').textContent !== '—'");print('initial:',page.locator('#prob').inner_text(),page.locator('#loss').inner_text());page.screenshot(path='docs/dashboard.png',full_page=True)
 for tab in ('regression','taylor','integration','method'):
  page.locator(f'[data-tab="{tab}"]').click();assert page.locator('#'+tab).is_visible()
 page.locator('[data-tab="overview"]').click();page.locator('[data-stress="2"]').click();page.wait_for_function("document.querySelector('#status').textContent === ''");print('stress:',page.locator('#prob').inner_text());assert page.locator('#error').is_hidden()
 with page.expect_download() as dl:page.locator('#export').click()
 assert dl.value.suggested_filename=='risklab-resultados.csv'
 page.locator('#file').set_input_files({'name':'bad.csv','mimeType':'text/csv','buffer':b'wrong,columns\n1,2'});page.wait_for_function("!document.querySelector('#error').hidden");assert page.locator('#export').is_disabled();page.locator('#demo').click();page.wait_for_function("document.querySelector('#error').hidden && document.querySelector('#status').textContent === ''");assert not errors,errors
 print('OK: 5 pestañas, tensión, CSV, entrada inválida, restauración; sin errores JS. Interfaz renderizada con puente a funciones Python, pues navegación HTTP en Chromium está bloqueada en este entorno. HTTP probado aparte por unittest.');browser.close()

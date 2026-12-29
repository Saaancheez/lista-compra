#!/usr/bin/env python3
"""Hace la revision mensual y deja la web actualizada.  Uso: python3 mant/aplica.py  (desde la carpeta de la web)
Si algo falla no cambia nada. El resumen queda en mant/informe.json."""
import os,sys,shutil,subprocess,re,json,tempfile,datetime
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));T=os.environ.get('TRABAJO') or tempfile.mkdtemp();os.makedirs(T,exist_ok=True)
for f in('reglas.py','acentos.json','emo.json','estado.json','actualiza.py'): shutil.copy(f'{W}/mant/{f}',T)
for f in('productos.json','info.json'): shutil.copy(f'{W}/{f}',T)
if subprocess.run([sys.executable,T+'/actualiza.py',T]).returncode: sys.exit('La revision ha fallado: la web se queda como estaba.')
O=T+'/salida';C=[]
def pon(a,b): shutil.copy(a,f'{W}/{b}');C.append(b)
for f in('productos.json','info.json'): pon(f'{O}/{f}',f)
for f in('estado.json','informe.json'): pon(f'{O}/{f}','mant/'+f)
for f in sorted(os.listdir(O+'/h')): pon(f'{O}/h/{f}','h/'+f)
if os.path.exists(W+'/sw.js'):
    s=open(W+'/sw.js',encoding='utf8').read();open(W+'/sw.js','w',encoding='utf8').write(re.sub(r"'lista-\d+'","'lista-%s'"%datetime.date.today().strftime('%Y%m%d'),s));C.append('sw.js')
print('MUESTRA',O+'/muestra.png');print('CAMBIADOS',*C)

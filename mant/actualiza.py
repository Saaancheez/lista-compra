#!/usr/bin/env python3
"""Revision mensual del catalogo de la Lista de la compra.
Uso: python3 actualiza.py CARPETA   (CARPETA contiene productos.json, info.json, estado.json, reglas.py, acentos.json, emo.json)
Escribe CARPETA/salida con los archivos cambiados, informe.json y muestra.png. No publica nada.
Fuentes: listados publicos (sitemap) de las cuatro tiendas y exportacion diaria de Open Food Facts. No usar la API de Mercadona: su robots.txt la prohibe."""
import sys,os,io,re,json,gzip,time,datetime,collections,urllib.request,subprocess
DIR=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '.');sys.path.insert(0,DIR)
from reglas import *
from PIL import Image,ImageOps,ImageFilter,ImageDraw,ImageFont
HOY=os.environ.get('HOY') or datetime.date.today().isoformat();MES=HOY[:7];MAXF=int(os.environ.get('MAXFOTOS','225'))
OUT=DIR+'/salida';os.makedirs(OUT+'/h',exist_ok=True)
lee=lambda f:json.load(open(f'{DIR}/{f}',encoding='utf8'))
UA={'User-Agent':'ListaCompraFamiliar/1.0 (uso familiar, revision mensual)'}
def baja(u,n=4):
    for a in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
        except Exception as e: err=e;time.sleep(3*(a+1))
    raise SystemExit(f'ERROR: no se ha podido bajar {u}: {err}')
D=lee('productos.json');EST=lee('estado.json');INFO=lee('info.json');EMO=lee('emo.json')
K=['tienda','pasillo','nombre','marca','formato','kcal','grasas','saturadas','hidratos','azucares','proteinas','sal','nutri','codigo','im','rank','estado','alta']
P=[dict(zip(K,r+['']*(len(K)-len(r)))) for r in D]
kid=lambda p:f"{p['tienda']}|{p['codigo']}"
for p in P:
    e=EST['prod'].get(kid(p),{});p['refs']=e.get('r',[]);p['falta']=e.get('f','');p['web']=e.get('v','');p['foto']=e.get('foto',p['im']>=EST['nemo'])
# 1. listados de hoy
def txt(b): return (gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b).decode('utf8','replace')
ma=txt(baja('https://tienda.mercadona.es/sitemap.xml'));bo=txt(baja('https://www.bonarea-online.com/sitemap.xml'));al=txt(baja('https://www.aldi.es/sitemaps/.aldi-nord-sitemap-products.xml'));li=txt(baja('https://www.lidl.es/p/export/ES/es/product_sitemap.xml.gz'))
L={'Mercadona':{m[1]:m[2] for m in re.finditer(r'/product/([\d.]+)/([^<]+)',ma)},'bonÀrea':{m[2]:m[1] for m in re.finditer(r'/producto/([^/<]+)/13_(\w+)<',bo)},
 'Aldi':{m[2]:m[1] for m in re.finditer(r'/producto/([^<]+?)-(\d+)\.html',al)},'Lidl':{m[2]:m[1] for m in re.finditer(r'/p/([^/<]+)/p(\d+)',li)}}
APARATOS=r'^(ariete|graef|zenker|silvercrest|ernesto|parkside|livarno|tefal|moulinex|bosch|philips|taurus|cecotec|braun|delonghi|krups|wmf|bra|monolith|grillmeister|tupperware)(-|$)|(^|-)(hornos?-(para|electrico|de-(pizza|sobremesa))|espumador|cuecehuevos|exprimidor|molinillo|picadora|licuadora|yogurtera|panificadora|fermentadora|freidora|moldes?-(para|de-(silicona|reposteria|horno))|cajas-para|dispensador|cortador|pelador|parrilla|barbacoa-(de|electrica)|\d+-w)(-|$)'
aviso=[];parada=set()
for s in L:
    a,b=len(EST['conocidas'].get(s,[])),len(L[s]);print(s,'antes',a,'ahora',b)
    if b<.75*a: parada.add(s);aviso.append(f'{s}: el listado ha caído de {a} a {b} productos; no se ha tocado esta tienda, revisar la dirección del listado.')
# 2. lo que ya no esta: primero se marca; si a los 25 dias o mas sigue sin estar, se quita
fuera=[];marcados=[];vuelven=[];Q=[]
for p in P:
    s=S[p['tienda']]
    if s not in L or s in parada or not p['refs']: Q.append(p);continue
    if any(r in L[s] for r in p['refs']):
        if p['falta']: vuelven.append(p)
        p['falta']='';p['estado']=1;Q.append(p)
    elif s=='Lidl' and p['codigo'][0].isdigit(): p['refs']=[];p['falta']='';p['estado']=0;p['web']=INFO['comprobado'];Q.append(p) # Lidl solo ensena ofertas: decide Open Food Facts (paso 4)
    else:
        # 'falta' guarda la fecha en que se echo en falta por primera vez
        if not p['falta']: p['falta']=HOY;p['estado']=3;marcados.append(p);Q.append(p)
        elif (datetime.date.fromisoformat(HOY)-datetime.date.fromisoformat(p['falta'])).days>=25: fuera.append(p)
        else: p['estado']=3;Q.append(p)
P=Q
# 3. referencias nuevas
LB=set(EST['marcas_lidl']);SUST={}
porclave={}
def clave(s,n,m): return (s,' '.join(sorted(toks(n))),slug(m) if s!='bonÀrea' else '')
for p in P: porclave.setdefault(clave(S[p['tienda']],p['nombre'],p['marca']),p)
nuevos=[];dud=0
for s in L:
    if s in parada: continue
    con=set(EST['conocidas'].get(s,[]))
    for r,sl in L[s].items():
        if r in con: continue
        if s=='Mercadona' and re.search(MAKE,sl): continue
        if s in('Aldi','Lidl') and (re.search(BAZ,sl) or re.search(APARATOS,sl)) or re.search(BAZ2,sl): continue
        b,q=base(sl,s);m=''
        if s=='Mercadona':
            m=next((v for k,v in(('hacendado','Hacendado'),('deliplus','Deliplus'),('bosque-verde','Bosque Verde'),('compy','Compy')) if re.search(rf'(^|-){k}(-|$)',b)),'');b=re.sub(r'(^|-)(hacendado|deliplus|bosque-verde|compy)(?=-|$)','',b).strip('-') or b
        if s=='Lidl':
            m=next((x for x in sorted(LB,key=len,reverse=True) if b.startswith(x+'-')),'');b=b[len(m)+1:] if m else b;mm=m;m=m.replace('-',' ').title()
        n=bonito(b);n=re.sub(r'\s*\b\d+ mg\b( \d+ g)?( (proteínas|fibras?))?','',n).strip()
        pa=pasillo(n,cat(b.replace('-',' '),''))
        if s=='Lidl' and (pa in('Otros','Bebé','Agua, refrescos y zumos') or (not m and pa in('Higiene y hogar','Mascotas')) or mm=='lupilu'): continue
        dudoso=s=='Aldi' and pa=='Otros'
        k=clave(s,n,m)
        if k in porclave: porclave[k]['refs'].append(r);porclave[k]['falta']='';porclave[k]['estado']=1;continue
        p=dict(tienda=S.index(s),pasillo=A.index(pa),nombre=n,marca=m,formato=q[:28],kcal=None,grasas=None,saturadas=None,hidratos=None,azucares=None,proteinas=None,sal=None,nutri='',codigo='ref'+slug(s)+r,im=0,rank=9000,estado=1,alta=MES,refs=[r],falta='',foto=False,dudoso=dudoso)
        porclave[k]=p;nuevos.append(p)
# 4. Open Food Facts: fotos y valores para lo nuevo y para lo que aun no tiene foto
csvf=os.environ.get('OFFCSV') or DIR+'/off.csv.gz'
if not os.path.exists(csvf):
    r=subprocess.run(['curl','-sSL','--fail','-m','900','-o',csvf,'https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz'])
    if r.returncode: raise SystemExit('ERROR: no se ha podido bajar Open Food Facts')
G=subprocess.Popen(['gzip','-dc',csvf],stdout=subprocess.PIPE);h=G.stdout.readline().decode().rstrip('\n').split('\t')
C={k:h.index(k) for k in['code','product_name','quantity','brands','stores','countries_tags','categories_tags','nutriscore_grade','unique_scans_n','last_image_t','popularity_tags','image_url','energy-kcal_100g','energy-kj_100g','fat_100g','saturated-fat_100g','carbohydrates_100g','sugars_100g','proteins_100g','salt_100g']}
falta=[p for p in P+nuevos if S[p['tienda']] in L and p['refs'] and (not p['foto'] or p['kcal'] is None)]
REF={(S[p['tienda']],r):p for p in falta for r in p['refs']};IN=collections.defaultdict(list)
for p in falta:
    p['tk']=toks(p['nombre']+' '+(p['marca'] if S[p['tienda']]!='Mercadona' else ''));p['off']=[]
    for t in p['tk']: IN[t].append(p)
CRI=[stem(x) for x in 'zero light integral desnatada semidesnatada entera lactosa gluten ecologico bio vegetal vegana picante curado semicurado tierno viejo pollo pavo cerdo ternera vacuno salmon atun fresa limon naranja pina coco chocolate cacao vainilla cafe almendra avellana avena soja descafeinado negro blanco verde rojo'.split()]+['0']
PROPIA={'Mercadona':{'hacendado','mercadona','deliplus','bosque-verde','compy'},'bonÀrea':{'bonarea','bon-area'},'Aldi':set(EST['marcas_aldi']),'Lidl':LB|{'lidl'}}
vivos={p['codigo'] for p in P};lidln=[];rec=time.mktime(time.strptime(INFO['comprobado'],'%Y-%m-%d'))-45*86400;refr=set();anio=int(HOY[:4])
lidlv={p['codigo']:p for p in P if p['tienda']==1 and p['estado']==0};aldiv={p['codigo']:p for p in P if p['tienda']==2 and p['estado']==0};nl=0
for l in G.stdout:
    if b'en:spain' not in l: continue
    r=l.decode('utf8','replace').rstrip('\n').split('\t')
    if len(r)!=len(h): continue
    g=lambda k:r[C[k]];c=g('code');nl+=1
    li_=float(g('last_image_t') or 0)
    if c in lidlv or c in aldiv:
        if li_>time.time()-548*86400 or re.search(rf'at-least-(5|10|\d\d+)-es-scans-({anio}|{anio-1})',g('popularity_tags')): refr.add(c)
    nm=nice(g('product_name'));im=g('image_url')
    if len(slug(nm))<3 or not re.search(r'/front_(es|ca|gl|eu)\.',im): continue
    marcas={slug(x) for x in g('brands').split(',') if x};ti={slug(x) for x in g('stores').split(',')}
    N={a:num(g(b)) for a,b in(('kcal','energy-kcal_100g'),('grasas','fat_100g'),('saturadas','saturated-fat_100g'),('hidratos','carbohydrates_100g'),('azucares','sugars_100g'),('proteinas','proteins_100g'),('sal','salt_100g'))}
    if N['kcal'] is None and num(g('energy-kj_100g')) is not None: N['kcal']=num(g('energy-kj_100g'))/4.184
    if N['kcal'] is not None and (N['kcal']>905 or (None not in(N['grasas'],N['hidratos'],N['proteinas']) and abs(9*N['grasas']+4*N['hidratos']+4*N['proteinas']-N['kcal'])>max(45,.35*N['kcal']) and not re.search('cerveza|vino|licor|edulcor|chicle|caramelo|zero|azucar',slug(nm)))): N=dict.fromkeys(N)
    o=dict(code=c,nombre=nm,N=N,im=im,scans=int(g('unique_scans_n') or 0),ns=g('nutriscore_grade'),q=g('quantity')[:28],marca=g('brands').split(',')[0].strip(),t=li_)
    s=next((s for s in PROPIA if marcas&PROPIA[s]),None)
    if c.startswith(('8431876','8480017','8480010','3560070')): s=None
    t=toks(nm)
    if s:
        rr=(c[7:12] if c[:7]=='8480000' and len(c)==13 else c[2:7] if c[:2]=='23' and len(c)>=13 else '').lstrip('0') if s=='Mercadona' else c[:4] if s=='bonÀrea' and len(c)>13 else ''
        p=REF.get((s,rr)) if rr else None
        if p and len(t&p['tk'])/max(1,min(len(t),len(p['tk'])))>=.34: p['off'].append((3,o));continue
        if s=='Lidl' and li_>=rec and c not in vivos: lidln.append(o)
    t=t|(set() if s in('Mercadona','bonÀrea') else toks(g('brands').split(',')[0]))
    cn=collections.Counter();by={}
    for x in t:
        for p in IN.get(x,()): cn[id(p)]+=1;by[id(p)]=p
    for k,n in cn.most_common(25):
        p=by[k];sp=S[p['tienda']]
        if s and sp!=s: continue
        if not s and (sp in('Aldi','Lidl') or not toks(g('brands').split(',')[0]) or not toks(g('brands').split(',')[0])<=p['tk']): continue
        if len(p['tk'])<2 and A[p['pasillo']]=='Fruta y verdura': continue # «Mango» no es el zumo de mango
        if n/len(t|p['tk'])>=.78 and not any((x in t)!=(x in p['tk']) for x in CRI): p['off'].append((2,o));break
print('fichas de España',nl)
# Lidl: su web apenas ensena alimentos, asi que las novedades salen de fotos recientes de Open Food Facts
for o in lidln:
    m=o['marca'] if slug(o['marca']) not in('lidl','') else '';k=clave('Lidl',o['nombre'],m)
    if k in porclave: continue
    pa=pasillo(o['nombre'],cat(o['nombre'],''))
    if pa=='Otros' or re.search(BAZ,slug(o['nombre'])): continue
    p=dict(tienda=1,pasillo=A.index(pa),nombre=o['nombre'],marca=m,formato=o['q'],kcal=None,grasas=None,saturadas=None,hidratos=None,azucares=None,proteinas=None,sal=None,nutri='',codigo=o['code'],im=0,rank=9000,estado=0,alta=MES,refs=[],falta='',foto=False,off=[(3,o)]);porclave[k]=p;nuevos.append(p)
if nl>200000:
    cad=[p for p in P if p['estado']==0 and p['codigo'] in {**lidlv,**aldiv} and p['codigo'] not in refr and not (p.get('web') and (datetime.date.fromisoformat(HOY)-datetime.date.fromisoformat(p['web'])).days<365)] # un año de margen desde que salio en la web;x={id(p) for p in cad};fuera+=cad;P=[p for p in P if id(p) not in x]
else: aviso.append('Open Food Facts ha venido incompleto; no se ha retirado nada de Lidl sin confirmar.')
nuevos=[p for p in nuevos if not p.get('dudoso') or p.get('off')]
P+=nuevos
# 5. fotos
NET=None
def fondo(im):
    global NET
    try:
        import numpy as np,cv2,onnxruntime as ort
        if NET is None:
            f=DIR+'/u2netp.onnx'
            if not os.path.exists(f):
                with open(f+'.p','wb') as z: z.write(baja('https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx'))
                os.replace(f+'.p',f)
            NET=ort.InferenceSession(f)
        x=np.asarray(im.resize((320,320)),np.float32);x=(x/max(x.max(),1)-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
        y=NET.run(None,{NET.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0];y=(y-y.min())/(np.ptp(y)+1e-6);du=((y>.15)&(y<.85)).mean();b=(y>.5).astype('uint8')
        n,l,st,_=cv2.connectedComponentsWithStats(b)
        if n<2: return None
        m=(l==1+st[1:,4].argmax()).astype('uint8');c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);m[:]=0;cv2.drawContours(m,c,-1,1,-1);X,Y,w,hh=cv2.boundingRect(m);ar=m.mean();hu=cv2.contourArea(cv2.convexHull(max(c,key=len)))/102400
        if du>=.07 or ar<=.3 or ar>.97 or hh<=210 or ar/max(hu,1e-6)<=.9 or ar/(w*hh/102400)<=.72: return None
        M=Image.fromarray(m*255).resize(im.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(max(im.size)/220)).point(lambda v:max(0,min(255,int((v-110)*2.6))))
        o=Image.new('RGB',im.size,'white');o.paste(im,mask=M);fx,fy=im.width/320,im.height/320;return o.crop((max(0,int(X*fx)-4),max(0,int(Y*fy)-4),min(im.width,int((X+w)*fx)+4),min(im.height,int((Y+hh)*fy)+4)))
    except Exception as e:
        print('sin fondo blanco:',str(e)[:80]);return None
def foto(o):
    try: im=ImageOps.exif_transpose(Image.open(io.BytesIO(baja(o['im'],2)))).convert('RGB')
    except (SystemExit,Exception): return None
    if min(im.size)<60 or max(im.size)/min(im.size)>4.2: return None
    a=ImageOps.autocontrast(im,cutoff=(.4,.8),preserve_tone=True);im=Image.blend(im,a,.75);k=ImageOps.contain(fondo(im) or im,(160,160),Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8,60,2));z=Image.new('RGB',(160,160),'white');z.paste(k,((160-k.width)//2,(160-k.height)//2));return z
from concurrent.futures import ThreadPoolExecutor
cola=[]
for p in P:
    of=sorted(p.get('off') or [],key=lambda a:(-a[0],-a[1]['scans'],-a[1]['t']))
    if not of: continue
    if p['kcal'] is None:
        b=next((o for _,o in of if o['N']['kcal'] is not None),None)
        if b:
            for k,v in b['N'].items(): p[k]=None if v is None else round(v,2 if k=='sal' else 1)
            p['nutri']=b['ns'] if b['ns'] in tuple('abcde') else '';p['conval']=1
    if not p['foto']: cola.append((p['alta']!=MES,-of[0][1]['scans'],id(p),p,of[0][1]))
cola.sort(key=lambda x:x[:3]);cola=cola[:MAXF];print('fotos por bajar',len(cola))
if cola: fondo(Image.new('RGB',(320,320),'white')) # carga el modelo una sola vez
with ThreadPoolExecutor(4) as x: F=list(x.map(lambda c:foto(c[4]),cola))
hoja=EST['hojas'];H=Image.new('RGB',(2400,2400),'white');q=0;MU=[]
for c,im in zip(cola,F):
    if im is None: continue
    p=c[3];H.paste(im,(q%15*160,q//15*160));p['im']=hoja*225+q;p['foto']=True;p['confoto']=1;p['rank']=300+q;MU.append((im,S[p['tienda']][0]+' '+p['nombre']));q+=1
if q: H.save(f'{OUT}/h/{hoja}.webp',quality=66,method=5);EST['hojas']=hoja+1
for p in P:
    if not p['foto'] and p['alta']==MES and p in nuevos: p['im']=EMO.get(ilu(dict(nombre=p['nombre'],pasillo=A[p['pasillo']])).replace('\ufe0f',''),EMO['🛒'])
if MU:
    M=Image.new('RGB',(12*165,-(-min(len(MU),120)//12)*200),'white');d=ImageDraw.Draw(M)
    for i,(im,t) in enumerate(MU[:120]): M.paste(im,(i%12*165,i//12*200));d.text((i%12*165,i//12*200+163),t[:26]+'\n'+t[26:52],fill='black')
    M.save(OUT+'/muestra.png')
# 6. salida
P.sort(key=lambda p:(p['pasillo'],p['tienda'],p['rank']))
cc=collections.Counter(kid(p) for p in P);rep=[k for k,v in cc.items() if v>1]
if rep: raise SystemExit(f'ERROR: codigos repetidos {rep[:5]}')
if len(P)<.8*len(D): raise SystemExit(f'ERROR: el catalogo bajaria de {len(D)} a {len(P)}; no se escribe nada')
e=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'))
def fila_(p): r=[p[k] for k in K];return r if r[-1] else r[:-1]
open(OUT+'/productos.json','w',encoding='utf8').write('[\n'+',\n'.join(e(fila_(p)) for p in P)+'\n]')
EST['prod']={kid(p):{**({'r':p['refs']} if p['refs'] else {}),**({'f':p['falta']} if p['falta'] else {}),**({'v':p['web']} if p.get('web') else {}),**({'foto':True} if p['foto'] else {})} for p in P if p['tienda']<4}
for s in L:
    if s not in parada: EST['conocidas'][s]=sorted(L[s])
open(OUT+'/estado.json','w',encoding='utf8').write(e(EST))
nn=[p for p in nuevos];INFO.update(comprobado=HOY,total=len(P));INFO['novedades']=MES if nn else INFO.get('novedades','')
open(OUT+'/info.json','w',encoding='utf8').write(e(INFO))
f=lambda g:{s:[f"{p['nombre']}{' ('+p['marca']+')' if p['marca'] else ''}" for p in sorted(g,key=lambda p:p['rank']) if S[p['tienda']]==s] for s in L}
R=dict(fecha=HOY,avisos=aviso,antes=len(D),ahora=len(P),nuevos=f(nn),ya_no_aparecen_1er_mes=f(marcados),retirados=f(fuera),vuelven=f(vuelven),fotos_nuevas=q,valores_nuevos=sum(p.get('conval',0) for p in P),codigos_retirados=[kid(p) for p in fuera],codigos_marcados=[kid(p) for p in marcados],hoja_nueva=f'h/{hoja}.webp' if q else None)
json.dump(R,open(OUT+'/informe.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(json.dumps({k:({s:len(x) for s,x in v.items()} if isinstance(v,dict) else v if not isinstance(v,list) or k=='avisos' else len(v)) for k,v in R.items()},ensure_ascii=False))

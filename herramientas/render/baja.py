import json,re,sys,os,concurrent.futures as cf,urllib.request
from escenas import E
n=json.load(open('nombres.json')); os.makedirs('stl',exist_ok=True); os.makedirs('sal',exist_ok=True)
q={k for v in E.values() for c in v['capas'] for k,a in n.items() if re.search(c[1],a)}|{k for v in E.values() if v.get('foco2') for k,a in n.items() if re.search(v['foco2'],a)}
q=[k for k in q if not os.path.exists(f'stl/{k}.stl')]
def b(k):
    u=f'https://raw.githubusercontent.com/Kevin-Mattheus-Moerman/BodyParts3D/HEAD/assets/BodyParts3D_data/stl/{k}.stl'
    r=urllib.request.Request(u,headers={'User-Agent':'rosco-personal-game/1.0'}); d=urllib.request.urlopen(r,timeout=120).read(); open(f'stl/{k}.stl','wb').write(d); return len(d)
with cf.ThreadPoolExecutor(5) as x: print(len(q),'piezas',round(sum(x.map(b,q))/1e6),'MB')
for k,v in E.items():
    for t,r in v['capas']:
        if not any(re.search(r,a) for a in n.values()): print('SIN PIEZAS',k,t,r)

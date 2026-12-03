"""시즌2 티어덱 전체 조합 시뮬레이션 → matchup_sim_s2.json 생성 (tier_template.html의 MXS 상수도 갱신).
사용: python3 tools/gen_matchup_sim.py   (RUNS=100 환경변수로 조합당 횟수 조정)"""
import sys,json,subprocess,re,os
sys.path.insert(0,'tests')
from test_recommendations import Recommendations
x=Recommendations();x.setUp();hd,skd=x.sd['HD'],x.sd['SKD']
decks=[]
for i,d in enumerate(x.decks):
    cards=[];rows=x.s['tier_cells'](d,'전법')
    for k,h in enumerate(d['heroes']):
        tac=[]
        for cell in (rows[k] if k<len(rows) else [])[:2]:
            names=x.s['cell_names'](cell)
            if names:
                tac.append(dict(n=next((s for s in skd if x.s['_nk'](s)==x.s['_nk'](names[0])),names[0])))
        cards.append(dict(n=h.split('/')[0],tac=tac))
    decks.append(dict(name=d['name'],tier=d.get('tier',''),idx=i,form=d.get('form',''),cards=cards))
out=subprocess.run(['node','tools/gen_matchup_sim.cjs'],input=json.dumps(dict(D=dict(season=2,rank=dict(decks=decks)),HD=hd,SKD=skd)),text=True,check=True,capture_output=True).stdout
open('matchup_sim_s2.json','w',encoding='utf-8').write(out)
html=open('tier_template.html',encoding='utf-8').read()
line='const MXS='+out+';'
html=re.sub(r'const MXS=.*?;\n',lambda m:line+'\n',html,count=1,flags=re.S) if 'const MXS=' in html else html.replace('const MX2=',line+'\nconst MX2=',1)
open('tier_template.html','w',encoding='utf-8').write(html)
d=json.loads(out);print('decks',len(d['decks']),'skipped',d['skipped'])

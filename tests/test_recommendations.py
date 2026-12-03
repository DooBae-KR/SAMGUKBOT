"""Exercise recommendation logic without starting Discord or accessing live storage."""
import ast
import contextvars
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
FUNCTIONS = {'_nk', 'status_of', 'unit_state', 'tact_info', 'unit_trait', 'pin_tactics',
             'tier_cells', 'cell_names', 'deck_tactics', 'pick_tactics', 'finish_tactics',
             'recommend_decks', 'recommendation_candidates'}
CONSTANTS = {'STS', '_ST_CACHE', '_TI', 'DOT_ST', 'ORDER', 'PURSUE', 'LU_COMBO',
             'LU_COUNTER', 'PURSUE_MUST', 'PURSUE_MUST_SK', 'CHAIN_BUFFS', 'RECO_TP'}

def load_logic():
    tree = ast.parse((ROOT/'bot.py').read_text())
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in FUNCTIONS
             or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in CONSTANTS for t in n.targets)]
    scope = dict(re=re, contextvars=contextvars, NOT_USED={'화웅', '안량', '감녕'}, VOTE_W=1,
                 synergy_map=lambda: {}, matchup_bonus=lambda *_: 0)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), 'bot.py', 'exec'), scope)
    return scope

class Recommendations(unittest.TestCase):
    def setUp(self):
        self.s = load_logic()
        text = (ROOT/'tier_template.html').read_text()
        self.sd = json.JSONDecoder().raw_decode(text.split('const SD=', 1)[1])[0]
        self.decks = json.JSONDecoder().raw_decode(text.split('const S2=', 1)[1])[0]
        self.s['reco_decks'] = lambda _: self.decks

    def test_real_candidates_are_owned_unique_and_have_two_skills_max(self):
        hd, skd = self.sd['HD'], self.sd['SKD']
        own_h = [h for h,v in hd.items() if v.get('season',1)<=2]
        own_s = [s for s,v in skd.items() if v.get('season',1)<=2]
        result = self.s['recommendation_candidates'](own_h, own_s, 2, hd, skd)
        self.assertGreater(len(result), 5)
        self.assertLessEqual(len(result), 60)
        for _, unit, _ in result:
            names=[h['n'] for h,_ in unit]
            skills=[t for _,ts in unit for t,_ in ts]
            self.assertEqual(len(set(names)),3)
            self.assertTrue(set(names)<=set(own_h)-self.s['NOT_USED'])
            self.assertEqual(len(skills),len(set(skills)))
            self.assertTrue(set(skills)<=set(own_s))
            self.assertTrue(all(len(ts)<=2 for _,ts in unit))

    def test_tactic_like_and_dislike_change_picks(self):
        skd={n:dict(type='액티브',trait='병기',desc='',kind='일반딜') for n in 'abcd'}
        def pick(tp):
            tok=self.s['RECO_TP'].set(tp)
            try:
                st=self.s['unit_state'](None,[{'n':'A'}],{}); used=set()
                self.s['pick_tactics'](st,2,set(skd),used,{},skd,{n:n for n in skd})
                return [n for n,_ in st['picks']]
            finally: self.s['RECO_TP'].reset(tok)
        base=pick({})
        self.assertEqual(len(base),2)
        out=pick({base[0]:-9.0})                      # 별로예요 → 점수가 낮아져 다른 전법이 대신 뽑힘
        self.assertNotIn(base[0],out)
        worst=[n for n in 'abcd' if n not in base][-1]
        self.assertIn(worst,pick({worst:6.0}))        # 좋아요 → 기본 순위가 낮아도 뽑힘
        self.assertEqual(len(pick({n:-9.0 for n in 'abcd'})),2)   # 전부 별로여도 다른 전법이 없으면 그대로 사용(낮추기만 함)

    def test_frontline_substitute_stays_in_first_slot(self):
        hd={n:dict(style='병기',pos='전열',troop='창병',sktype='액티브') for n in 'ABCD'}
        self.s['reco_decks']=lambda _:[dict(name='test',heroes=['A','B','C'],rows=[])]
        result=self.s['recommend_decks']({'B','C','D'},set(),1,hd,{},units=1)
        self.assertEqual([h['n'] for h,_ in result[0][1]],['D','B','C'])

    def test_tier_skills_do_not_overbook_pinned_owner(self):
        skd={n:dict(type='액티브',trait='병기',desc='') for n in 'abcd'}
        st=self.s['unit_state'](None,[{'n':'A'}],{})
        st.update(deck={'rows':[['전법',[['c','d']]]]},slots={'A':0},pin={'a':'A','b':'A'},picks=[('a','fixed'),('b','fixed')])
        used={'a','b'}
        self.s['deck_tactics'](st,set(skd),used,{},skd,{n:n for n in skd})
        self.assertEqual(used,{'a','b'})

    def test_empty_inventory_has_no_simulation_candidates(self):
        self.assertEqual(self.s['recommendation_candidates']([],[],2,self.sd['HD'],self.sd['SKD']),[])

if __name__=='__main__': unittest.main()

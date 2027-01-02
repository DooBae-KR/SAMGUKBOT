"""전수 덱 분석기(deck_optimizer.py) — 실제 저장소 데이터로, 작은 보유 목록·적은 전투 수로 빠르게 검증한다. Node 필요."""
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import deck_optimizer as D  # noqa: E402

HEROES = ['조조', '조운', '육손', '주유', '마초', '초선', '여포', '진궁']
QUIET = lambda *a: None
FAST = dict(quick=1, opt_battles=1, final=2, top_first=2, top_next=2, shortlist=6)


@unittest.skipUnless(shutil.which('node'), 'Node.js 필요')
class DeckOptimizer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        game = D.load_game(); cls.skd = game['SD']['SKD']
        cls.tactics = [t for t, v in cls.skd.items() if v.get('season', 1) <= 2][:24] + ['원문사극']
        cls.owned = {'heroes': HEROES + ['화웅', '없는장수'], 'tactics': cls.tactics, 'add': {'조운': [10, 0, 0, 0]}}
        cls.result = D.Analyzer(2, cls.owned, opponents=3, workers=2, log=QUIET).run(units=2, **FAST)

    def test_units_use_only_owned_unique_heroes_and_tactics(self):
        units = self.result['units']
        self.assertEqual(len(units), 2)
        heroes = [h['n'] for u in units for h in u['heroes']]
        tactics = [t for u in units for h in u['heroes'] for t in h['tactics']]
        self.assertEqual(len(heroes), len(set(heroes)))
        self.assertTrue(set(heroes) <= set(HEROES))
        self.assertEqual(len(tactics), len(set(tactics)))
        self.assertTrue(set(tactics) <= set(self.tactics))
        for u in units:
            self.assertTrue(all(len(h['tactics']) == 2 for h in u['heroes']))     # 보유 전법이 넉넉하면 칸을 비우지 않음
            self.assertEqual(sum(p['win'] for p in u['per']), u['win'])
            self.assertEqual(u['runs'], len(self.result['opponents']) * 2 * FAST['final'])   # 최종 승률은 쓸 수 있는 티어덱 전부와 겨룬 값
            if any(D._nk(t) == '원문사극' for h in u['heroes'] for t in h['tactics']):
                self.assertIn('여포', [h['n'] for h in u['heroes']])

    def test_unusable_heroes_are_reported(self):
        self.assertIn('화웅', self.result['owned']['skipped'])        # 실전 미사용(NOT_USED)
        self.assertIn('없는장수', self.result['owned']['skipped'])
        self.assertEqual(self.result['owned']['heroes'], len(HEROES))

    def test_same_input_gives_same_result(self):
        again = D.Analyzer(2, self.owned, opponents=3, workers=1, log=QUIET).run(units=2, **FAST)
        pick = lambda d: [(u['form'], [(h['n'], h['tactics']) for h in u['heroes']], u['win']) for u in d['units']]
        self.assertEqual(pick(again), pick(self.result))

    def test_page_inventory_format_is_accepted(self):
        a = D.Analyzer(2, {'h': ['조조', '조운'], 's': ['청천 벽력', '청천벽력'], 'tra': {'조조': [5, 5]}}, opponents=1, workers=1)
        self.assertEqual(a.heroes, ['조운', '조조'])
        self.assertEqual(a.tactics, ['청천벽력'])
        self.assertEqual(a.add['조조'], [5, 5, 0, 0])

    def test_report_uses_all_tier_decks_and_search_uses_top(self):
        self.assertEqual(self.result['search_opponents'], 3)
        self.assertGreater(len(self.result['opponents']), 3)
        self.assertEqual(len(self.result['units'][0]['per']), len(self.result['opponents']))

    def test_stats_eval_and_battle_reports(self):
        u = self.result['units'][0]
        self.assertEqual(len(u['battles']), len(self.result['opponents']))
        b = u['battles'][0]
        self.assertEqual(len(b['H']), 6)
        self.assertTrue(b['log']['ev'])
        self.assertIn(u['eval']['grade'], 'SABCD')
        for x in u['stats']:
            cap = 50 + 10 * x['stone']
            self.assertLessEqual(sum(x['add']), cap)
            if x['n'] == '조운': self.assertEqual(x['add'], [10, 0, 0, 0]); self.assertFalse(x['auto'])   # 직접 넣은 배분은 그대로
            else: self.assertTrue(x['auto']); self.assertEqual(sum(x['add']), cap)                     # 나머지는 포인트를 전부 배분
        for t in b['stats'][1]: self.assertEqual(sum(t['add']), 50)                                      # 상대 티어덱도 50포인트

    def test_dex_format_and_stone_points(self):
        a = D.Analyzer(2, {'heroes': ['조조', '조운', '여포'], 'tactics': [], 'add': {'조조': {'n': 2, 'a': [0, 3, 0, 0]}, '여포': {'n': 1}}}, opponents=1, workers=1)
        self.assertEqual(a.add['조조'], [0, 3, 0, 0]); self.assertEqual(a.stone['조조'], 2)
        self.assertEqual(a.hero_x('여포')['stone'], 1); self.assertEqual(a.hero_x('여포')['add'], [0, 0, 0, 0])

    def test_known_units_are_tried(self):
        best = self.result['units'][0]
        known = [{'order': [h['n'] for h in best['heroes']], 'tac': {h['n']: h['tactics'] for h in best['heroes']}, 'form': best['form'], 'rate': .99}]
        a = D.Analyzer(2, self.owned, opponents=3, workers=1, log=QUIET, known=known)
        fits = a.known_fits(a.heroes, a.tactics)
        self.assertEqual(len(fits), 1); self.assertEqual(fits[0]['order'], known[0]['order'])
        self.assertEqual(a.known_fits(['조조', '조운'], a.tactics), [])     # 장수가 없으면 쓰지 않음

    def test_one_side_battles(self):
        best = self.result['units'][0]
        u = {'heroes': [h['n'] for h in best['heroes']], 'order': [h['n'] for h in best['heroes']], 'tac': {h['n']: h['tactics'] for h in best['heroes']}, 'form': best['form']}
        a = D.Analyzer(2, self.owned, opponents=3, workers=1, log=QUIET, sides=1); a.start()
        try:
            a.evaluate([u], 7, salt=5); res = u['score'][(7, 5)]
            self.assertEqual(res['runs'], len(a.opponents) * 7)          # 좌우를 바꾸지 않으면 상대마다 판수 그대로
        finally: a.close()

    def test_gear_cells_sent(self):
        """두배님 12-31: 전수 분석에도 장비·병법·병종을 넣는다 — 상대는 그 덱 칸, 내 장수는 티어덱에 가장 자주 적힌 칸."""
        a = D.Analyzer(3, {'heroes': ['조조', '조운', '마초'], 'tactics': []}, opponents=1, workers=1, log=QUIET)
        ti = [x['x'].get('ti') for o in a.opponents for x in o['team']]
        self.assertTrue(any(t and t.get('병법') for t in ti))
        self.assertIn('ti', a.hero_x('조조'))
        u = {'heroes': ['조조', '조운', '마초'], 'order': ['조조', '조운', '마초'], 'tac': {}, 'form': ''}
        a.start()
        try:
            a.evaluate([u], 2, salt=3); self.assertGreater(u['score'][(2, 3)]['runs'], 0)
        finally: a.close()

    def test_markdown_report(self):
        md = D.render_md(self.result)
        self.assertIn('1부대', md)
        self.assertIn('모의 승률', md)

    def test_report_html(self):
        import deck_report as R
        for data in (self.result, {'seasons': [self.result, {'season': 3, 'error': '상대 없음'}]}):
            page = R.render_html(data, author='테스트')
            self.assertIn('<svg', page)
            self.assertIn('추천 5부대', page)
            self.assertIn('상대별 모의 승률', page)
            for u in self.result['units']:
                for h in u['heroes']: self.assertIn(h['n'], page)



class Seasons(unittest.TestCase):
    """시즌 조건: 시즌 N 이하에 나온 장수·전법만, 상대는 시즌 N 티어덱."""
    @classmethod
    def setUpClass(cls):
        game = D.load_game(); cls.hd, cls.skd = game['SD']['HD'], game['SD']['SKD']

    def test_parse_seasons(self):
        self.assertEqual(D.parse_seasons('2'), [2])
        self.assertEqual(D.parse_seasons('1, 3,1'), [1, 3])
        self.assertEqual(D.parse_seasons('all'), [1, 2, 3])
        for bad in ('4', '0', 'x', ''):
            with self.assertRaises(ValueError): D.parse_seasons(bad)

    def test_season_one_uses_only_season_one_heroes_tactics_and_decks(self):
        a = D.Analyzer(1, None, opponents=8, workers=1, log=QUIET)
        self.assertTrue(a.heroes and all(self.hd[h].get('season', 1) <= 1 for h in a.heroes))
        self.assertTrue(a.tactics and all(self.skd[t].get('season', 1) <= 1 for t in a.tactics))
        self.assertTrue(a.forms and all(D.formations.FORMS[f]['s'] <= 1 for f in a.forms))
        s1 = {d['name'] for d in a.game['S1']}
        self.assertTrue(a.opponents and all(o['name'] in s1 for o in a.opponents))
        for o in a.opponents:
            self.assertTrue(all(self.hd[x['n']].get('season', 1) <= 1 for x in o['team']))
            self.assertTrue(all(self.skd[t].get('season', 1) <= 1 for x in o['team'] for t in x['sk']))

    def test_owned_heroes_from_later_season_are_left_out_and_counted(self):
        a = D.Analyzer(1, {'heroes': ['조조', '마초', '강유'], 'tactics': list(self.skd)}, opponents=1, workers=1, log=QUIET)
        later_h = [h for h in ['조조', '마초', '강유'] if self.hd[h].get('season', 1) > 1]
        self.assertEqual(sorted(later_h), a.later)
        self.assertTrue(set(a.heroes).isdisjoint(later_h))
        self.assertTrue(a.later_tactics and all(self.skd[t].get('season', 1) > 1 for t in a.later_tactics))

    def test_season_three_warns_about_heroes_without_stats(self):
        s3 = [h for h, v in self.hd.items() if v.get('season', 1) == 3]
        a = D.Analyzer(3, {'heroes': ['조조', '조운', '마초'] + s3, 'tactics': list(self.skd)}, opponents=8, workers=1, log=QUIET)
        missing = [h for h in s3 if not a.valid_hero(h)]
        self.assertEqual(sorted(missing), [h for h in a.no_stats if h in s3])
        if missing:
            d = {'season': 3, 'owned': {'heroes': len(a.heroes), 'tactics': len(a.tactics), 'skipped': a.skipped, 'not_used': a.not_used,
                                       'no_stats': a.no_stats, 'later_heroes': 0, 'later_tactics': 0},
                 'opponents_wanted': 8, 'opponents': [{'name': o['name']} for o in a.opponents], 'units': [], 'final_runs': 2 * len(a.opponents),
                 'battles': 0, 'seconds': 0}
            md = D.render_md(d)
            self.assertIn('능력치 데이터가 없어', md)
            if len(a.opponents) < 8: self.assertIn('신뢰도가 낮습니다', md)

    def test_combined_report_lists_every_season(self):
        d = {'season': 1, 'error': '상대 없음'}
        md = D.render_seasons([d])
        self.assertIn('시즌별 추천 5부대', md)
        self.assertIn('분석 못 함', md)


if __name__ == '__main__':
    unittest.main()

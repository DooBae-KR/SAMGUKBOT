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
            self.assertEqual(u['runs'], 3 * 2 * FAST['final'])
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

    def test_markdown_report(self):
        md = D.render_md(self.result)
        self.assertIn('1부대', md)
        self.assertIn('모의 승률', md)


if __name__ == '__main__':
    unittest.main()

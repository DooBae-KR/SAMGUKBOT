"""내 추천(PvP) 시뮬레이션 상대 티어덱 저장 검사(opp_clean)."""
import ast, re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load():
    tree = ast.parse((ROOT / "bot.py").read_text(encoding="utf-8"))
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "opp_clean"
             or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "OPP_MAX" for t in n.targets)]
    scope = {"re": re}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "bot.py", "exec"), scope)
    return scope["opp_clean"], scope["OPP_MAX"]


HD = {"조조": {}, "유비": {}, "손권": {}, "관우": {}}
SKD = {"기문둔갑": {}, "팔방전": {}, "신의 가호": {}}
FORMS = {"추형진": 1, "기형진": 1}


class OppClean(unittest.TestCase):
    def setUp(self): self.f, self.max = load()

    def test_none_means_default(self):
        self.assertEqual(self.f(None, HD, SKD, FORMS), (None, None))

    def test_tier_and_custom(self):
        out, err = self.f([{"base": "황건적덱"}, {"base": "황건적덱"},
                           {"base": "", "name": "  내  덱 ", "f": "추형진", "h": ["조조", "유비", "손권"], "t": [["기문둔갑", ""], [], ["팔방전", "신의 가호", "기문둔갑"]]},
                           {"base": "위덱", "name": "내 덱", "f": "없는진", "h": ["관우", "조조"], "t": []}], HD, SKD, FORMS)
        self.assertIsNone(err)
        self.assertEqual(out[0], {"base": "황건적덱"})
        self.assertEqual(len(out), 3)                                   # 같은 티어덱은 한 번만
        self.assertEqual(out[1], {"base": "", "name": "내 덱", "f": "추형진", "h": ["조조", "유비", "손권"], "t": [["기문둔갑"], [], ["팔방전", "신의 가호"]]})
        self.assertEqual(out[2]["name"], "내 덱 2")                     # 이름이 겹치면 번호를 붙인다
        self.assertEqual(out[2]["f"], "")
        self.assertEqual(out[2]["h"], ["관우", "조조", ""])

    def test_rejects(self):
        bad = [[], "x", [{"base": ""}], [{"base": "a"}] * 0 + [{"base": str(i)} for i in range(self.max + 1)],
               [{"name": "x", "h": ["없는장수", "조조", "유비"], "t": []}],
               [{"name": "x", "h": ["조조", "조조", "유비"], "t": []}],
               [{"name": "x", "h": ["조조", "손권", "유비"], "t": [["없는전법"]]}],
               [{"name": "x", "h": "조조", "t": []}]]
        for b in bad:
            out, err = self.f(b, HD, SKD, FORMS)
            self.assertIsNone(out, b); self.assertTrue(err, b)


if __name__ == "__main__":
    unittest.main()

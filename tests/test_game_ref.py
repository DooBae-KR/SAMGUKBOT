"""열전·금인장 병법 데이터(game_data, migrations/010)와 시뮬레이션 반영 확인."""
import json, shutil, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))


class GameRef(unittest.TestCase):
    def test_data_and_sql_match(self):
        yj = json.loads((ROOT / "game_data/yeoljeon.json").read_text(encoding="utf-8"))
        bf = json.loads((ROOT / "game_data/byeongbeop.json").read_text(encoding="utf-8"))
        sql = (ROOT / "migrations/010_sam_game_yeoljeon_byeongbeop.sql").read_text(encoding="utf-8")
        self.assertEqual(len({(y["name"], tuple(sorted(y["heroes"]))) for y in yj}), len(yj))
        self.assertEqual(len({(b["hero"], b["name"]) for b in bf}), len(bf))
        self.assertIn(f"{len(yj)}, {len(bf)} 이면 정상", sql)
        for y in yj: self.assertIn(f"$q${y['name']}$q$", sql)
        for b in bf: self.assertIn(f"$q${b['effect']}$q$", sql)

    @unittest.skipUnless(shutil.which("node"), "node 필요")
    def test_engine(self):
        import re
        s = (ROOT / "tier_template.html").read_text(encoding="utf-8")
        sd, _ = json.JSONDecoder().raw_decode(s[s.index("const SD=") + 9:])
        for f in ("tests/check_game_ref.cjs", "tests/check_game_cond.cjs", "tests/check_battle_1230.cjs", "tests/check_battle_1231.cjs", "tests/check_battle_0101.cjs", "tests/check_triggers.cjs"):
            r = subprocess.run(["node", f], cwd=ROOT, input=json.dumps({"HD": sd["HD"], "SKD": sd["SKD"]}), text=True, capture_output=True)
            self.assertEqual(r.returncode, 0, f + "\n" + r.stderr)


if __name__ == "__main__":
    unittest.main()

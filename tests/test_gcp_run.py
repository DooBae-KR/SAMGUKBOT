import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("gcp_run", Path(__file__).resolve().parents[1] / "deploy" / "gcp" / "run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def test_parse_keeps_spaces_and_commas():
    env = run.parse("OFFICER_TITLES=태위,군주,진군 장군,무군 장군\nMEMBER_ROLE=동맹원\n")
    assert env["OFFICER_TITLES"] == "태위,군주,진군 장군,무군 장군"
    assert env["MEMBER_ROLE"] == "동맹원"


def test_parse_skips_comments_blank_and_strips_quotes():
    env = run.parse('# 주석\n\nexport A="x y"\nB=\'1\'\nC=a=b\nnot a line\n')
    assert env == {"A": "x y", "B": "1", "C": "a=b"}


def test_app_dir_is_repo_root():
    assert (run.APP_DIR / "bot.py").exists()

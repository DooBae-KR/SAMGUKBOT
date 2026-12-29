"""한 디스코드 서버 안의 1군·2군 (units.py)."""
import pytest
import units

P = 1000


def two():
    d, a = units.add({}, P, "2군", "312", -5)
    d, b = units.add(d, P, "3군", "", -6)
    return d, a, b


def test_no_units_is_old_behaviour():
    assert units.mode({}, P, P, 7) == "edit"
    assert units.mode({}, P, -5, 7) is None


def test_add_ids_and_rank():
    d, a, b = two()
    assert (a, b) == (-5, -6) and units.ids(d, P) == [P, -5, -6]
    assert [units.rank(d, P, x) for x in (P, a, b)] == [1, 2, 3]
    assert units.label(d, P, a) == "2군" and units.label(d, P, P) == "본맹" and units.find(d, P, "1군") == P and units.find(d, P, "2군") == a and units.find(d, P, "x") is None
    with pytest.raises(ValueError): units.add(d, P, "2군", "", -9)
    d2, c = units.add(d, P, "4군", "", -5)         # 겹치는 ID는 비켜 간다
    assert c not in (P, a, b) and c < 0


def test_staff_scope():
    d, a, b = two()
    d = units.set_staff(d, P, 11, a)                 # 2군 간부
    assert units.mode(d, P, a, 11) == "edit" and units.mode(d, P, P, 11) is None and units.mode(d, P, b, 11) == "view"
    assert units.mode(d, P, P, 22) == "edit" and units.mode(d, P, a, 22) == "view"    # 지정 없음 = 1군 간부
    d = units.set_staff(d, P, 33, b)
    assert units.mode(d, P, a, 33) is None and units.mode(d, P, P, 33) is None and units.mode(d, P, b, 33) == "edit"
    assert units.mode(d, P, b, 44, admin=True) == "edit"
    d = units.set_staff(d, P, 11, P)
    assert units.mine(d, P, 11) == P


def test_remove_and_edit():
    d, a, b = two()
    d = units.set_staff(d, P, 11, a)
    d = units.edit(d, P, a, name="은하군", server="318")
    assert units.label(d, P, a) == "은하군" and d["items"][0]["server"] == "318"
    with pytest.raises(ValueError): units.edit(d, P, P, name="x")
    d = units.remove(d, P, a)
    assert units.ids(d, P) == [P, b] and units.mine(d, P, 11) == P
    with pytest.raises(ValueError): units.remove(d, P, P)

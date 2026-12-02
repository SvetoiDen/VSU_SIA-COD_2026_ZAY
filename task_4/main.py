from random import Random
from PlayerTop import PlayerTop as Leaderboard

from SkipList import SkipList


def test_skipList():
    sl = SkipList(rng=Random(0))
    assert len(sl) == 0 and not sl

    for v in (5, 10, 3, 7, 1):
        assert sl.insert(v)
    assert list(sl) == [1, 3, 5, 7, 10]
    assert sl.min() == 1 and sl.max() == 10

    assert not sl.insert(5)  # дубликат
    assert 5 in sl and 42 not in sl

    assert sl.delete(5)
    assert not sl.delete(5)
    assert list(sl) == [1, 3, 7, 10]

    sl.clear()
    assert len(sl) == 0 and sl._level == 0
    print("ok")


def run_leaderboard_tests() -> None:
    # ---------- 4.1 Равные очки, tie-break по меньшему ID ----------
    lb = Leaderboard()
    for pid, sc in [(33333333, 100), (11111111, 100), (22222222, 100)]:
        lb.set_score(pid, sc)
    assert lb.top_k(3) == [
        (11111111, 100), (22222222, 100), (33333333, 100)
    ]

    # ---------- 4.2 Смена лидера ----------
    lb.set_score(44444444, 200)
    assert lb.top_k(1) == [(44444444, 200)]
    lb.set_score(55555555, 300)
    assert lb.top_k(1) == [(55555555, 300)]
    lb.set_score(44444444, 500)  # перехват лидерства
    assert lb.top_k(1) == [(44444444, 500)]

    # ---------- 4.3 Повторная установка очков ----------
    lb.set_score(11111111, 50)  # 100 -> 50
    assert lb.top_k(3) == [
        (44444444, 500), (55555555, 300), (22222222, 100)
    ]
    assert len(lb) == 5  # 11111111 не задвоился
    lb.set_score(22222222, 100)  # идемпотентно
    assert len(lb) == 5
    lb.set_score(22222222, 999)  # прыжок вверх
    assert lb.top_k(2) == [(22222222, 999), (44444444, 500)]

    # ---------- 4.4 Удаление ----------
    assert lb.remove(22222222) is True
    assert lb.remove(22222222) is False  # второй раз — False
    assert 22222222 not in lb
    assert lb.top_k(10) == [
        (44444444, 500), (55555555, 300),
        (33333333, 100), (11111111, 50)
    ]
    assert lb.remove(33333333) is True
    assert lb.get_score(33333333) is None

    # ---------- 4.5 k = 0 и k > n ----------
    assert lb.top_k(0) == []
    assert lb.top_k(-5) == []
    assert lb.top_k(100) == lb.top_k(len(lb))

    # ---------- 4.6 Диапазон по очкам ----------
    lb2 = Leaderboard()
    data = [
        (10250132, 100), (20000001, 200), (30000002, 150),
        (40000003, 50), (50000004, 200),
    ]
    for pid, sc in data:
        lb2.set_score(pid, sc)

    # порядок в таблице:
    #   20000001=200, 50000004=200, 30000002=150, 10250132=100, 40000003=50
    assert lb2.by_score_range(0, 1000) == [
        (20000001, 200), (50000004, 200), (30000002, 150),
        (10250132, 100), (40000003, 50),
    ]
    assert lb2.by_score_range(100, 200) == [
        (20000001, 200), (50000004, 200), (30000002, 150), (10250132, 100),
    ]
    assert lb2.by_score_range(150, 150) == [(30000002, 150)]
    assert lb2.by_score_range(200, 200) == [
        (20000001, 200), (50000004, 200)
    ]
    assert lb2.by_score_range(0, 40) == []
    assert lb2.by_score_range(50, 40) == []  # lo > hi

    # ---------- 4.7 Удаление + возврат на границе ----------
    lb2.remove(20000001)
    assert lb2.by_score_range(200, 200) == [(50000004, 200)]
    lb2.set_score(20000001, 200)
    assert lb2.by_score_range(200, 200) == [
        (20000001, 200), (50000004, 200)
    ]

    # ---------- 4.8 Пустая таблица ----------
    empty = Leaderboard()
    assert empty.top_k(5) == []
    assert empty.by_score_range(0, 1000) == []
    assert len(empty) == 0
    assert empty.remove(12345678) is False

    # ---------- 4.9 Отрицательные очки ----------
    lb3 = Leaderboard()
    for pid, sc in [
        (10000001, -10), (10000002, 0),
        (10000003, -5), (10000004, -10),
    ]:
        lb3.set_score(pid, sc)
    assert lb3.top_k(10) == [
        (10000002, 0), (10000003, -5), (10000001, -10), (10000004, -10)
    ]
    assert lb3.by_score_range(-10, -5) == [
        (10000003, -5), (10000001, -10), (10000004, -10)
    ]

    # ---------- 4.10 Модельное сравнение на случайных int-ID ----------
    import random as _r

    for seed in range(5):
        rng = _r.Random(seed)
        ref: dict[int, int] = {}
        lbx = Leaderboard(rng=_r.Random(seed))

        for _ in range(500):
            op = rng.random()
            pid = rng.randint(10_000_000, 99_999_999)  # 8-значные ID
            if op < 0.6:
                sc = rng.randint(-100, 100)
                lbx.set_score(pid, sc)
                ref[pid] = sc
            elif op < 0.85:
                removed = lbx.remove(pid)
                assert removed == (pid in ref)
                ref.pop(pid, None)
            else:
                k = rng.randint(0, 10)
                expected = sorted(
                    ref.items(), key=lambda t: (-t[1], t[0])
                )[:k]
                assert lbx.top_k(k) == expected

        expected_all = sorted(ref.items(), key=lambda t: (-t[1], t[0]))
        assert lbx.top_k(len(ref) + 5) == expected_all

        lo = rng.randint(-100, 50)
        hi = lo + rng.randint(0, 100)
        expected_range = [(p, s) for p, s in expected_all if lo <= s <= hi]
        assert lbx.by_score_range(lo, hi) == expected_range

    print("all leaderboard tests passed")


if __name__ == "__main__":
    test_skipList()
    run_leaderboard_tests()

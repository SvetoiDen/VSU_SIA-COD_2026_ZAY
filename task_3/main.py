from random import Random
from typing import Iterable, List, Tuple, Iterator
from TopFilmCost import TopFilmCost


def top_k(requests: Iterable[Tuple[str, int]], k: int) -> List[str]:
    tk = TopFilmCost(k)
    for arrival, (rid, cost) in enumerate(requests):
        tk.add(rid, cost, arrival)
    return tk.result()


def generate_requests(n: int, seed: int = 0) -> Iterator[Tuple[str, int]]:
    """Ленивый генератор n заявок (id, cost), cost ∈ [1, 1000]."""
    rng = Random(seed)
    for i in range(n):
        yield f"id_{i:09d}", rng.randint(1, 1000)


def run_tests() -> None:
    # k = 0
    assert top_k([("a", 5), ("b", 10)], 0) == []

    # k = 1
    reqs = [("a", 5), ("b", 10), ("c", 7), ("d", 10)]
    # b и d одинаковы по cost, но b поступила раньше
    assert top_k(reqs, 1) == ["b"]

    # k больше числа заявок
    reqs = [("a", 5), ("b", 10), ("c", 7)]
    assert top_k(reqs, 5) == ["b", "c", "a"]

    # равные стоимости: выигрывают более ранние
    reqs = [("a", 10), ("b", 10), ("c", 10), ("d", 10)]
    assert top_k(reqs, 3) == ["a", "b", "c"]

    # смешанный случай
    reqs = [("a", 10), ("b", 9), ("c", 10), ("d", 8), ("e", 9)]
    # cost=10: a, c; затем cost=9: b (раньше e)
    assert top_k(reqs, 3) == ["a", "c", "b"]

    # отрицательные стоимости
    reqs = [("a", -5), ("b", -1), ("c", -3)]
    assert top_k(reqs, 2) == ["b", "c"]

    # Под большие значения кучи и K
    reqs = {n: list(generate_requests(n, seed=n)) for n in [256, 1024, 16384]}
    assert top_k(reqs[256], k=20) == ['id_000000119', 'id_000000097', 'id_000000210', 'id_000000214', 'id_000000162',
                                      'id_000000054', 'id_000000217', 'id_000000061', 'id_000000058', 'id_000000122',
                                      'id_000000177', 'id_000000228', 'id_000000198', 'id_000000155', 'id_000000018',
                                      'id_000000030', 'id_000000094', 'id_000000128', 'id_000000076', 'id_000000239']
    assert top_k(reqs[1024], k=30) == ['id_000000068', 'id_000000084', 'id_000000647', 'id_000000787', 'id_000000713',
                                       'id_000000433', 'id_000000199', 'id_000000327', 'id_000000570', 'id_000001003',
                                       'id_000000657', 'id_000000054', 'id_000000621', 'id_000000813', 'id_000001023',
                                       'id_000000789', 'id_000000107', 'id_000000936', 'id_000000045', 'id_000000080',
                                       'id_000000014', 'id_000000437', 'id_000000746', 'id_000000933', 'id_000000853',
                                       'id_000000761', 'id_000000676', 'id_000000868', 'id_000000328', 'id_000000118']
    assert top_k(reqs[16384], k=40) == ['id_000001274', 'id_000001772', 'id_000003738', 'id_000004937', 'id_000005860',
                                        'id_000006165', 'id_000006485', 'id_000006805', 'id_000007008', 'id_000007331',
                                        'id_000008397', 'id_000008498', 'id_000009515', 'id_000010023', 'id_000010793',
                                        'id_000010832', 'id_000013683', 'id_000015839', 'id_000015925', 'id_000000608',
                                        'id_000002909', 'id_000003207', 'id_000004743', 'id_000005070', 'id_000005611',
                                        'id_000006011', 'id_000008960', 'id_000010528', 'id_000011277', 'id_000013377',
                                        'id_000015509', 'id_000015514', 'id_000000627', 'id_000002010', 'id_000004327',
                                        'id_000004862', 'id_000005994', 'id_000006234', 'id_000007276', 'id_000009376']

    print("all tests passed")


if __name__ == "__main__":
    run_tests()

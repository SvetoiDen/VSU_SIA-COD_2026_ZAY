from typing import Dict, List, Optional, Tuple, Iterator, Any
from SkipList import SkipList


class PlayerTop:
    def __init__(self, rng=None) -> None:
        self._sl = SkipList(rng=rng)
        self._scores: Dict[int, int] = {}

    # ---------- мутации ----------

    def set_score(self, player_id: int, score: int) -> None:
        old = self._scores.get(player_id)
        if old is not None:
            self._sl.delete((-old, player_id))
        self._scores[player_id] = score
        self._sl.insert((-score, player_id))

    def remove(self, player_id: int) -> bool:
        if player_id not in self._scores:
            return False
        score = self._scores.pop(player_id)
        self._sl.delete((-score, player_id))
        return True

    def top_k(self, k: int) -> List[Tuple[int, int]]:
        if k <= 0:
            return []
        result: List[Tuple[int, int]] = []
        for neg_score, player_id in self._sl:
            if len(result) >= k:
                break
            result.append((player_id, -neg_score))
        return result

    def by_score_range(self, low: int, high: int) -> List[Tuple[int, int]]:
        if low > high:
            return []
        start_key = (-high, float("-inf"))
        end_key = (-low, float("inf"))
        return [(pid, -neg) for neg, pid in self._range_iter(start_key, end_key)]

    def _range_iter(self, lo, hi) -> Iterator[Any]:
        if lo > hi:
            return
        x = self._sl.head
        for i in range(self._sl.level, -1, -1):
            while x.forward[i] is not None and x.forward[i].value < lo:
                x = x.forward[i]
        x = x.forward[0]
        while x is not None and x.value <= hi:
            yield x.value
            x = x.forward[0]

    def get_score(self, player_id: int) -> Optional[int]:
        return self._scores.get(player_id)

    def __len__(self) -> int:
        return len(self._scores)

    def __contains__(self, player_id: int) -> bool:
        return player_id in self._scores

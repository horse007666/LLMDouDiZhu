from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Iterator

from .cards import Card, sort_cards


class ComboType(Enum):
    SINGLE = "单张"
    PAIR = "对子"
    TRIPLE = "三张"
    TRIPLE_SINGLE = "三带一"
    TRIPLE_PAIR = "三带一对"
    STRAIGHT = "顺子"
    PAIR_STRAIGHT = "连对"
    AIRPLANE = "飞机"
    AIRPLANE_SINGLES = "飞机带单牌"
    AIRPLANE_PAIRS = "飞机带对子"
    FOUR_TWO_SINGLES = "四带二"
    FOUR_TWO_PAIRS = "四带两对"
    BOMB = "炸弹"
    ROCKET = "王炸"


@dataclass(frozen=True, slots=True)
class Move:
    kind: ComboType
    main_rank: int
    cards: tuple[Card, ...]
    chain_length: int = 1

    @property
    def name(self) -> str:
        return self.kind.value

    def beats(self, other: Move | None) -> bool:
        if other is None:
            return True
        if self.kind is ComboType.ROCKET:
            return other.kind is not ComboType.ROCKET
        if other.kind is ComboType.ROCKET:
            return False
        if self.kind is ComboType.BOMB and other.kind is not ComboType.BOMB:
            return True
        if self.kind is not ComboType.BOMB and other.kind is ComboType.BOMB:
            return False
        return (
            self.kind is other.kind
            and len(self.cards) == len(other.cards)
            and self.chain_length == other.chain_length
            and self.main_rank > other.main_rank
        )


def _consecutive(ranks: Iterable[int]) -> bool:
    ordered = sorted(ranks)
    return all(right == left + 1 for left, right in zip(ordered, ordered[1:]))


def _sequences(ranks: Iterable[int], length: int) -> Iterator[list[int]]:
    ordered = sorted(set(ranks))
    run: list[int] = []
    for rank in ordered + [100]:
        if run and rank != run[-1] + 1:
            if len(run) >= length:
                for start in range(len(run) - length + 1):
                    yield run[start : start + length]
            run = []
        if rank <= 14:
            run.append(rank)
    if len(run) >= length:
        for start in range(len(run) - length + 1):
            yield run[start : start + length]


def _find_airplane(
    counts: Counter[int], card_count: int, group_count: int, wing: str | None
) -> Move | None:
    if group_count < 2:
        return None
    body_cards = 3 * group_count
    expected = {
        None: body_cards,
        "single": body_cards + group_count,
        "pair": body_cards + 2 * group_count,
    }[wing]
    if card_count != expected:
        return None

    triple_ranks = [rank for rank, count in counts.items() if count >= 3 and rank <= 14]
    for body in _sequences(triple_ranks, group_count):
        remaining = counts.copy()
        for rank in body:
            remaining[rank] -= 3
            if not remaining[rank]:
                del remaining[rank]
        valid_wings = True
        if wing == "pair":
            valid_wings = bool(remaining) and all(count == 2 for count in remaining.values())
        if valid_wings:
            kind = {
                None: ComboType.AIRPLANE,
                "single": ComboType.AIRPLANE_SINGLES,
                "pair": ComboType.AIRPLANE_PAIRS,
            }[wing]
            return Move(kind, max(body), (), group_count)
    return None


def analyze_cards(cards: Iterable[Card]) -> Move | None:
    selected = tuple(sort_cards(tuple(cards)))
    count = len(selected)
    if not count:
        return None
    counts = Counter(card.rank for card in selected)
    ranks = set(counts)
    values = sorted(counts.values(), reverse=True)

    def move(kind: ComboType, main_rank: int, chain_length: int = 1) -> Move:
        return Move(kind, main_rank, selected, chain_length)

    if count == 2 and ranks == {16, 17}:
        return move(ComboType.ROCKET, 17)
    if count == 4 and len(counts) == 1:
        return move(ComboType.BOMB, selected[0].rank)
    if count == 1:
        return move(ComboType.SINGLE, selected[0].rank)
    if count == 2 and len(counts) == 1:
        return move(ComboType.PAIR, selected[0].rank)
    if count == 3 and len(counts) == 1:
        return move(ComboType.TRIPLE, selected[0].rank)
    if count == 4 and values == [3, 1]:
        return move(ComboType.TRIPLE_SINGLE, next(rank for rank, n in counts.items() if n == 3))
    if count == 5 and values == [3, 2]:
        return move(ComboType.TRIPLE_PAIR, next(rank for rank, n in counts.items() if n == 3))

    if count >= 5 and all(n == 1 for n in counts.values()) and max(ranks) <= 14:
        if _consecutive(ranks):
            return move(ComboType.STRAIGHT, max(ranks), count)
    if count >= 6 and count % 2 == 0 and all(n == 2 for n in counts.values()):
        if max(ranks) <= 14 and _consecutive(ranks):
            return move(ComboType.PAIR_STRAIGHT, max(ranks), count // 2)

    for wing, divisor in ((None, 3), ("single", 4), ("pair", 5)):
        if count % divisor == 0:
            airplane = _find_airplane(counts, count, count // divisor, wing)
            if airplane:
                return move(airplane.kind, airplane.main_rank, airplane.chain_length)

    if count == 6 and 4 in counts.values():
        return move(ComboType.FOUR_TWO_SINGLES, next(rank for rank, n in counts.items() if n == 4))
    if count == 8 and values == [4, 2, 2]:
        return move(ComboType.FOUR_TWO_PAIRS, next(rank for rank, n in counts.items() if n == 4))
    return None

from __future__ import annotations

import random
from collections import Counter
from typing import Iterable, Iterator

from .cards import Card, card_sort_key
from .rules import ComboType, Move, analyze_cards


def _all_sequences(ranks: Iterable[int], minimum: int) -> Iterator[list[int]]:
    ordered = sorted(set(ranks))
    run: list[int] = []
    for rank in ordered + [100]:
        if run and rank != run[-1] + 1:
            for length in range(minimum, len(run) + 1):
                for start in range(len(run) - length + 1):
                    yield run[start : start + length]
            run = []
        if rank <= 14:
            run.append(rank)
    for length in range(minimum, len(run) + 1):
        for start in range(len(run) - length + 1):
            yield run[start : start + length]


def generate_moves(hand: list[Card]) -> list[Move]:
    by_rank: dict[int, list[Card]] = {}
    for card in hand:
        by_rank.setdefault(card.rank, []).append(card)
    for cards in by_rank.values():
        cards.sort(key=card_sort_key)

    moves: list[Move] = []
    seen: set[tuple[Card, ...]] = set()

    def add(cards: Iterable[Card]) -> None:
        key = tuple(sorted(cards, key=card_sort_key))
        if key in seen:
            return
        move = analyze_cards(key)
        if move:
            seen.add(key)
            moves.append(move)

    ranks = sorted(by_rank)
    for rank in ranks:
        cards = by_rank[rank]
        for size in range(1, len(cards) + 1):
            add(cards[:size])
    if 16 in by_rank and 17 in by_rank:
        add((by_rank[16][0], by_rank[17][0]))

    triple_ranks = [rank for rank in ranks if len(by_rank[rank]) >= 3]
    for rank in triple_ranks:
        body = by_rank[rank][:3]
        for wing_rank in ranks:
            if wing_rank == rank:
                continue
            add(body + [by_rank[wing_rank][0]])
            if len(by_rank[wing_rank]) >= 2:
                add(body + by_rank[wing_rank][:2])

    normal_ranks = [rank for rank in ranks if rank <= 14]
    for sequence in _all_sequences(normal_ranks, 5):
        add([by_rank[rank][0] for rank in sequence])
    pair_ranks = [rank for rank in normal_ranks if len(by_rank[rank]) >= 2]
    for sequence in _all_sequences(pair_ranks, 3):
        add([card for rank in sequence for card in by_rank[rank][:2]])

    for body in _all_sequences(triple_ranks, 2):
        body_cards = [card for rank in body for card in by_rank[rank][:3]]
        add(body_cards)
        remaining = hand.copy()
        for card in body_cards:
            remaining.remove(card)
        if len(remaining) >= len(body):
            add(body_cards + sorted(remaining, key=card_sort_key)[: len(body)])
        pair_wing_ranks = [
            rank for rank in sorted(set(card.rank for card in remaining))
            if sum(card.rank == rank for card in remaining) >= 2
        ]
        if len(pair_wing_ranks) >= len(body):
            wings = [
                card
                for rank in pair_wing_ranks[: len(body)]
                for card in [card for card in remaining if card.rank == rank][:2]
            ]
            add(body_cards + wings)

    for rank in ranks:
        if len(by_rank[rank]) != 4:
            continue
        four = by_rank[rank]
        remaining = hand.copy()
        for card in four:
            remaining.remove(card)
        if len(remaining) >= 2:
            add(four + sorted(remaining, key=card_sort_key)[:2])
        pair_ranks = [
            other for other in ranks
            if other != rank and len(by_rank[other]) >= 2
        ]
        if len(pair_ranks) >= 2:
            add(four + by_rank[pair_ranks[0]][:2] + by_rank[pair_ranks[1]][:2])
    return moves


def choose_move(hand: list[Card], target: Move | None = None) -> list[Card] | None:
    candidates = [move for move in generate_moves(hand) if move.beats(target)]
    if not candidates:
        return None
    bombs = {ComboType.BOMB, ComboType.ROCKET}
    finishing = [move for move in candidates if len(move.cards) == len(hand)]
    if finishing:
        return list(finishing[0].cards)
    non_bombs = [move for move in candidates if move.kind not in bombs]
    if non_bombs:
        candidates = non_bombs
    if target is None:
        chosen = min(candidates, key=lambda move: (-len(move.cards), move.main_rank))
    else:
        chosen = min(candidates, key=lambda move: (move.kind in bombs, move.main_rank, len(move.cards)))
    return list(chosen.cards)


def choose_bid(hand: list[Card], rng: random.Random | None = None) -> bool:
    rng = rng or random.Random()
    counts = Counter(card.rank for card in hand)
    score = 0.0
    score += 3 * sum(count == 4 for count in counts.values())
    score += 6 if counts[16] and counts[17] else 0
    score += 2 * counts[17] + 1.5 * counts[16]
    score += counts[15] + 0.25 * counts[14]
    return score >= 5.5 or (score >= 3 and rng.random() < 0.35)

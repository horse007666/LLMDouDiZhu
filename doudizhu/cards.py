from __future__ import annotations

import random
from dataclasses import dataclass


SUITS = ("♠", "♥", "♣", "♦")
RANK_NAMES = {
    11: "J",
    12: "Q",
    13: "K",
    14: "A",
    15: "2",
    16: "小王",
    17: "大王",
}


@dataclass(frozen=True, slots=True)
class Card:
    rank: int
    suit: str | None = None

    def __post_init__(self) -> None:
        if not 3 <= self.rank <= 17:
            raise ValueError("无效的牌面点数")
        if self.rank <= 15 and self.suit not in SUITS:
            raise ValueError("普通牌必须有有效花色")
        if self.rank >= 16 and self.suit is not None:
            raise ValueError("王牌没有花色")

    @property
    def rank_name(self) -> str:
        return RANK_NAMES.get(self.rank, str(self.rank))

    @property
    def label(self) -> str:
        return self.rank_name if self.suit is None else f"{self.suit}{self.rank_name}"

    @property
    def is_red(self) -> bool:
        return self.suit in ("♥", "♦") or self.rank == 17


def card_sort_key(card: Card) -> tuple[int, int]:
    suit_order = SUITS.index(card.suit) if card.suit in SUITS else -1
    return -card.rank, suit_order


def sort_cards(cards: list[Card] | tuple[Card, ...]) -> list[Card]:
    return sorted(cards, key=card_sort_key)


def create_deck() -> list[Card]:
    deck = [Card(rank, suit) for rank in range(3, 16) for suit in SUITS]
    deck.extend((Card(16), Card(17)))
    return deck


def deal_cards(
    rng: random.Random | None = None,
) -> tuple[list[list[Card]], list[Card]]:
    """洗牌后轮流发出 51 张牌，剩余三张作为底牌。"""
    rng = rng or random.Random()
    deck = create_deck()
    rng.shuffle(deck)
    hands = [sort_cards(deck[index:51:3]) for index in range(3)]
    return hands, sort_cards(deck[51:])

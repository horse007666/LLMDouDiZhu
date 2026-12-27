from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum

from .cards import Card, deal_cards, sort_cards
from .rules import Move, analyze_cards


class Phase(Enum):
    READY = "ready"
    BIDDING = "bidding"
    PLAYING = "playing"
    GAME_OVER = "game_over"


@dataclass(slots=True)
class Player:
    name: str
    hand: list[Card] = field(default_factory=list)
    is_landlord: bool = False


class Game:
    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.players = [Player("你"), Player("电脑·夏雨"), Player("电脑·陈冬")]
        self.bottom_cards: list[Card] = []
        self.phase = Phase.READY
        self.current_player = 0
        self.landlord: int | None = None
        self.last_move: Move | None = None
        self.last_player: int | None = None
        self.winner: int | None = None
        self.bid_history: list[tuple[int, bool]] = []
        self._bidder: int | None = None
        self._pass_count = 0

    def new_game(self) -> None:
        hands, self.bottom_cards = deal_cards(self.rng)
        for player, hand in zip(self.players, hands):
            player.hand = hand
            player.is_landlord = False
        self.phase = Phase.BIDDING
        self.current_player = 0
        self.landlord = None
        self.last_move = None
        self.last_player = None
        self.winner = None
        self.bid_history = []
        self._bidder = None
        self._pass_count = 0

    def submit_bid(self, player_index: int, bid: bool) -> str:
        if self.phase is not Phase.BIDDING or player_index != self.current_player:
            raise ValueError("现在不能进行该叫分操作")
        self.bid_history.append((player_index, bid))
        if bid:
            self._bidder = player_index

        if len(self.bid_history) == 3:
            if self._bidder is None:
                self.new_game()
                return "redeal"
            self._start_play(self._bidder)
            return "start_play"

        self.current_player = (self.current_player + 1) % 3
        return "continue"

    def _start_play(self, landlord: int) -> None:
        self.landlord = landlord
        self.players[landlord].is_landlord = True
        self.players[landlord].hand = sort_cards(
            self.players[landlord].hand + self.bottom_cards
        )
        self.phase = Phase.PLAYING
        self.current_player = landlord
        self.last_move = None
        self.last_player = None
        self._pass_count = 0

    def play_cards(self, player_index: int, cards: list[Card] | tuple[Card, ...]) -> Move:
        if self.phase is not Phase.PLAYING or player_index != self.current_player:
            raise ValueError("还没轮到这位玩家")
        move = analyze_cards(cards)
        if move is None:
            raise ValueError("所选牌不符合斗地主牌型")

        remaining = self.players[player_index].hand.copy()
        for card in cards:
            if card not in remaining:
                raise ValueError("不能出手中没有的牌")
            remaining.remove(card)
        target = self.last_move if self.last_player != player_index else None
        if not move.beats(target):
            raise ValueError("所选牌不能压过上家")

        self.players[player_index].hand = sort_cards(remaining)
        self.last_move = move
        self.last_player = player_index
        self._pass_count = 0
        if not remaining:
            self.phase = Phase.GAME_OVER
            self.winner = player_index
        else:
            self.current_player = (self.current_player + 1) % 3
        return move

    def pass_turn(self, player_index: int) -> None:
        if self.phase is not Phase.PLAYING or player_index != self.current_player:
            raise ValueError("还没轮到这位玩家")
        if self.last_move is None or self.last_player == player_index:
            raise ValueError("新一轮必须出牌")
        self._pass_count += 1
        self.current_player = (self.current_player + 1) % 3
        if self._pass_count == 2:
            self.last_move = None
            self.last_player = None
            self._pass_count = 0

    @property
    def winner_text(self) -> str:
        if self.winner is None:
            return ""
        side = "地主" if self.winner == self.landlord else "农民"
        return f"{self.players[self.winner].name}获胜，{side}阵营胜利！"

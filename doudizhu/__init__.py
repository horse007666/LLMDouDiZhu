"""一个使用 Tkinter 的单机斗地主游戏。"""

from .cards import Card, create_deck, deal_cards
from .game import Game, Phase
from .rules import ComboType, Move, analyze_cards

__all__ = [
    "Card",
    "ComboType",
    "Game",
    "Move",
    "Phase",
    "analyze_cards",
    "create_deck",
    "deal_cards",
]

__version__ = "1.0.0"

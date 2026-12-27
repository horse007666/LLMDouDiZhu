import random
import unittest
from collections import Counter

from doudizhu.ai import choose_bid, choose_move, generate_moves
from doudizhu.cards import Card, SUITS, card_sort_key, create_deck, deal_cards
from doudizhu.game import Game, Phase
from doudizhu.rules import ComboType, Move, analyze_cards


def make_cards(*ranks: int) -> list[Card]:
    seen: Counter[int] = Counter()
    cards = []
    for rank in ranks:
        suit = None if rank >= 16 else SUITS[seen[rank]]
        cards.append(Card(rank, suit))
        seen[rank] += 1
    return cards


class CardsTests(unittest.TestCase):
    def test_deck_has_54_unique_cards(self) -> None:
        deck = create_deck()
        self.assertEqual(len(deck), 54)
        self.assertEqual(len(set(deck)), 54)
        self.assertEqual(sum(card.rank >= 16 for card in deck), 2)

    def test_deal_is_complete_and_reproducible(self) -> None:
        hands, bottom = deal_cards(random.Random(42))
        hands_again, bottom_again = deal_cards(random.Random(42))
        self.assertEqual([len(hand) for hand in hands], [17, 17, 17])
        self.assertEqual(len(bottom), 3)
        all_cards = [card for hand in hands for card in hand] + bottom
        self.assertEqual(set(all_cards), set(create_deck()))
        self.assertEqual((hands, bottom), (hands_again, bottom_again))
        for hand in hands:
            self.assertEqual(hand, sorted(hand, key=card_sort_key))


class RulesTests(unittest.TestCase):
    def test_supported_combinations(self) -> None:
        cases = [
            ((3,), ComboType.SINGLE, 3, 1),
            ((3, 3), ComboType.PAIR, 3, 1),
            ((3, 3, 3), ComboType.TRIPLE, 3, 1),
            ((3, 3, 3, 4), ComboType.TRIPLE_SINGLE, 3, 1),
            ((3, 3, 3, 4, 4), ComboType.TRIPLE_PAIR, 3, 1),
            ((3, 4, 5, 6, 7), ComboType.STRAIGHT, 7, 5),
            ((3, 3, 4, 4, 5, 5), ComboType.PAIR_STRAIGHT, 5, 3),
            ((3, 3, 3, 4, 4, 4), ComboType.AIRPLANE, 4, 2),
            ((3, 3, 3, 4, 4, 4, 5, 6), ComboType.AIRPLANE_SINGLES, 4, 2),
            ((3, 3, 3, 4, 4, 4, 5, 5, 6, 6), ComboType.AIRPLANE_PAIRS, 4, 2),
            ((7, 7, 7, 7, 3, 4), ComboType.FOUR_TWO_SINGLES, 7, 1),
            ((7, 7, 7, 7, 3, 3, 4, 4), ComboType.FOUR_TWO_PAIRS, 7, 1),
            ((9, 9, 9, 9), ComboType.BOMB, 9, 1),
            ((16, 17), ComboType.ROCKET, 17, 1),
        ]
        for ranks, kind, main_rank, chain_length in cases:
            with self.subTest(kind=kind):
                move = analyze_cards(make_cards(*ranks))
                self.assertIsNotNone(move)
                self.assertEqual(move.kind, kind)
                self.assertEqual(move.main_rank, main_rank)
                self.assertEqual(move.chain_length, chain_length)

    def test_invalid_combinations(self) -> None:
        cases = [
            (),
            (3, 4),
            (10, 11, 12, 13, 15),
            (3, 3, 4, 4, 15, 15),
            (3, 3, 3, 5, 5, 6),
            (3, 3, 3, 5, 5, 5, 7, 8),
        ]
        for ranks in cases:
            with self.subTest(ranks=ranks):
                self.assertIsNone(analyze_cards(make_cards(*ranks)))

    def test_move_comparison(self) -> None:
        ace = analyze_cards(make_cards(14))
        king = analyze_cards(make_cards(13))
        bomb = analyze_cards(make_cards(8, 8, 8, 8))
        higher_bomb = analyze_cards(make_cards(9, 9, 9, 9))
        rocket = analyze_cards(make_cards(16, 17))
        self.assertTrue(ace.beats(king))
        self.assertFalse(king.beats(ace))
        self.assertTrue(bomb.beats(ace))
        self.assertTrue(higher_bomb.beats(bomb))
        self.assertTrue(rocket.beats(higher_bomb))
        self.assertFalse(higher_bomb.beats(rocket))

    def test_straights_must_have_same_length(self) -> None:
        short = analyze_cards(make_cards(3, 4, 5, 6, 7))
        long = analyze_cards(make_cards(4, 5, 6, 7, 8, 9))
        self.assertFalse(long.beats(short))


class GameTests(unittest.TestCase):
    def setUp(self) -> None:
        self.game = Game(random.Random(7))
        self.game.new_game()

    def test_bidding_gives_bottom_cards_to_landlord(self) -> None:
        bottom = set(self.game.bottom_cards)
        self.assertEqual(self.game.submit_bid(0, True), "continue")
        self.assertEqual(self.game.submit_bid(1, False), "continue")
        self.assertEqual(self.game.submit_bid(2, False), "start_play")
        self.assertEqual(self.game.landlord, 0)
        self.assertEqual(self.game.current_player, 0)
        self.assertEqual(len(self.game.players[0].hand), 20)
        self.assertTrue(bottom.issubset(self.game.players[0].hand))

    def test_last_bidder_becomes_landlord(self) -> None:
        self.game.submit_bid(0, False)
        self.game.submit_bid(1, True)
        self.game.submit_bid(2, True)
        self.assertEqual(self.game.landlord, 2)
        self.assertTrue(self.game.players[2].is_landlord)

    def test_all_pass_redeals(self) -> None:
        old_hand = self.game.players[0].hand
        self.game.submit_bid(0, False)
        self.game.submit_bid(1, False)
        self.assertEqual(self.game.submit_bid(2, False), "redeal")
        self.assertEqual(self.game.phase, Phase.BIDDING)
        self.assertEqual(self.game.current_player, 0)
        self.assertEqual(self.game.bid_history, [])
        self.assertEqual(len(self.game.players[0].hand), 17)
        self.assertNotEqual(old_hand, self.game.players[0].hand)

    def prepare_playing_hand(self) -> None:
        self.game.phase = Phase.PLAYING
        self.game.current_player = 0
        self.game.landlord = 0
        self.game.players[0].is_landlord = True
        self.game.players[0].hand = make_cards(3, 14)
        self.game.players[1].hand = make_cards(4)
        self.game.players[2].hand = make_cards(5)
        self.game.last_move = None
        self.game.last_player = None
        self.game._pass_count = 0

    def test_two_passes_start_a_new_trick(self) -> None:
        self.prepare_playing_hand()
        self.game.play_cards(0, make_cards(3))
        self.game.pass_turn(1)
        self.game.pass_turn(2)
        self.assertEqual(self.game.current_player, 0)
        self.assertIsNone(self.game.last_move)
        self.assertIsNone(self.game.last_player)
        with self.assertRaises(ValueError):
            self.game.pass_turn(0)

    def test_weaker_card_cannot_beat_previous_move(self) -> None:
        self.prepare_playing_hand()
        self.game.play_cards(0, make_cards(14))
        with self.assertRaises(ValueError):
            self.game.play_cards(1, make_cards(4))
        self.assertEqual(len(self.game.players[1].hand), 1)

    def test_empty_hand_ends_game(self) -> None:
        self.prepare_playing_hand()
        self.game.players[0].hand = make_cards(3)
        self.game.play_cards(0, make_cards(3))
        self.assertEqual(self.game.phase, Phase.GAME_OVER)
        self.assertEqual(self.game.winner, 0)
        self.assertIn("地主阵营胜利", self.game.winner_text)


class AITests(unittest.TestCase):
    def test_ai_finds_smallest_card_that_beats_target(self) -> None:
        target = analyze_cards(make_cards(5))
        choice = choose_move(make_cards(3, 6, 14), target)
        self.assertEqual(choice, make_cards(6))

    def test_ai_passes_when_it_cannot_beat_target(self) -> None:
        target = analyze_cards(make_cards(15))
        self.assertIsNone(choose_move(make_cards(3, 6, 14), target))

    def test_every_generated_move_is_legal(self) -> None:
        hand = make_cards(3, 3, 3, 4, 4, 4, 5, 5, 6, 7, 8, 9, 10, 16, 17)
        moves = generate_moves(hand)
        self.assertTrue(moves)
        self.assertTrue(any(move.kind is ComboType.ROCKET for move in moves))
        self.assertTrue(any(move.kind is ComboType.AIRPLANE for move in moves))
        for move in moves:
            self.assertEqual(analyze_cards(move.cards), move)

    def test_ai_bids_with_strong_hand(self) -> None:
        strong = make_cards(16, 17, 15, 15)
        weak = make_cards(3, 4, 5, 6)
        self.assertTrue(choose_bid(strong, random.Random(1)))
        self.assertFalse(choose_bid(weak, random.Random(1)))


if __name__ == "__main__":
    unittest.main()

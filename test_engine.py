import unittest
from engine import MemoryMatchGame, Card


class TestMemoryMatchGame(unittest.TestCase):
    def test_initial_board_setup(self):
        game = MemoryMatchGame(grid_size=4)
        self.assertEqual(len(game.cards), 16)
        self.assertEqual(game.card_pairs, 8)
        self.assertEqual(game.matched_pairs, 0)
        self.assertEqual(game.moves, 0)
        symbols = [c.symbol for c in game.cards]
        self.assertEqual(len(symbols), 16)

    def test_reveal_and_match_logic(self):
        symbols = ["A", "B", "C", "D", "E", "F", "G", "H"]
        game = MemoryMatchGame(grid_size=4, symbols=symbols)
        game.cards = [Card("A"), Card("A"), Card("B"), Card("B"), Card("C"), Card("C"), Card("D"), Card("D"),
                      Card("E"), Card("E"), Card("F"), Card("F"), Card("G"), Card("G"), Card("H"), Card("H")]

        matched, _, first_idx, second_idx = game.reveal(0)
        self.assertFalse(matched)
        self.assertIsNone(first_idx)
        self.assertIsNone(second_idx)

        matched, _, first_idx, second_idx = game.reveal(1)
        self.assertTrue(matched)
        self.assertEqual(game.matched_pairs, 1)
        self.assertEqual(game.moves, 1)

        matched, _, _, _ = game.reveal(2)
        self.assertFalse(matched)
        matched, _, fidx, sidx = game.reveal(4)
        self.assertFalse(matched)
        self.assertEqual(game.moves, 2)
        self.assertEqual(fidx, 2)
        self.assertEqual(sidx, 4)

        game.conceal(2)
        game.conceal(4)
        self.assertFalse(game.cards[2].is_revealed)
        self.assertFalse(game.cards[4].is_revealed)

    def test_is_complete(self):
        game = MemoryMatchGame(grid_size=2, symbols=["X", "Y"])
        game.cards[0].is_matched = True
        game.cards[1].is_matched = True
        game.cards[2].is_matched = True
        game.cards[3].is_matched = True
        game.matched_pairs = 2
        self.assertTrue(game.is_complete())

    def test_reset_resets_state(self):
        game = MemoryMatchGame(grid_size=4)
        game.moves = 5
        game.matched_pairs = 3
        game.cards[0].is_revealed = True
        game.reset()
        self.assertEqual(game.moves, 0)
        self.assertEqual(game.matched_pairs, 0)
        self.assertTrue(all(not c.is_revealed and not c.is_matched for c in game.cards))


if __name__ == '__main__':
    unittest.main()

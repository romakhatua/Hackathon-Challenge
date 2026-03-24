import random
from dataclasses import dataclass
from typing import List, Tuple, Optional

@dataclass
class Card:
    symbol: str
    is_matched: bool = False
    is_revealed: bool = False

class MemoryMatchGame:
    def __init__(self, grid_size: int = 4, symbols: Optional[List[str]] = None, player_names: Optional[List[str]] = None):
        if grid_size % 2 != 0:
            raise ValueError("Grid size must be even for pairing")
        self.grid_size = grid_size
        self.card_pairs = (grid_size * grid_size) // 2
        self.symbols = symbols or self.default_symbols()
        if len(self.symbols) < self.card_pairs:
            raise ValueError("Not enough symbols supplied for card pairs")

        self.player_names = player_names or ["Player 1", "Player 2"]
        self.player_scores = [0] * len(self.player_names)
        self.current_player_index = 0

        self.cards: List[Card] = []
        self.first_choice: Optional[int] = None
        self.moves = 0
        self.matched_pairs = 0
        self._build_board()

    def default_symbols(self) -> List[str]:
        return ["🇯🇵", "🇨🇦", "🇫🇷", "🇧🇷", "🇮🇳", "🇩🇪", "🇨🇳", "🇦🇺", "🇬🇧", "🇮🇹", "🇪🇸", "🇰🇷", "🇲🇽", "🇿🇦", "🇳🇴", "🇸🇪"]

    def _build_board(self):
        selection = self.symbols[: self.card_pairs]
        cards = [Card(symbol) for symbol in (selection * 2)]
        random.shuffle(cards)
        self.cards = cards
        self.first_choice = None
        self.moves = 0
        self.matched_pairs = 0
        self.player_scores = [0] * len(self.player_names)
        self.current_player_index = 0

    def reset(self):
        self._build_board()

    def card_index(self, row: int, col: int) -> int:
        return row * self.grid_size + col

    def get_current_player(self) -> str:
        return self.player_names[self.current_player_index]

    def get_total_matches(self) -> int:
        return self.matched_pairs

    def get_player_scores(self) -> List[int]:
        return self.player_scores

    def next_player(self):
        self.current_player_index = (self.current_player_index + 1) % len(self.player_names)

    def reveal(self, idx: int) -> Tuple[bool, str, Optional[int], Optional[int]]:
        if idx < 0 or idx >= len(self.cards):
            raise IndexError("Card index out of bounds")
        card = self.cards[idx]
        if card.is_matched or card.is_revealed:
            return False, card.symbol, None, None

        card.is_revealed = True

        if self.first_choice is None:
            self.first_choice = idx
            return False, card.symbol, None, None

        if self.first_choice == idx:
            return False, card.symbol, None, None

        self.moves += 1
        first_card = self.cards[self.first_choice]
        second_card = card
        match = first_card.symbol == second_card.symbol

        if match:
            first_card.is_matched = True
            second_card.is_matched = True
            self.matched_pairs += 1
            self.player_scores[self.current_player_index] += 1
            self.first_choice = None
            return True, card.symbol, None, idx

        prev_choice = self.first_choice
        self.first_choice = None
        self.next_player()
        return False, card.symbol, prev_choice, idx

    def conceal(self, idx: int):
        if 0 <= idx < len(self.cards):
            card = self.cards[idx]
            if not card.is_matched:
                card.is_revealed = False

    def is_complete(self) -> bool:
        return self.matched_pairs == self.card_pairs

    def get_card(self, idx: int) -> Card:
        return self.cards[idx]

    def get_board_state(self) -> List[Tuple[str, bool, bool]]:
        return [(c.symbol, c.is_matched, c.is_revealed) for c in self.cards]

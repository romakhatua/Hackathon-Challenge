import tkinter as tk
from tkinter import messagebox
from engine import MemoryMatchGame

class MemoryMatchApp(tk.Tk):
    def __init__(self, game: MemoryMatchGame):
        super().__init__()
        self.title("Memory Match Arena")
        self.game = game
        self.grid_size = game.grid_size
        self.buttons = []
        self.after_job = None
        self.click_enabled = True

        self._configure_ui()
        self._render_board()

    def _configure_ui(self):
        self.config(padx=16, pady=16, bg="#1a2734")

        title = tk.Label(self, text="Memory Match Arena", font=("Helvetica", 20, "bold"), fg="#f8f8ff", bg="#1a2734")
        title.grid(row=0, column=0, columnspan=self.grid_size, pady=(0, 12))

        self.status_label = tk.Label(self, text="Moves: 0", font=("Helvetica", 12), fg="#d1d8e0", bg="#1a2734")
        self.status_label.grid(row=1, column=0, columnspan=self.grid_size, pady=(0, 10))

        self.player_label = tk.Label(self, text=f"Current: {self.game.get_current_player()}", font=("Helvetica", 12), fg="#d1d8e0", bg="#1a2734")
        self.player_label.grid(row=2, column=0, columnspan=self.grid_size, pady=(0, 6))

        self.matches_label = tk.Label(self, text=f"Matches found: {self.game.get_total_matches()}/{self.game.card_pairs}", font=("Helvetica", 12), fg="#d1d8e0", bg="#1a2734")
        self.matches_label.grid(row=3, column=0, columnspan=self.grid_size, pady=(0, 6))

        self.game_status_label = tk.Label(self, text="Game in progress", font=("Helvetica", 12, "italic"), fg="#d1d8e0", bg="#1a2734")
        self.game_status_label.grid(row=4, column=0, columnspan=self.grid_size, pady=(0, 10))

        reset_btn = tk.Button(self, text="Reset", command=self.on_reset, bg="#007acc", fg="white", font=("Helvetica", 11, "bold"))
        reset_btn.grid(row=5, column=0, columnspan=self.grid_size, sticky="ew", pady=(0, 12))

    def _render_board(self):
        board_start_row = 6
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                idx = self.game.card_index(r, c)
                btn = tk.Button(self, text="?", width=6, height=3, font=("Helvetica", 16, "bold"),
                                command=lambda i=idx: self.on_card_click(i),
                                bg="#34495e", fg="#ecf0f1", activebackground="#5dade2")
                btn.grid(row=board_start_row + r, column=c, padx=6, pady=6)
                self.buttons.append(btn)
        self._update_buttons()

    def _update_buttons(self):
        for idx, btn in enumerate(self.buttons):
            card = self.game.get_card(idx)
            if card.is_matched:
                btn.config(text=card.symbol, state="disabled", bg="#2ecc71")
            elif card.is_revealed:
                btn.config(text=card.symbol, state="disabled", bg="#f1c40f")
            else:
                state = "normal" if self.click_enabled else "disabled"
                btn.config(text="?", state=state, bg="#34495e")

        self.status_label.config(text=f"Moves: {self.game.moves}")
        self.player_label.config(text=f"Current: {self.game.get_current_player()}")
        self.matches_label.config(text=f"Matches found: {self.game.get_total_matches()}/{self.game.card_pairs}")

        if self.game.is_complete():
            scores = self.game.get_player_scores()
            winner_index = scores.index(max(scores)) if len(scores) > 1 else 0
            winner_text = f"{self.game.player_names[winner_index]} wins!" if len(scores) > 1 else "All pairs matched!"
            self.game_status_label.config(text=f"Complete - {winner_text}", fg="#2ecc71")
        else:
            self.game_status_label.config(text="Game in progress", fg="#d1d8e0")

    def on_card_click(self, idx: int):
        if not self.click_enabled or self.game.is_complete():
            return

        if self.after_job:
            return

        matched, symbol, first_idx, second_idx = self.game.reveal(idx)
        self._update_buttons()

        if second_idx is not None and not matched:
            self.click_enabled = False
            self.after_job = self.after(900, self._flip_back, first_idx, second_idx)

        if self.game.is_complete():
            messagebox.showinfo("Victory!", f"You matched all pairs in {self.game.moves} moves!")
            self.click_enabled = False

    def _flip_back(self, first_idx: int, second_idx: int):
        if first_idx is not None:
            self.game.conceal(first_idx)
        self.game.conceal(second_idx)
        self.click_enabled = True
        self.after_job = None
        self._update_buttons()

    def on_reset(self):
        if self.after_job:
            self.after_cancel(self.after_job)
            self.after_job = None

        self.game.reset()
        self.click_enabled = True
        self._update_buttons()

if __name__ == "__main__":
    # Theme: Countries & Flags (emoji-based)
    emoji_flags = ["🇯🇵", "🇨🇦", "🇫🇷", "🇧🇷", "🇮🇳", "🇩🇪", "🇨🇳", "🇦🇺"]
    game_engine = MemoryMatchGame(grid_size=4, symbols=emoji_flags, player_names=["Player 1", "Player 2"])
    app = MemoryMatchApp(game_engine)
    app.mainloop()

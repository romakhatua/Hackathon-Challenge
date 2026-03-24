class MemoryMatchGame {
    constructor() {
        this.clickEnabled = true;
        this.afterJob = null;
        this.initializeUI();
        this.loadGameState();
    }

    initializeUI() {
        this.boardEl = document.getElementById('board');
        this.movesEl = document.getElementById('moves');
        this.matchesEl = document.getElementById('matches');
        this.playerEl = document.getElementById('current-player');
        this.gameStatusEl = document.getElementById('game-status');
        this.scoreListEl = document.getElementById('score-list');
        this.resetBtn = document.getElementById('reset-btn');

        this.resetBtn.addEventListener('click', () => this.resetGame());
    }

    async loadGameState() {
        try {
            const response = await fetch('/api/state');
            const state = await response.json();
            this.renderBoard(state);
            this.updateStatus(state);
        } catch (error) {
            console.error('Failed to load game state:', error);
        }
    }

    renderBoard(state) {
        this.boardEl.innerHTML = '';
        state.cards.forEach(card => {
            const cardEl = document.createElement('button');
            cardEl.className = 'card';
            cardEl.id = `card-${card.index}`;
            
            if (card.is_matched) {
                cardEl.classList.add('matched');
                cardEl.textContent = card.symbol;
                cardEl.disabled = true;
            } else if (card.is_revealed) {
                cardEl.classList.add('revealed');
                cardEl.textContent = card.symbol;
                cardEl.disabled = true;
            } else {
                cardEl.textContent = '?';
                cardEl.disabled = !this.clickEnabled;
            }
            
            cardEl.addEventListener('click', () => this.onCardClick(card.index));
            this.boardEl.appendChild(cardEl);
        });
    }

    updateStatus(state) {
        this.movesEl.textContent = state.moves;
        this.matchesEl.textContent = `${state.matches_found} / ${state.total_pairs}`;
        this.playerEl.textContent = state.current_player;
        
        if (state.is_complete) {
            const scores = state.player_scores;
            const players = Object.keys(scores);
            const maxScore = Math.max(...Object.values(scores));
            const winner = players.find(p => scores[p] === maxScore);
            this.gameStatusEl.textContent = `Complete - ${winner} wins!`;
            this.gameStatusEl.classList.add('complete');
            this.clickEnabled = false;
        } else {
            this.gameStatusEl.textContent = 'Game in progress';
            this.gameStatusEl.classList.remove('complete');
        }
        
        this.updateScoreBoard(state.player_scores);
    }

    updateScoreBoard(scores) {
        this.scoreListEl.innerHTML = '';
        for (const [player, score] of Object.entries(scores)) {
            const scoreItem = document.createElement('div');
            scoreItem.className = 'score-item';
            scoreItem.innerHTML = `
                <div class="score-name">${player}</div>
                <div class="score-count">${score}</div>
            `;
            this.scoreListEl.appendChild(scoreItem);
        }
    }

    async onCardClick(index) {
        if (!this.clickEnabled) return;
        if (this.afterJob) return;

        try {
            const response = await fetch('/api/reveal', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ index: index })
            });

            const result = await response.json();
            const state = result.state;
            this.renderBoard(state);
            this.updateStatus(state);

            const matched = result.matched;
            const firstIdx = result.first_idx;
            const secondIdx = result.second_idx;

            if (secondIdx !== null && !matched) {
                this.clickEnabled = false;
                this.afterJob = setTimeout(() => {
                    this.flipBack([firstIdx, secondIdx]);
                }, 900);
            }
        } catch (error) {
            console.error('Failed to reveal card:', error);
        }
    }

    async flipBack(indices) {
        try {
            const response = await fetch('/api/conceal', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ indices: indices })
            });

            const state = await response.json();
            this.clickEnabled = true;
            this.afterJob = null;
            this.renderBoard(state);
            this.updateStatus(state);
        } catch (error) {
            console.error('Failed to conceal cards:', error);
        }
    }

    async resetGame() {
        if (this.afterJob) {
            clearTimeout(this.afterJob);
            this.afterJob = null;
        }

        try {
            const response = await fetch('/api/reset', { method: 'POST' });
            const state = await response.json();
            this.clickEnabled = true;
            this.renderBoard(state);
            this.updateStatus(state);
        } catch (error) {
            console.error('Failed to reset game:', error);
        }
    }
}

// Initialize game when page loads
document.addEventListener('DOMContentLoaded', () => {
    new MemoryMatchGame();
});

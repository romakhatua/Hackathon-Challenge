from flask import Flask, render_template, request, jsonify, session
from engine import MemoryMatchGame
import json

app = Flask(__name__)
app.secret_key = "memory-match-arena-secret-key-2026"

# Global game instance (demo version; production would use database/cache)
game_instance = None

def get_game() -> MemoryMatchGame:
    global game_instance
    if game_instance is None:
        emoji_flags = ["🇯🇵", "🇨🇦", "🇫🇷", "🇧🇷", "🇮🇳", "🇩🇪", "🇨🇳", "🇦🇺"]
        game_instance = MemoryMatchGame(grid_size=4, symbols=emoji_flags, player_names=["Player 1", "Player 2"])
    return game_instance

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/new-game', methods=['POST'])
def new_game():
    global game_instance
    emoji_flags = ["🇯🇵", "🇨🇦", "🇫🇷", "🇧🇷", "🇮🇳", "🇩🇪", "🇨🇳", "🇦🇺"]
    game_instance = MemoryMatchGame(grid_size=4, symbols=emoji_flags, player_names=["Player 1", "Player 2"])
    return jsonify(get_game_state())

@app.route('/api/state', methods=['GET'])
def state():
    return jsonify(get_game_state())

@app.route('/api/reveal', methods=['POST'])
def reveal():
    data = request.json
    idx = data.get('index')
    game = get_game()
    
    if idx is None or idx < 0 or idx >= 16:
        return jsonify({'error': 'Invalid card index'}), 400
    
    matched, symbol, first_idx, second_idx = game.reveal(idx)
    
    return jsonify({
        'matched': matched,
        'symbol': symbol,
        'first_idx': first_idx,
        'second_idx': second_idx,
        'state': get_game_state()
    })

@app.route('/api/conceal', methods=['POST'])
def conceal():
    data = request.json
    indices = data.get('indices', [])
    game = get_game()
    
    for idx in indices:
        if idx is not None and 0 <= idx < 16:
            game.conceal(idx)
    
    return jsonify(get_game_state())

@app.route('/api/reset', methods=['POST'])
def reset():
    game = get_game()
    game.reset()
    return jsonify(get_game_state())

def get_game_state():
    game = get_game()
    board = game.get_board_state()
    return {
        'cards': [
            {
                'index': i,
                'symbol': card[0],
                'is_matched': card[1],
                'is_revealed': card[2]
            }
            for i, card in enumerate(board)
        ],
        'current_player': game.get_current_player(),
        'moves': game.moves,
        'matches_found': game.get_total_matches(),
        'total_pairs': game.card_pairs,
        'is_complete': game.is_complete(),
        'player_scores': {
            game.player_names[i]: game.player_scores[i]
            for i in range(len(game.player_names))
        }
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

# Memory Match Arena

A complete multiplayer memory matching game with both desktop and web versions, powered by a reusable core engine.

**Features:**
- 4x4 grid with random card pairs
- 2-card turn system per move
- Match retention / mismatch auto-flip with 0.9s delay
- Multiplayer support with score tracking
- Game completion detection
- Race condition prevention (click locking during delays)

## Architecture

### Core Engine
- **`engine.py`**: Game logic core (`MemoryMatchGame`, `Card`)
  - Fully decoupled from UI
  - Handles board setup, reveal/conceal, matching, player management, scoring
  - Reusable across all frontends

### Desktop UI (Tkinter)
- **`app.py`**: Tkinter-based desktop GUI
  - Uses `engine.py` for all game logic
  - Visual grid, card states, status displays
  - Player indicators and match counter

### Web UI (Flask + HTML/JS)
- **`web_app.py`**: Flask backend with REST API
- **`templates/index.html`**: Frontend template with gradient background
- **`static/script.js`**: JavaScript game client
  - Uses same core engine via Flask API
  - Responsive grid layout
  - Real-time game state sync

### Tests
- **`test_engine.py`**: Unit tests for core engine
  - Covers initialization, reveal/conceal, matching, reset
  - Run: `python -m unittest test_engine.py -v`

## Theme

Default: `Countries & Flags` (emoji-based). Customize the symbol list in `app.py` or `web_app.py`:
```python
emoji_flags = ["🇯🇵", "🇨🇦", "🇫🇷", "🇧🇷", "🇮🇳", "🇩🇪", "🇨🇳", "🇦🇺"]
```

## Setup

### Prerequisites
- Python 3.8+
- (Optional) Virtual environment

### Install Dependencies

**For Desktop (Tkinter):**
- Tkinter is included with Python by default

**For Web (Flask):**
```bash
pip install flask
```

**Install both:**
```bash
pip install flask
```

### Desktop Version (Tkinter)
```bash
python app.py
```

### Web Version (Flask)
```bash
python web_app.py
```
Then open http://localhost:5000 in your browser.

## Gameplay

1. Click two cards per turn to reveal them
2. **Match found** → Cards stay revealed, player scores a point, turn continues
3. **No match** → Cards flip back after 0.9 seconds, turn passes to next player
4. **Win condition** → All pairs matched
5. **Reset** → Click "Reset Game" to start over

## Multiplayer

- Game supports 2+ players (customize in `engine.py`)
- Player scores tracked separately
- Turn alternates on mismatches
- Winner determined by most pairs matched

## Reusable Core Engine

`engine.py` is platform-agnostic:
- No UI dependencies
- Pure game state management
- Can be reused in web, mobile, CLI, or other frameworks
- **Zero code duplication** between desktop and web versions

## Project Structure

```
.
├── engine.py              # Core game logic (reusable)
├── app.py                 # Tkinter desktop app
├── web_app.py             # Flask web server
├── test_engine.py         # Unit tests
├── templates/
│   └── index.html         # Web frontend
├── static/
│   └── script.js          # Web client logic
└── README.md
```

## Notes

- **Clean separation of concerns**: Game rules live only in `engine.py`
- **UI-agnostic**: Both desktop and web versions call the same engine methods
- **Race condition handling**: Click locking prevents invalid rapid interactions
- **Scalable**: Add more themes, animations, or platforms without touching core logic
- **Testable**: Core engine has full unit test coverage

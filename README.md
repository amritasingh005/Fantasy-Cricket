# FANTASY CRICKET (Python + PyQt5 + SQLite)

A desktop **Fantasy Cricket** application built with Python 3, PyQt5, Qt Designer `.ui` files, and SQLite. It features a solid-colour Light/Dark Mode cricket-themed interface, a Login & Home Dashboard flow, 18 Indian cricket players with clearly labelled demonstration statistics, team composition and budget validation, and multi-match fantasy score evaluation.

> **Demo Data Notice:** All player career statistics and match scorecards included in `fantasy_cricket.db` are **sample demonstration data** for educational and showcase purposes only, not verified live cricket statistics.

---

## Features

- **Login & Home Dashboard**
  - Welcome screen branded **FANTASY CRICKET**.
  - Username & password login with **Show Password / Hide Password** toggle button and quick demo credentials (`admin` / `cricket123` or `coach` / `fantasy2026`).
  - Post-login **Home Dashboard** displaying player/team summary cards, saved teams list, and clear navigation buttons (**Create New Team**, **Open Existing Team**, **Evaluate Team Score**, **Logout**).
- **Light Mode & Dark Mode**
  - Functional **Light Mode** and **Dark Mode** toggle buttons using strictly solid colours (dark navy blue, white, light grey, solid green, dark charcoal — no gradients).
- **Team Builder & Player Management**
  - **Create New Team**, **Open Existing Team**, and **Save Team** persisted to SQLite.
  - Four category toggle buttons: **BATSMEN**, **BOWLERS**, **ALL-ROUNDERS**, and **WICKETKEEPERS**.
  - Panel view toggle buttons: **Split View**, **Available Players**, and **Selected Players**.
  - Add/remove players via double-click or action buttons (`Add Player >` / `< Remove Player`).
  - **Player Statistics Card** displaying category, value, and clearly labelled sample demo statistics on selection.
  - Real-time counters for category counts, total selected players (`X / 11`), **Total Points Used**, and **Remaining Points**.
- **Team Selection & Budget Rules**
  - Exact squad size of **11 players**.
  - Maximum budget of **1000 points**.
  - Duplicate player prevention.
  - Category validation: minimum **1 Batsman (BAT)**, minimum **1 Bowler (BOW)**, and **exactly 1 Wicketkeeper (WK)**.
  - Invalid teams cannot be saved or evaluated.
- **Fantasy Cricket Scoring System**
  - **Batting:** 1 pt per 2 runs, +5 pts for 50+, +10 pts for 100+ (highest milestone only), +2 pts for SR 80–100, +4 pts for SR > 100, +1 pt per four, +2 pts per six.
  - **Bowling:** 10 pts per wicket, +5 pts for 3+ wickets, +10 pts for 5+ wickets (highest milestone only), +4 pts for economy 3.5–4.5, +7 pts for economy 2.0–3.5, +10 pts for economy < 2.0.
  - **Fielding:** 10 pts per catch, stumping, or run-out.
  - **Evaluate Score Dialog:** Select any saved team and demo match (`Match 1 (Demo)`, `Match 2 (Demo)`, `Match 3 (Demo)`) to inspect player-by-player points, batting/bowling/fielding breakdowns, and total team score.

---

## Technologies Used

- **Python 3** (3.10+ / 3.12 tested)
- **PyQt5** (Desktop GUI & Qt Designer `.ui` integration)
- **SQLite3** (Built-in relational database)
- **Pytest** (Automated unit & GUI testing)

---

## Project Folder Structure

```text
fantasy_cricket/
├── main.py                       # Application entry point & GUI controllers
├── setup_db.py                   # SQLite schema creation & 18-player demo seed
├── db_manager.py                 # Safe parameterized SQLite operations
├── player_manager.py             # Player profile & demo statistics helpers
├── team_manager.py               # Team state, budget tracking & validation
├── scoring.py                    # Pure fantasy scoring & team rule validation
├── theme.py                      # Solid-colour Light Mode & Dark Mode stylesheets
├── fantasy_cricket.ui            # Qt Designer UI for Login, Dashboard & Builder
├── evaluate_team.ui              # Qt Designer UI for Evaluate Score dialog
├── ui_fantasy_cricket.py         # Generated PyQt5 UI module (via pyuic5)
├── ui_evaluate_team.py           # Generated PyQt5 UI module (via pyuic5)
├── fantasy_cricket.db            # SQLite database (auto-created if missing)
├── requirements.txt              # Python dependencies
├── README.md                     # Project documentation
└── tests/
    └── test_fantasy_cricket.py   # Automated pytest suite
```

---

## Installation Instructions

1. Ensure **Python 3** is installed and added to your system PATH.
2. Open **Command Prompt** (`cmd`) and navigate to the project folder:

```cmd
cd C:\Users\Admin\.gemini\antigravity\scratch\fantasy_cricket
```

3. (Optional) Create and activate a virtual environment:

```cmd
python -m venv venv
venv\Scripts\activate
```

4. Install required dependencies:

```cmd
pip install -r requirements.txt
```

---

## Database Setup Instructions

The application automatically creates `fantasy_cricket.db` with the three required tables (`match`, `stats`, and `teams`) and seeds the 18 Indian demonstration players across 3 demo matches on startup without deleting existing user-created teams.

You can also initialize or verify the database manually from Command Prompt:

```cmd
python setup_db.py
```

---

## How to Run the Application (Windows Command Prompt)

```cmd
cd C:\Users\Admin\.gemini\antigravity\scratch\fantasy_cricket
python main.py
```

### Demo Login Credentials
- **Username:** `admin` | **Password:** `cricket123` (or click **Fill Demo Credentials** on the Login screen)

### Rebuilding `.ui` Files (if edited in Qt Designer)

```cmd
pyuic5 -x fantasy_cricket.ui -o ui_fantasy_cricket.py
pyuic5 -x evaluate_team.ui -o ui_evaluate_team.py
```

---

## Testing Instructions

Run the complete automated test suite using `pytest`:

```cmd
cd C:\Users\Admin\.gemini\antigravity\scratch\fantasy_cricket
pytest -v
```

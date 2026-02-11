# Game Review to GIF

Capture a Chess.com game review as an animated GIF. Uses Playwright to automate the browser and Pillow to assemble screenshots into a shareable GIF.

## Setup

```bash
uv sync
uv run playwright install chromium
```

## Usage

```bash
uv run game-review-to-gif 88286479479
uv run game-review-to-gif "https://www.chess.com/analysis/game/live/88286479479?tab=review" -o my_game.gif
```

### Options

| Option | Description |
|--------|-------------|
| `--output`, `-o` | Output GIF path (default: `game_review.gif`) |
| `--duration`, `-d` | Frame duration in ms (default: 800) |
| `--move-delay` | Delay between move advances in seconds (default: 1.5). Adjust if you experience issues; longer delays are safer for avoiding Chess.com rate limits. |
| `--headless` | Run browser headless |
| `--board-only` | Capture only the board area (smaller GIF) |
| `--keep-screenshots` | Keep temp screenshots after GIF creation |

## Authentication

The tool uses a persistent browser context. **Log in to Chess.com manually the first time** the script runs (a browser window will open). Subsequent runs will reuse your session.

If you are redirected to the login page, log in in the browser window and re-run the script.

## How It Works

1. Launches Chromium with a persistent user data directory
2. Navigates to `https://www.chess.com/analysis/game/live/{gameId}?tab=review`
3. Advances through each move with a configurable delay (to avoid bot detection)
4. Captures a screenshot at each position
5. Assembles screenshots into an animated GIF

## Selectors

Chess.com may change their UI. If capture fails, inspect the game review page in DevTools and update selectors in `src/game_review_to_gif/config.py`:

- `BOARD_SELECTOR` – for `--board-only` captures
- `NEXT_MOVE_SELECTOR` – for detecting end of game (keyboard ArrowRight is used for navigation)

"""Configuration constants for game-review-to-gif."""

import os

# Paths
USER_DATA_DIR = os.path.join(os.getcwd(), ".chess_browser_data")
SCREENSHOTS_DIR = os.path.join(os.getcwd(), "screenshots")
DEFAULT_OUTPUT = "game_review.gif"

# Timeouts (ms)
INITIAL_LOAD_DELAY = 10000  # Chess.com computation when loading game review (~10s)
BOARD_RENDER_DELAY = 300  # Wait for board to finish rendering after move
UI_UPDATE_DELAY = 1000
DEFAULT_MOVE_DELAY_MS = 1500
MOVE_DELAY_JITTER_MS = 300
PAGE_LOAD_TIMEOUT = 30000

# Viewport
VIEWPORT_WIDTH = 1280
VIEWPORT_HEIGHT = 800

# Screenshot crop - pixels to exclude from left (sidebar)
SIDEBAR_CROP_WIDTH = 160

# Chess.com selectors (update via selector discovery if UI changes)
# Try multiple selectors - first match wins
BOARD_SELECTOR = ".board, [class*='board'], [class*='chess-board'], .board-component"
# Next move: move-by-move button (NOT the notable-moves "Next" button)
# data-cy="btn-arrow-chevron-right" + aria-label="Next Move" = step-through-each-move
NEXT_MOVE_SELECTOR = "[data-cy='btn-arrow-chevron-right']"
MOVE_LIST_SELECTOR = "[data-cy='move-list'], .move-list, .vertical-move-list-component"

# Game review URL template
GAME_REVIEW_URL = "https://www.chess.com/analysis/game/live/{game_id}/review"

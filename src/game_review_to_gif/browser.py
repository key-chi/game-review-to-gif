"""Browser automation for Chess.com game review capture."""

import os
import random
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from .config import (
    BOARD_SELECTOR,
    BOARD_RENDER_DELAY,
    GAME_REVIEW_URL,
    INITIAL_LOAD_DELAY,
    MOVE_DELAY_JITTER_MS,
    NEXT_MOVE_SELECTOR,
    PAGE_LOAD_TIMEOUT,
    SCREENSHOTS_DIR,
    SIDEBAR_CROP_WIDTH,
    UI_UPDATE_DELAY,
    USER_DATA_DIR,
    VIEWPORT_HEIGHT,
    VIEWPORT_WIDTH,
)


def _get_move_delay_ms(move_delay_sec: float) -> int:
    """Convert move delay to ms and add optional jitter."""
    base_ms = int(move_delay_sec * 1000)
    jitter = random.randint(-MOVE_DELAY_JITTER_MS, MOVE_DELAY_JITTER_MS)
    return max(100, base_ms + jitter)


def _try_advance(page) -> bool:
    """Try to advance to next move. Returns True if we advanced."""
    next_btn = page.locator(NEXT_MOVE_SELECTOR).first
    if next_btn.count() > 0:
        try:
            next_btn.focus()
            next_btn.click(timeout=1000, force=True)
            return True
        except Exception:
            pass
    # Fallback: keyboard right arrow (only if click fails)
    page.keyboard.press("ArrowRight")
    return True


def _is_at_end(page) -> bool:
    """Check if we're at the last move (next button disabled)."""
    next_btn = page.locator(NEXT_MOVE_SELECTOR).first
    if next_btn.count() == 0:
        return False  # Can't determine, let capture continue
    try:
        return next_btn.is_disabled()
    except Exception:
        return False


def capture_game_review(
    game_id: str,
    headless: bool = False,
    board_only: bool = False,
    move_delay: float = 1.5,
) -> str | None:
    """
    Capture screenshots of each move in a Chess.com game review.
    Returns path to screenshots directory, or None on failure.
    """
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
    # Clear previous screenshots
    for f in Path(SCREENSHOTS_DIR).glob("frame_*.png"):
        f.unlink()

    url = GAME_REVIEW_URL.format(game_id=game_id)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=headless,
            viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT},
            args=["--disable-blink-features=AutomationControlled"],
        )
        context.set_default_timeout(PAGE_LOAD_TIMEOUT)
        page = context.pages[0] if context.pages else context.new_page()

        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception as e:
            print(f"Error loading page: {e}", file=sys.stderr)
            context.close()
            return None

        # Wait for board or main content
        try:
            page.wait_for_selector("canvas, [class*='board'], [class*='chess']", timeout=10000)
        except Exception:
            # May have been redirected to login
            if "login" in page.url.lower() or "signin" in page.url.lower():
                print(
                    "Redirected to login. Log in manually in the browser window, "
                    "then re-run the script.",
                    file=sys.stderr,
                )
            else:
                print("Game review page did not load. Check the game ID and your connection.", file=sys.stderr)
            context.close()
            return None

        # Wait for Chess.com to finish game review computation
        page.wait_for_timeout(INITIAL_LOAD_DELAY)

        # Go to initial position (in case page loaded at end of game)
        page.keyboard.press("Home")
        page.wait_for_timeout(500)

        frame_idx = 0
        max_frames = 250  # Maximum moves in a game

        while frame_idx < max_frames:
            try:
                screenshot_path = os.path.join(SCREENSHOTS_DIR, f"frame_{frame_idx:04d}.png")
                if board_only:
                    board = page.locator(BOARD_SELECTOR).first
                    if board.count() > 0:
                        board.screenshot(path=screenshot_path)
                    else:
                        clip = {
                            "x": SIDEBAR_CROP_WIDTH,
                            "y": 0,
                            "width": VIEWPORT_WIDTH - SIDEBAR_CROP_WIDTH,
                            "height": VIEWPORT_HEIGHT,
                        }
                        page.screenshot(path=screenshot_path, clip=clip)
                else:
                    clip = {
                        "x": SIDEBAR_CROP_WIDTH,
                        "y": 0,
                        "width": VIEWPORT_WIDTH - SIDEBAR_CROP_WIDTH,
                        "height": VIEWPORT_HEIGHT,
                    }
                    page.screenshot(path=screenshot_path, clip=clip)
            except Exception as e:
                print(f"Error capturing frame {frame_idx}: {e}", file=sys.stderr)
                break

            # Check if we're at the end before advancing
            if _is_at_end(page):
                break

            _try_advance(page)
            page.wait_for_timeout(BOARD_RENDER_DELAY)
            page.wait_for_timeout(UI_UPDATE_DELAY)
            page.wait_for_timeout(_get_move_delay_ms(move_delay))

            frame_idx += 1

        context.close()

    if frame_idx == 0:
        print("No frames captured.", file=sys.stderr)
        return None

    return SCREENSHOTS_DIR

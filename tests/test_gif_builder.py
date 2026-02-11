"""Unit tests for GIF builder."""

import tempfile
from pathlib import Path

from PIL import Image

from game_review_to_gif.gif_builder import build_gif


def test_build_gif_creates_output(tmp_path):
    """Build GIF from sample frames."""
    screenshots_dir = tmp_path / "frames"
    screenshots_dir.mkdir()
    # Create 3 minimal PNG frames
    for i in range(3):
        img = Image.new("RGB", (100, 100), color=(i * 80, 100, 150))
        img.save(screenshots_dir / f"frame_{i:04d}.png")

    output = tmp_path / "out.gif"
    build_gif(
        screenshots_dir=str(screenshots_dir),
        output_path=str(output),
        duration=500,
        keep_screenshots=True,
        max_width=None,
    )

    assert output.exists()
    with Image.open(output) as gif:
        assert gif.n_frames == 3


def test_build_gif_removes_screenshots_by_default(tmp_path):
    """Screenshots are deleted when keep_screenshots=False."""
    screenshots_dir = tmp_path / "frames"
    screenshots_dir.mkdir()
    frame_path = screenshots_dir / "frame_0000.png"
    Image.new("RGB", (50, 50), color=(255, 0, 0)).save(frame_path)

    output = tmp_path / "out.gif"
    build_gif(
        screenshots_dir=str(screenshots_dir),
        output_path=str(output),
        keep_screenshots=False,
    )

    assert not frame_path.exists()
    assert output.exists()


def test_build_gif_resizes_large_frames(tmp_path):
    """Large frames are resized to max_width."""
    screenshots_dir = tmp_path / "frames"
    screenshots_dir.mkdir()
    Image.new("RGB", (1600, 900), color=(0, 0, 0)).save(screenshots_dir / "frame_0000.png")

    output = tmp_path / "out.gif"
    build_gif(
        screenshots_dir=str(screenshots_dir),
        output_path=str(output),
        max_width=400,
    )

    with Image.open(output) as gif:
        assert gif.width == 400
        assert gif.height == 225

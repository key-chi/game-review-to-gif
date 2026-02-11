"""Build animated GIF from screenshot frames."""

from pathlib import Path

from PIL import Image


MAX_WIDTH = 800


def build_gif(
    screenshots_dir: str,
    output_path: str,
    duration: int = 1000,
    keep_screenshots: bool = False,
    max_width: int | None = MAX_WIDTH,
) -> None:
    """
    Load PNG frames from screenshots_dir, assemble into animated GIF, save to output_path.
    Optionally resize for smaller file size and clean up temp screenshots.
    """
    path = Path(screenshots_dir)
    frames = sorted(path.glob("frame_*.png"))
    if not frames:
        raise ValueError(f"No frames found in {screenshots_dir}")

    images = []
    for frame_path in frames:
        img = Image.open(frame_path).convert("RGB")
        if max_width and img.width > max_width:
            ratio = max_width / img.width
            new_height = int(img.height * ratio)
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
        images.append(img.convert("P", palette=Image.ADAPTIVE, colors=256))

    images[0].save(
        output_path,
        save_all=True,
        append_images=images[1:],
        duration=duration,
        loop=0,
        optimize=False,
    )

    if not keep_screenshots:
        for f in frames:
            f.unlink()
        if path.exists() and not any(path.iterdir()):
            path.rmdir()

"""Small Pillow renderer for the vertical CLT explainer."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Iterator

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from statreel.clt import CLTData, SAMPLE_SIZES

DURATION_SECONDS = 9
PALETTE = {
    "background": "#0B1020",
    "panel": "#121B31",
    "panel_edge": "#263653",
    "white": "#F8FAFC",
    "muted": "#9BAAC3",
    "cyan": "#42D9F5",
    "gold": "#FFD166",
    "pink": "#FF6FAE",
    "grid": "#293650",
    "green": "#74E0B5",
}


@lru_cache(maxsize=32)
def _font(size: int, bold: bool) -> ImageFont.ImageFont:
    windows_fonts = Path("C:/Windows/Fonts")
    candidates = (
        [windows_fonts / "segoeuib.ttf", windows_fonts / "arialbd.ttf"]
        if bold
        else [windows_fonts / "segoeui.ttf", windows_fonts / "arial.ttf"]
    )
    candidates.extend(
        [
            Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
            if bold
            else Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
            if bold
            else Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        ]
    )
    for candidate in candidates:
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def _centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    font: ImageFont.ImageFont,
    fill: str,
    width: int,
) -> None:
    bounds = draw.textbbox((0, 0), text, font=font)
    x = (width - (bounds[2] - bounds[0])) // 2
    draw.text((x - bounds[0], y), text, font=font, fill=fill)


def _smoothstep(value: float) -> float:
    value = min(1.0, max(0.0, value))
    return value * value * (3 - 2 * value)


def _current_distribution(data: CLTData, time_s: float) -> tuple[int, np.ndarray]:
    stage_starts = (0.0, 1.4, 2.4, 3.4)
    stage = max(
        index
        for index, start in enumerate(stage_starts)
        if time_s >= start
    )
    if stage == 0:
        return SAMPLE_SIZES[0], data.densities[SAMPLE_SIZES[0]]

    start = stage_starts[stage]
    blend = _smoothstep((time_s - start) / 0.32)
    previous = data.densities[SAMPLE_SIZES[stage - 1]]
    current = data.densities[SAMPLE_SIZES[stage]]
    return SAMPLE_SIZES[stage], previous * (1 - blend) + current * blend


def _draw_chart(
    image: Image.Image,
    data: CLTData,
    sample_size: int,
    density: np.ndarray,
    time_s: float,
) -> None:
    width, height = image.size
    draw = ImageDraw.Draw(image)
    sx, sy = width / 720, height / 1280

    panel = (int(42 * sx), int(380 * sy), int(678 * sx), int(880 * sy))
    draw.rounded_rectangle(
        panel,
        radius=int(28 * sx),
        fill=PALETTE["panel"],
        outline=PALETTE["panel_edge"],
        width=max(1, int(2 * sx)),
    )

    plot_left, plot_right = int(110 * sx), int(632 * sx)
    plot_top, plot_bottom = int(460 * sy), int(804 * sy)
    y_max = 2.5

    for tick in range(1, 5):
        y = plot_bottom - int((tick / 4) * (plot_bottom - plot_top))
        draw.line(
            (plot_left, y, plot_right, y),
            fill=PALETTE["grid"],
            width=max(1, int(sx)),
        )

    draw.line(
        (plot_left, plot_top, plot_left, plot_bottom),
        fill=PALETTE["muted"],
        width=max(1, int(2 * sx)),
    )
    draw.line(
        (plot_left, plot_bottom, plot_right, plot_bottom),
        fill=PALETTE["muted"],
        width=max(1, int(2 * sx)),
    )

    x_span = plot_right - plot_left
    y_span = plot_bottom - plot_top
    bins = len(density)
    bar_width = x_span / bins
    for index, value in enumerate(density):
        bar_height = min(float(value), y_max) / y_max * y_span
        left = plot_left + index * bar_width + bar_width * 0.12
        right = plot_left + (index + 1) * bar_width - bar_width * 0.12
        top = plot_bottom - bar_height
        draw.rectangle(
            (round(left), round(top), round(right), plot_bottom),
            fill=PALETTE["cyan"],
        )

    overlay = _smoothstep((time_s - 4.4) / 0.7)
    if overlay:
        centers = (data.edges[:-1] + data.edges[1:]) / 2
        points = []
        for x_value, value in zip(centers, data.normal_density):
            x = plot_left + (x_value / 3.0) * x_span
            y = plot_bottom - min(float(value), y_max) / y_max * y_span
            points.append((round(x), round(y)))
        curve_layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        curve_draw = ImageDraw.Draw(curve_layer)
        curve_draw.line(
            points,
            fill=(255, 209, 102, round(255 * overlay)),
            width=max(2, int(5 * sx)),
            joint="curve",
        )
        image.alpha_composite(curve_layer) if image.mode == "RGBA" else image.paste(
            curve_layer, mask=curve_layer.getchannel("A")
        )
        draw = ImageDraw.Draw(image)

    label_font = _font(max(12, int(20 * sx)), bold=False)
    small_font = _font(max(11, int(17 * sx)), bold=False)
    for tick in range(4):
        x = plot_left + int((tick / 3) * x_span)
        draw.text(
            (x, plot_bottom + int(12 * sy)),
            str(tick),
            font=label_font,
            fill=PALETTE["muted"],
            anchor="mt",
        )
    draw.text(
        (plot_left, plot_top - int(36 * sy)),
        "DENSITY",
        font=small_font,
        fill=PALETTE["muted"],
    )

    caption_font = _font(max(16, int(23 * sx)), bold=True)
    _centered_text(
        draw,
        f"{data.repeats:,} sample means  ·  n = {sample_size}",
        int(829 * sy),
        caption_font,
        PALETTE["white"],
        width,
    )
    if overlay > 0.9:
        legend_font = _font(max(12, int(17 * sx)), bold=False)
        draw.rounded_rectangle(
            (int(425 * sx), int(402 * sy), int(650 * sx), int(446 * sy)),
            radius=int(18 * sx),
            fill="#202B43",
        )
        draw.ellipse(
            (int(442 * sx), int(416 * sy), int(458 * sx), int(432 * sy)),
            fill=PALETTE["gold"],
        )
        draw.text(
            (int(467 * sx), int(409 * sy)),
            "normal approx.",
            font=legend_font,
            fill=PALETTE["white"],
        )


def render_frames(
    data: CLTData,
    width: int = 720,
    height: int = 1280,
    fps: int = 24,
) -> Iterator[Image.Image]:
    """Yield RGB frames at a fixed 9:16-friendly layout."""
    if width < 180 or height < 320 or width % 2 or height % 2:
        raise ValueError("width and height must be even and at least 180 × 320")
    if width * 16 != height * 9:
        raise ValueError("width and height must use a 9:16 aspect ratio")
    if fps < 1 or fps > 60:
        raise ValueError("fps must be between 1 and 60")

    sx, sy = width / 720, height / 1280
    total_frames = DURATION_SECONDS * fps
    title_font = _font(max(25, int(49 * sx)), bold=True)
    kicker_font = _font(max(13, int(19 * sx)), bold=True)
    subtitle_font = _font(max(15, int(23 * sx)), bold=False)
    body_font = _font(max(15, int(23 * sx)), bold=False)

    for frame_index in range(total_frames):
        time_s = frame_index / fps
        image = Image.new("RGB", (width, height), PALETTE["background"])
        draw = ImageDraw.Draw(image)
        draw.ellipse(
            (int(475 * sx), int(-180 * sy), int(900 * sx), int(270 * sy)),
            fill="#142447",
        )
        draw.ellipse(
            (int(-230 * sx), int(855 * sy), int(220 * sx), int(1305 * sy)),
            fill="#111E3A",
        )

        _centered_text(
            draw,
            "STATREEL     /     DATA STORY 001",
            int(62 * sy),
            kicker_font,
            PALETTE["cyan"],
            width,
        )

        if time_s < 6.5:
            sample_size, density = _current_distribution(data, time_s)
            first_title = "Averages can look normal"
            second_title = "even when data isn't."
            if time_s >= 1.4:
                first_title = "Average the data."
                second_title = "Watch the skew shrink."
            _centered_text(
                draw,
                first_title,
                int(135 * sy),
                title_font,
                PALETTE["white"],
                width,
            )
            _centered_text(
                draw,
                second_title,
                int(202 * sy),
                title_font,
                PALETTE["pink"],
                width,
            )
            _centered_text(
                draw,
                "Population: Exponential(1)  ·  mean = 1",
                int(300 * sy),
                subtitle_font,
                PALETTE["muted"],
                width,
            )
            _draw_chart(image, data, sample_size, density, time_s)
            _centered_text(
                ImageDraw.Draw(image),
                "Same population. Bigger samples. Less skew.",
                int(930 * sy),
                body_font,
                PALETTE["green"],
                width,
            )
            _centered_text(
                ImageDraw.Draw(image),
                "The mean stays at 1.",
                int(970 * sy),
                body_font,
                PALETTE["muted"],
                width,
            )
        else:
            _centered_text(
                draw,
                "Central Limit",
                int(350 * sy),
                _font(max(35, int(61 * sx)), bold=True),
                PALETTE["white"],
                width,
            )
            _centered_text(
                draw,
                "Theorem",
                int(435 * sy),
                _font(max(35, int(61 * sx)), bold=True),
                PALETTE["gold"],
                width,
            )
            draw.rounded_rectangle(
                (int(65 * sx), int(575 * sy), int(655 * sx), int(855 * sy)),
                radius=int(30 * sx),
                fill=PALETTE["panel"],
                outline=PALETTE["panel_edge"],
                width=max(1, int(2 * sx)),
            )
            _centered_text(
                draw,
                "Sample means become",
                int(630 * sy),
                subtitle_font,
                PALETTE["muted"],
                width,
            )
            _centered_text(
                draw,
                "approximately normal",
                int(685 * sy),
                _font(max(23, int(37 * sx)), bold=True),
                PALETTE["cyan"],
                width,
            )
            _centered_text(
                draw,
                "as n grows — not instantly.",
                int(740 * sy),
                subtitle_font,
                PALETTE["white"],
                width,
            )
            _centered_text(
                draw,
                "n = 30 is a rule of thumb, not a guarantee.",
                int(925 * sy),
                body_font,
                PALETTE["pink"],
                width,
            )

        progress = min(1.0, time_s / DURATION_SECONDS)
        bar_left, bar_right = int(68 * sx), int(652 * sx)
        bar_y = int(1190 * sy)
        draw.rounded_rectangle(
            (bar_left, bar_y, bar_right, bar_y + max(4, int(7 * sy))),
            radius=int(5 * sy),
            fill=PALETTE["panel_edge"],
        )
        draw.rounded_rectangle(
            (
                bar_left,
                bar_y,
                bar_left + int((bar_right - bar_left) * progress),
                bar_y + max(4, int(7 * sy)),
            ),
            radius=int(5 * sy),
            fill=PALETTE["cyan"],
        )
        yield image


def save_gif(
    frames: Iterator[Image.Image],
    output: Path,
    fps: int,
    force: bool = False,
) -> None:
    if output.exists() and not force:
        raise FileExistsError(f"{output} already exists; pass --force to replace it")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f"{output.stem}.partial{output.suffix}")
    try:
        rgb_frames = [frame.convert("RGB") for frame in frames]
        if not rgb_frames:
            raise ValueError("no frames were rendered")
        sample_width = min(128, rgb_frames[0].width)
        sample_height = min(128, rgb_frames[0].height)
        palette_samples = Image.new(
            "RGB",
            (sample_width, sample_height * len(rgb_frames)),
        )
        for index, frame in enumerate(rgb_frames):
            thumbnail = frame.resize((sample_width, sample_height))
            palette_samples.paste(thumbnail, (0, index * sample_height))
        palette = palette_samples.quantize(
            colors=128,
            method=Image.Quantize.MEDIANCUT,
        )
        images = [
            frame.quantize(
                palette=palette,
                dither=Image.Dither.NONE,
            )
            for frame in rgb_frames
        ]
        images[0].save(
            temporary,
            save_all=True,
            append_images=images[1:],
            duration=round(1000 / fps),
            loop=0,
            optimize=True,
            disposal=2,
        )
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)


def save_mp4(
    frames: Iterator[Image.Image],
    output: Path,
    width: int,
    height: int,
    fps: int,
    force: bool = False,
) -> None:
    if output.exists() and not force:
        raise FileExistsError(f"{output} already exists; pass --force to replace it")
    try:
        import imageio_ffmpeg
    except ImportError as exc:
        raise RuntimeError(
            "MP4 export needs the optional video extra; install with `pip install '.[video]'`"
        ) from exc

    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f"{output.stem}.partial{output.suffix}")
    writer = imageio_ffmpeg.write_frames(
        str(temporary),
        (width, height),
        fps=fps,
        codec="libx264",
        quality=8,
        pix_fmt_in="rgb24",
        pix_fmt_out="yuv420p",
        macro_block_size=1,
        ffmpeg_log_level="error",
    )
    try:
        try:
            writer.send(None)
            for frame in frames:
                writer.send(frame.tobytes())
        finally:
            writer.close()
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)


def export_reel(
    data: CLTData,
    output: Path,
    width: int,
    height: int,
    fps: int,
    force: bool = False,
) -> None:
    frames = render_frames(data, width=width, height=height, fps=fps)
    if output.suffix.lower() == ".gif":
        if width * height * DURATION_SECONDS * fps > 50_000_000:
            raise ValueError(
                "GIF export is memory-limited; lower --width, --height, or --fps "
                "(the default GIF preset is 360 × 640 at 8 fps)"
            )
        save_gif(frames, output, fps=fps, force=force)
    elif output.suffix.lower() == ".mp4":
        save_mp4(
            frames,
            output,
            width=width,
            height=height,
            fps=fps,
            force=force,
        )
    else:
        raise ValueError("output must end in .mp4 or .gif")

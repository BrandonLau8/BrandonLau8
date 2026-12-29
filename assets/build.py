"""Generate the profile README's banner and chips in the style of brandonlau.dev.

Run from the repo root: uv run --with fonttools assets/build.py
"""

from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent  # SVGs are written next to this script
FONT_DIR = Path("/usr/share/fonts/open-sans")  # Fedora's Open Sans package

# Colors from the site's dark theme (src/App.jsx and Intro.jsx in BL_Portfolio)
BACKGROUND = "#272838"  # page background
PANEL = "#323448"  # intro panel
TEXT = "#FFFBFE"  # primary text
ACCENT = "#63D2FF"  # selected chip
CHIP = "#4A4B58"  # default chip, flattened to opaque so it works on any page

CHIP_HEIGHT = 32  # px, same as the site's chips
CHIP_PADDING = 12  # px on each side of the label
CHIP_FONT_SIZE = 13  # px, same as the site's chips

LINKS = ["Portfolio", "LinkedIn", "Behance", "Email"]
TOOLS = [
    "Python", "TypeScript", "JavaScript", "SQL", "Java", "Bash",
    "React", "FastAPI", "Django", "Dash",
    "PostgreSQL", "pgvector", "Dagster", "AWS", "GCP",
    "Docker", "Terraform", "GitLab CI/CD", "Grafana", "pytest", "Playwright",
    "CAD", "3D Printing", "Circuits", "Prototyping",
]

REGULAR = TTFont(FONT_DIR / "OpenSans-Regular.ttf")
SEMIBOLD = TTFont(FONT_DIR / "OpenSans-Semibold.ttf")


def text_path(
    text: str, x: float, y: float, size: float, fill: str,
    font: TTFont = REGULAR, align_right: bool = False,
) -> tuple[str, float]:
    """Draw text as an SVG path.

    Uses outlines because GitHub blocks web fonts inside images.

    Args:
        text: Text to draw.
        x: Left edge in px, or right edge if align_right is set.
        y: Baseline in px.
        size: Font size in px.
        fill: CSS color.
        font: Font to take outlines from.
        align_right: Whether x is the right edge.

    Returns:
        The path element and the text width in px.
    """
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    scale = size / font["head"].unitsPerEm
    names = [cmap[ord(char)] for char in text]
    width = sum(glyphs[name].width for name in names) * scale
    cursor = x - width if align_right else x
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for name in names:
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, y)))
        cursor += glyphs[name].width * scale
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', width


def slug(label: str) -> str:
    """Turn a chip label into its file name stem."""
    return label.lower().replace(" ", "-").replace("/", "-")


def write_chip(label: str, fill: str, color: str) -> None:
    """Write one pill-shaped chip to chip-{slug}.svg, overwriting it."""
    path, width = text_path(label, CHIP_PADDING, 20.7, CHIP_FONT_SIZE, color)
    total = round(width + 2 * CHIP_PADDING, 1)
    (OUT / f"chip-{slug(label)}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="{CHIP_HEIGHT}" '
        f'viewBox="0 0 {total} {CHIP_HEIGHT}">'
        f'<rect width="{total}" height="{CHIP_HEIGHT}" rx="{CHIP_HEIGHT / 2}" fill="{fill}"/>'
        f"{path}</svg>\n"
    )


def write_banner() -> None:
    """Write banner.svg, overwriting it."""
    parts = [
        text_path("brandon lau", 56, 112, 88, TEXT)[0],
        text_path("Software Engineer | Ex - Mechanical Engineer", 60, 172, 36, TEXT, SEMIBOLD)[0],
        text_path("brandonlau8888@gmail.com", 88, 267, 32, TEXT)[0],
        text_path("brandonlau.dev | Queens, NY", 1112, 267, 32, TEXT, align_right=True)[0],
    ]
    (OUT / "banner.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 340">'
        f'<rect width="1200" height="340" rx="16" fill="{BACKGROUND}"/>'
        f'<rect x="56" y="212" width="1088" height="88" rx="12" fill="{PANEL}"/>'
        f'{"".join(parts)}</svg>\n'
    )


if __name__ == "__main__":
    write_banner()
    for link in LINKS:
        selected = link == LINKS[0]
        write_chip(link, ACCENT if selected else CHIP, BACKGROUND if selected else TEXT)
    for tool in TOOLS:
        write_chip(tool, CHIP, TEXT)

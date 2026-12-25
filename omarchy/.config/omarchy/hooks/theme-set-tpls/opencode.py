"""Generate OpenCode Desktop's custom theme from the active Omarchy palette."""
import json
import os
from pathlib import Path
import sys
import tempfile
import tomllib


def blend(a, b, amount):
    return "#" + bytes(round(x + (y - x) * amount)
                       for x, y in zip(bytes.fromhex(a[1:]), bytes.fromhex(b[1:]))).hex()


def luminance(color):
    def linear(x):
        x /= 255
        return x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
    return sum(linear(x) * w for x, w in zip(bytes.fromhex(color[1:]), (.2126, .7152, .0722)))


def variant(c, native):
    bg, fg = c["background"], c["foreground"]
    # For a forced opposite appearance, reverse the endpoints and derive new layers.
    if not native:
        bg, fg = fg, bg
    layer = blend(bg, fg, .06)
    border = blend(bg, fg, .21)
    deep = c.get("dark_background", bg) if native else bg

    def readable(color):
        for step in range(21):
            candidate = blend(color, fg, step / 20)
            lo, hi = sorted((luminance(candidate), luminance(layer)))
            if (hi + .05) / (lo + .05) >= 4.5:
                return candidate
        return fg

    accent = c["accent"]
    muted = readable(blend(bg, fg, .63))
    palette = dict(neutral=bg, ink=fg, primary=accent, accent=accent,
                   interactive=accent, success=c["green"], warning=c["yellow"],
                   error=c["red"], info=c["cyan"])
    legacy = {
        "background-base": bg, "surface-base": bg, "surface-raised-base": layer,
        "text-base": fg, "text-strong": fg, "text-weak": muted,
        "border-base": border, "syntax-comment": muted,
    }
    for token, color in {"string": "green", "keyword": "magenta", "type": "yellow",
                         "property": "cyan", "constant": "red", "primitive": "accent",
                         "diff-add": "green", "diff-delete": "red"}.items():
        legacy["syntax-" + token] = readable(c[color])
    return {"palette": palette, "overrides": legacy, "v2Overrides": {
        "v2-background-bg-base": bg, "v2-background-bg-deep": deep,
        "v2-background-bg-layer-01": layer, "v2-background-bg-layer-02": blend(bg, fg, .1),
        "v2-background-bg-layer-03": blend(bg, fg, .14),
        "v2-background-bg-layer-04": blend(bg, fg, .18),
        "v2-text-text-base": fg, "v2-text-text-muted": muted,
        "v2-text-text-accent": readable(accent), "v2-border-border-base": border,
        "v2-border-border-focus": accent,
    }}


def main():
    current = Path.home() / ".local/state/omarchy/current"
    source = current / "theme/colors.toml"
    if not source.is_file():
        return
    colors = tomllib.loads(source.read_text())
    slug = sys.argv[1] if len(sys.argv) > 1 else (current / "theme.name").read_text().strip()
    light = colors.get("mode") == "light" or (source.parent / "light.mode").exists()
    theme = {"id": "omarchy", "name": f"Omarchy ({slug.replace('-', ' ').title()})",
             "light": variant(colors, light), "dark": variant(colors, not light)}
    config = Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config")
    target = Path(os.getenv("OPENCODE_CONFIG_DIR") or config / "opencode") / "themes/omarchy.json"
    data = json.dumps(theme, indent=2) + "\n"
    write_theme(target, data)
    # Rune plugins can only read files within their private data directory.
    root = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share")
    write_theme(root / "rune-opencode.stable/plugin-data/omarchy-sync/theme.json", data)


def write_theme(target, data):
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if target.is_file() and target.read_text() == data:
        return
    with tempfile.NamedTemporaryFile("w", dir=target.parent, delete=False) as tmp:
        try:
            tmp.write(data)
            tmp.close()
            os.replace(tmp.name, target)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


if __name__ == "__main__":
    main()

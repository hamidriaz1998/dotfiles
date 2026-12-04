#!/usr/bin/env sh
# Gamemode toggle (Hyprland Lua API, 0.55+)
# Docs: https://wiki.hypr.land/configuring/core/config-options
#       https://wiki.hypr.land/configuring/core/animations/
#       https://wiki.hypr.land/configuring/core/advanced-configuration/using-hyprctl

ANIMATIONS=$(hyprctl repl 'print(hl.get_config("animations.enabled"))')

if [ "$ANIMATIONS" = "true" ]; then
    hyprctl eval '
        hl.config({
            animations = { enabled = false },
            decoration = {
                shadow = { enabled = false },
                blur = { enabled = false },
                fullscreen_opacity = 1,
                rounding = 0,
            },
            general = {
                gaps_in = 0,
                gaps_out = 0,
                border_size = 1,
            },
        })
        hl.animation({ leaf = "borderangle", enabled = false })
    '
    hyprctl notify 1 5000 "rgb(40a02b)" "Gamemode [ON]"
else
    hyprctl notify 1 5000 "rgb(d20f39)" "Gamemode [OFF]"
    hyprctl reload
fi

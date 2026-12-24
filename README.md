# Dotfiles

Personal config files for fish, Hyprland, waybar, ghostty, Zed, Starship, touchegg and Omarchy, managed with [GNU Stow](https://www.gnu.org/software/stow/). No installer script — everything below is a plain command you run yourself, so you know exactly what's happening on your machine.

## Structure

Each top-level directory is a stow package. Running `stow <package>` from the repo root symlinks its contents into `$HOME`.

| Package    | Target                        | Notes |
|------------|-------------------------------|-------|
| `fish/`    | `~/.config/fish/`              | shell config + functions, uses [Fisher](https://github.com/jorgebucaran/fisher) for plugins |
| `zsh/`     | `~/.zshenv`, `~/.zshrc`        | alternative to fish — stow only one of the two |
| `ghostty/` | `~/.config/ghostty/`           | terminal config; cursor shaders are a git submodule |
| `hypr/`    | `~/.config/hypr/`               | Hyprland config — only relevant if you're running Hyprland |
| `waybar/`  | `~/.config/waybar/`             | status bar config |
| `omarchy/` | `~/.config/omarchy/`           | hooks, backgrounds, branding and `shell.json` for an Omarchy install; the `hamid.*` plugins are a submodule ([omarchy-plugins](https://github.com/hamidriaz1998/omarchy-plugins)) |
| `bin/`     | `~/.local/bin/`                | scripts that must be on `PATH` (hotspot-aware `omarchy-network-*` overrides) |
| `starship/`| `~/.config/starship.toml`      | prompt config (Catppuccin Mocha) |
| `touchegg/`| `~/.config/touchegg/`          | legacy gestures; skip for Hyprland swipe-control |
| `zed/`     | `~/.config/zed/`                | Zed editor config |

### Where the rest of the Omarchy setup lives

- **Plugins**: [omarchy-plugins](https://github.com/hamidriaz1998/omarchy-plugins), mounted as a submodule at `omarchy/.config/omarchy/plugins`.
- **Themes**: not in this repo. Each custom theme is its own git repo inside `~/.config/omarchy/themes/` (for example `omarchy-spider-verse-theme`, private). Install one with `omarchy theme install <git-url>`.
- **Generated files** such as `zed/.config/zed/themes/omazed.json` are rewritten by the theme-set hooks and are gitignored.
- The old GNOME snapshot is on the `archive/gnome` branch.

### Smooth Hyprland gestures (Omarchy)

With the `hypr` package installed, vertical three-finger swipes adjust volume and four-finger swipes adjust focused display brightness. Use Hyprland 0.57.2 or compatible, system Python with `dbus` (Arch: `python-dbus`), libpulse and uv. Run from the repo root in your graphical session:

```bash
stow --no-folding swipe-control
uv pip install --python /usr/bin/python --target ~/.local/share/swipe-control pulsectl==24.12.0 inotify-simple==2.0.1
systemctl --user daemon-reload
systemctl --user enable --now swipe-control.service
hyprctl reload
hyprctl configerrors
```

If the Touchégg autostart client is running with the legacy mappings, disable it with `systemctl --user mask --now app-touchegg@autostart.service` to prevent duplicate adjustments. This disables all mappings in that client. To restore it, stop and disable `swipe-control.service`, remove the two `bind_vertical` calls, reload Hyprland, then unmask and start the client.

Tune the second argument of `bind_vertical` in `input.lua` (higher means slower). External monitors use Omarchy's display commands and may have coarser steps.

### Secret scanning

A [gitleaks](https://github.com/gitleaks/gitleaks) pre-commit hook lives in `.githooks/`. Enable it once per clone and install the tool:

```bash
git config core.hooksPath .githooks
mise use -g gitleaks     # or: sudo pacman -S gitleaks
```

Known false positives go in `.gitleaks.toml`.

## Prerequisites

Install `stow` and `git` first:

```bash
# Arch
sudo pacman -Sy --noconfirm stow git

# Debian/Ubuntu
sudo apt update && sudo apt install -y stow git

# Fedora
sudo dnf install -y stow git
```

Optional tools used by some configs — install whichever you actually want:

```bash
# eza (modern ls, used by fish aliases)
sudo pacman -S eza          # Arch
sudo apt install eza        # Debian/Ubuntu
sudo dnf install eza        # Fedora

# Starship prompt
curl -sS https://starship.rs/install.sh | sh

# touchegg (legacy only; skip for swipe-control)
sudo pacman -S touchegg     # Arch
sudo apt install touchegg   # Debian/Ubuntu
sudo dnf install touchegg   # Fedora
```

## Installation

1. Clone the repo with its submodules (ghostty shaders, hypr plugin, omarchy plugins):

   ```bash
   git clone --recurse-submodules https://github.com/hamidriaz1998/dotfiles.git ~/.dotfiles
   cd ~/.dotfiles
   ```

   (If already cloned without `--recurse-submodules`: `git submodule update --init --recursive`.)

2. Stow the packages you want. Pick **one** shell:

   ```bash
   stow fish     # or: stow zsh
   ```

   Then the rest, as applicable to your machine:

   ```bash
   stow ghostty
   stow waybar
   stow starship
   stow zed
   stow omarchy    # if running Omarchy
   stow hypr       # if running Hyprland
   stow touchegg   # legacy only; skip for swipe-control
   ```

   Stow will refuse to overwrite a file that already exists and isn't a symlink it manages — move any pre-existing config (e.g. `~/.config/fish`) out of the way first if that happens.

3. If you stowed `fish`, install Fisher and the plugins listed in `fish_plugins`:

   ```bash
   fish -c "curl -sL https://raw.githubusercontent.com/jorgebucaran/fisher/main/functions/fisher.fish | source && fisher install jorgebucaran/fisher"
   fish -c "fisher update"
   ```

   If you stowed `zsh` instead and want oh-my-zsh:

   ```bash
   sh -c "$(wget -O- https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended
   ```

4. If you stowed `touchegg`, enable and start the service:

   ```bash
   systemctl --user enable --now touchegg.service
   ```

5. Set your shell as default, if it isn't already:

   ```bash
   chsh -s "$(which fish)"   # or zsh
   ```

   Log out and back in for the shell change to take effect.

6. If you're on Hyprland, restart it (Super+Esc → Relaunch, or a full logout/login) so `hypr/.config/hypr/` takes effect.

## Uninstalling

```bash
cd ~/.dotfiles
for pkg in fish zsh ghostty hypr waybar omarchy starship touchegg zed; do
    [ -d "$pkg" ] && stow -D "$pkg"
done
```

## Updating

```bash
cd ~/.dotfiles && git pull --recurse-submodules
```
Then re-run `stow <package>` for anything that changed — stow is idempotent, so re-stowing an already-stowed package is safe.

## Troubleshooting: Hyprland keybinds/waybar silently doing nothing

If keybinds or waybar clicks fail silently on an Omarchy/Hyprland/uwsm setup — a command works fine from a terminal but does nothing when triggered via a Hyprland keybind, waybar module click, or `omarchy-toggle-waybar` — check these two things. Both were root causes of exactly this on this machine (fixed 2026-07-13):

1. **PATH mismatch between Hyprland's session environment and your interactive shell.** Anything launched via Hyprland `exec` (keybinds, autostart) or routed through `uwsm-app` (e.g. waybar restarts) inherits the *calling process's* environment, not your shell's — `uwsm-app` doesn't run apps itself, it asks `wayland-wm-app-daemon.service` for a command line and the caller `eval`s it. If Hyprland's captured PATH differs in ordering from your shell's (e.g. `/usr/bin` resolving before `~/.local/bin`, linuxbrew, or mise shims), commands can resolve to the wrong binary or fail outright depending on launch context.

   Fix: get your shell's real PATH (`echo $PATH` in an actual interactive terminal) and pin it explicitly in `hypr/.config/hypr/envs.conf`:

   ```
   env = PATH,<paste your shell's PATH here>
   ```

   This requires a full Hyprland relaunch (Super+Esc → Relaunch) to take effect — `hyprctl reload` is not enough, since `env =` is applied via `setenv()` at config parse time, not by re-executing the process. To verify it actually took effect, don't trust `/proc/<hyprland-pid>/environ` (it only reflects the environment at the original `execve`, not later `setenv` calls) — instead run:

   ```
   hyprctl dispatch exec 'sh -c "env > /tmp/hypr-env.txt"'
   ```

   and check `/tmp/hypr-env.txt` for the PATH a genuinely Hyprland-spawned process receives.

2. **System locale never generated.** If `/etc/locale.conf` sets `LANG=en_US.UTF-8` (or similar) but that locale was never generated, GTK apps can fail to render/map their window when launched non-interactively — no crash, no error dialog, they just don't appear. This is especially relevant for Omarchy's `walker`-based menus (`omarchy-menu`), since `omarchy-menu`'s `menu()` function pipes stderr to `/dev/null`, hiding the "Locale not supported by C library" error entirely.

   Check with `locale -a` — if your `LANG` locale isn't listed, fix it:

   ```bash
   sudo sed -i 's/^#en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen
   sudo locale-gen
   ```

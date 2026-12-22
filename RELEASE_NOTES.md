# Scratchpad for Obsidian v1.0.5

Capture a thought from the Omarchy bar or a keyboard shortcut. Press Enter to append a timestamped Markdown bullet to today's file. Obsidian can be closed.

This first official release includes automatic vault discovery, manual path entry, a native folder chooser and a preview of the save location.

## Highlights

- If a daily file ends without a newline, the next note starts on its own line. The plugin preserves existing text and does not repair previously joined lines.
- The folder picker has keyboard focus while open. Long vault lists scroll, and manual path entry starts clean.
- A settings failure leaves setup open for retry. If a vault goes missing, complete setup again to recover your draft, then press Enter to save it.

## Getting started

```sh
omarchy plugin add https://github.com/DuBearte/omarchy-scratchpad.git --enable
```

Click the pencil to choose an existing vault and type a subfolder name. Right-click to change it later. The optional Super+N binding is documented in the [README](https://github.com/DuBearte/omarchy-scratchpad/blob/v1.0.5/README.md#install).

For an existing Git installation, run `omarchy plugin update io.github.dubearte.scratchpad` and review the diff. Existing settings and notes need no migration.

## Verified on Hyprland

All 72 automated checks passed. We tested the plugin with Omarchy 4.6.2-1 and Quickshell 0.3.2 (2b4501a), then verified the shortcut and folder picker on a live Hyprland 0.57.2 desktop using a separate Quickshell process and a temporary vault.

- Super+N opened setup and capture. Pressing Enter saved a timestamped bullet in the daily Markdown file.
- The folder picker took keyboard focus, floated at 875 × 600, and centered in the usable desktop area. It returned the correct vault path, including a space in the folder name.

## File handling

The plugin refuses symlinks at the vault, subfolder and daily file. It checks the first 4 MiB for the daily heading.

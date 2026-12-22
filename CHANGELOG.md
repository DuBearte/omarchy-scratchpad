# Changelog

## 1.0.5 (2026-12-22)

First official release for Scratchpad for Obsidian. Changes since the 1.0.4 development snapshot follow.

### Fixed

- Start the next heading or bullet on a new line when the daily file ends in text. Leave existing bytes and complete line endings intact.
- Let the native folder chooser receive input by hiding the overlay until the chooser exits.
- Keep the confirmation screen open and notify the user if settings cannot be saved.
- Clear stale subfolder text when entering a vault path. Decode escaped characters in the plugin path before launching helpers.
- Scroll long vault lists, constrain long names and capture fields, and keep keyboard hints inside the card.
- Read vault registries keyed by ID as well as lists. Ignore malformed paths and non-regular registry files, and signal truncated results at the count limit.

### Testing and documentation

- Add seven byte-for-byte append checks and two registry checks.
- Clarify dependencies, keyboard setup, error recovery, scan limits and development commands.
- Verified Super+N, note capture and native folder selection on a live Hyprland 0.57.2 desktop.

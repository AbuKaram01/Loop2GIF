# Architecture

Loop2GIF is a single-process GTK4 / libadwaita app. FFmpeg runs as a child process.

## Layers

```
 ui  ──►  services  ──►  core
```

A layer imports only from the layers to its right. `tests/test_architecture.py` enforces this.

| Layer | Package | Depends on | Role |
|-------|---------|------------|------|
| Core | `loop2gif.core` | Python standard library | Rules and data. No GTK, GLib or processes. Fully unit tested and type checked. |
| Services | `loop2gif.services` | core, GLib / Gio | Side effects: FFmpeg and ffprobe processes, temporary files, the final copy. |
| UI | `loop2gif.ui` | core, services, GTK, libadwaita | Widgets and user interaction. No FFmpeg knowledge. |

`main.py` creates the application. `app_info.py` holds names and links.

## Modules

### core

| Module | Responsibility |
|--------|----------------|
| `limits.py` | Ranges and defaults for duration, width and frame rate |
| `models.py` | `Settings`, `Crop`, `VideoInfo`, and derived values (clip length, output size) |
| `timecode.py` | Parse `90`, `1:30`, `0:01:30`; format durations |
| `validation.py` | `validate()` raises `SettingsError` with a user-facing message |
| `command.py` | Filter graph and FFmpeg / ffprobe argument lists. Starts nothing |
| `probe.py` | Parse ffprobe JSON (size, duration, rotation) |
| `progress.py` | Parse `-progress` lines, compute completion |
| `memory.py` | Estimate peak memory, read the memory budget |
| `units.py` | Human-readable sizes |
| `appearance.py` | Color scheme names: system, light, dark |
| `languages.py` | Supported languages, direction, choosing one from a preference and the system list |
| `translation.py` | `_()` and `N_()`, the active catalog, helpers for right-to-left text |
| `preferences.py` | `Preferences` and its dictionary form |
| `history.py` | `HistoryEntry`, `History` (newest first, limited), grouping by day |

### services

| Module | Responsibility |
|--------|----------------|
| `conversion.py` | `ConversionJob`: runs FFmpeg, reports progress, handles cancel and cleanup |
| `probe.py` | Runs ffprobe without blocking the main loop |
| `storage.py` | `Workspace` (temp GIF and log), `save_gif()` |
| `json_store.py` | Atomic JSON files that tolerate damaged content |
| `preferences_store.py`, `history_store.py` | Load and save preferences and history |
| `language.py` | Load the gettext catalog, follow or override the system language |
| `paths.py`, `errors.py` | Where files live, `StorageError` |

### ui

| Module | Responsibility |
|--------|----------------|
| `window.py` | Main window. Connects the form, the action bar and the job |
| `settings_form.py` | All settings. Returns a `Settings` object |
| `action_bar.py` | Estimate and Create button, or progress and Cancel |
| `file_dialogs.py` | Open and save choosers (portal aware) |
| `dialogs.py` | Error, confirmation and About dialogs |
| `widgets.py` | `SpinRow`, `ChoiceRow` |
| `history_window.py` | Past GIFs grouped by day. Open, convert again, remove, clear |
| `preferences_window.py` | Theme, language and history options |
| `welcome_window.py` | Welcome guide carousel |
| `language.py` | Default text direction for right-to-left languages |
| `appearance.py` | Applies the color scheme through `Adw.StyleManager` |

## Conversion

```
ffmpeg -nostdin -nostats -loglevel error -progress pipe:1
       -ss START -t DURATION -i INPUT -an -sn -dn
       -vf "[crop,]fps=F,scale=W:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse[=dither=bayer:bayer_scale=5]"
       -f gif -y TEMP
```

- One pass, no intermediate files. Started through `nice -n 10` when available.
- `palettegen` needs every frame before `paletteuse` can run, so memory grows with frames × width × height. `core.memory` predicts it (checked against measured peaks, within about 10%). The Create button is disabled above 50% of `MemAvailable`.
- ffprobe supplies size, duration and rotation. It sets the crop limits and improves the estimate. The app works without it.

## Flow

1. Video chosen (dialog, drop or command line) → `Loop2GifWindow.load_video` → `services.probe`.
2. Any form change → `_refresh` updates the estimate and the Create button.
3. Create → `form.read_settings` → `core.validate` → save dialog → `start_conversion`.
4. `ConversionJob` reads `out_time_us` lines and reports a fraction. The bar pulses until the first one arrives.
5. Success → `job.save_to(destination)` copies the temp GIF. Failure → the last log lines are shown.
6. Cancel sends SIGTERM. Closing the window kills FFmpeg. Temporary files are always removed.

There are no threads. Everything runs on the GLib main loop.

## Features

### History

- Each successful conversion adds a `HistoryEntry`: the settings used, the output name and URI, its size and the time. The newest 200 are kept.
- Stored in `history.json`. Writes are atomic and a damaged file is read as empty.
- **Convert again** reloads the source video and fills the form with the stored settings.
- A row whose GIF no longer exists is marked and cannot be opened.
- Turn it off or clear it in Preferences. The list can also be cleared from the History window.

### Languages

- Text is translated with gettext. Source strings are English. `.po` files are in `po/`.
- Constants that hold text use `N_()` and are translated with `_()` where they are used, so a language change is seen at once.
- A language change rebuilds the windows, because right-to-left direction applies to new widgets only. The loaded video and settings are kept. The option is disabled during a conversion.
- Arabic, Persian and Hebrew are right-to-left (`right_to_left` in `core/languages.py`). Sizes such as `63 MB` are isolated (`isolate_ltr`) and lines start on the reading side (`align_to_language`).
- The Flatpak sets `separate-locales: false` so every translation stays in the app.
- To add a language: add it to `core/languages.py`, add the code to `po/LINGUAS`, create the `.po` with `msgmerge` or `msginit`. A test checks that the list, `LINGUAS` and the `.po` files agree and that no string is missing.

### Appearance

- Preferences → Theme: Follow system, Light or Dark. It uses `Adw.StyleManager`, so every open window changes at once and no rebuild is needed.
- Applied at startup and when the choice changes. Stored as `color_scheme`. An unknown stored value falls back to the system setting.

### Welcome guide

Five pages in a carousel. It opens once, on the first run, and from the main menu at any time. The flag is kept in the preferences.

## Data

| File | Content |
|------|---------|
| `preferences.json` (config folder) | Language, theme, history on or off, welcome guide seen |
| `history.json` (data folder) | History entries |

Both are inside the app's private folders in the Flatpak. They stay on the device.

## Compatibility

Baseline: GTK 4.8, libadwaita 1.2, Python 3.9.

- Use only APIs available at the baseline.
- Newer APIs are guarded: `Adw.AboutDialog` (1.5) falls back to `Adw.AboutWindow` (1.2).
- File dialogs use `Gtk.FileChooserNative`, which exists in all GTK 4 versions and uses portals in Flatpak.
- No UI files or resources. The interface is built in code.

## Conventions

- One responsibility per module. Functions are short and named for what they do.
- No magic numbers. Limits, defaults and tuning values are named constants.
- Errors are exceptions with user-facing messages (`SettingsError`, `TimecodeError`, `ConversionError`, `StorageError`). The UI catches them and shows the text.
- Pure functions take their inputs as arguments. Lookups of the environment (`nice`, `ffmpeg`, memory) happen in services and the UI.
- Every source file starts with an SPDX header.
- Style is checked with `ruff`. `core` is checked with `mypy --strict`.

## Packaging

- `meson.build` installs the launcher, the `loop2gif` package, the compiled translations, the desktop file, the metainfo and the icon.
- `io.github.abukaram01.loop2gif.yaml` builds dav1d, then a minimal FFmpeg (software decoders, GIF encoder, only the filters used), then the app.
- Sandbox: Wayland / X11 and DRI only. No network, no filesystem access. Files go through portals.

## Tests

```sh
meson test -C build                          # unit tests, desktop file, metainfo
ruff check . && ruff format --check .        # style
mypy src/loop2gif/core                       # types
```

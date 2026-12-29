# Loop2GIF

Turn a video, or a part of it, into a GIF. GTK4 + libadwaita app written in Python. FFmpeg does the work.

![Loop2GIF](screenshots/main.png)

## Features

- Start time, duration, width and frame rate
- Optional crop and Bayer dithering
- Progress, cancel, and a memory estimate before encoding
- Drag and drop, or open a video from the file manager
- History of created GIFs, with one click to convert again using the same settings
- 20 languages with live switching, including right-to-left Arabic, Persian and Hebrew: English, العربية, Deutsch, Español, فارسی, Français, עברית, हिन्दी, Bahasa Indonesia, Italiano, 日本語, 한국어, Nederlands, Polski, Português (Brasil), Русский, Türkçe, Українська, Tiếng Việt, 简体中文
- Light, dark or system theme, chosen in Preferences
- Welcome guide on first run, available from the menu at any time
- Output is encoded to a temporary file first, so an existing GIF is never damaged by a failed run

## Why it is fast

- `-ss` before `-i` seeks without decoding what comes before the clip
- `-t` stops reading after the clip
- `fps` runs before `scale`, so fewer frames are resized
- One FFmpeg pass: `split → palettegen → paletteuse`, with no temporary frames and no second decode
- Bayer dithering is cheaper than error diffusion and gives smaller files
- Audio, subtitles and data streams are skipped (`-an -sn -dn`)
- FFmpeg runs with `nice -n 10`, so the desktop stays responsive
- The palette needs every frame in memory. The app estimates this and blocks jobs above 50% of the available RAM

## Compatibility

| Component | Minimum |
|-----------|---------|
| GTK | 4.8 |
| libadwaita | 1.2 (works on newer versions, including 1.10) |
| Python | 3.9 |
| PyGObject | 3.42 |

## Run from source

Debian / Ubuntu:

```sh
sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 ffmpeg meson gettext
meson setup build --prefix="$HOME/.local"
meson install -C build
loop2gif
```

## Flatpak

```sh
flatpak install flathub org.gnome.Platform//51 org.gnome.Sdk//51
flatpak-builder --user --install --force-clean build-dir io.github.abukaram01.loop2gif.yaml
flatpak run io.github.abukaram01.loop2gif
```

The Flatpak builds its own minimal FFmpeg and has no filesystem or network access. Files go through the portal file chooser.

## Development

```sh
meson test -C build                    # unit tests, translations, desktop file, metainfo
ruff check . && ruff format --check .  # style
mypy src/loop2gif/core                 # types
```

Translations live in `po/`. They have not been reviewed by native speakers yet: corrections are welcome. See [ARCHITECTURE.md](ARCHITECTURE.md) to add a language.

The code is split into `core` (rules, no GTK), `services` (FFmpeg and files) and `ui`. See [ARCHITECTURE.md](ARCHITECTURE.md).

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [SECURITY.md](SECURITY.md)
- [Notice](Notice/): third-party licenses

## Bundled components

| Component | License |
|-----------|---------|
| FFmpeg (minimal build, no GPL or nonfree parts) | LGPL-2.1-or-later |
| dav1d | BSD-2-Clause |

## License

MIT. See [LICENSE](LICENSE).

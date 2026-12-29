# Security Policy

## Supported versions

Only the latest release is supported.

## Reporting a vulnerability

Do not open a public issue.

- Use GitHub private vulnerability reporting (Security tab → Report a vulnerability), or
- Email abukaram01@proton.me

Include the version, the steps to reproduce, and a sample file if one is needed. Reports are handled on a best-effort basis.

## Security model

- No network access and no telemetry. The Flatpak has no network and no filesystem permission. Files are opened and saved through portals.
- FFmpeg is started with an argument list, never through a shell.
- The input path is always absolute, so it cannot be read as an option or a protocol.
- The filter graph is built only from validated numbers. No user text reaches it.
- The Flatpak FFmpeg is a minimal build: network disabled, protocols limited to `file` and `pipe`, a short list of demuxers, decoders and filters.
- Output is written to a private temp file in the cache folder, then copied to the chosen destination. The input is never overwritten.
- Jobs above 50% of the available memory are blocked.
- Preferences and history are two small JSON files in the app's own folders. They stay on the device and are never sent anywhere. History holds file paths and names. Turn it off or clear it in Preferences.
- Both files are written atomically. A damaged file is ignored.

## Known limits

- Decoding untrusted media is the main risk. A flaw in FFmpeg or dav1d can be triggered by a crafted video. Open files from unknown sources only in the Flatpak, and keep it updated.
- The memory guard protects against running out of memory. It is not a defense against malicious input.
- Outside the Flatpak, the app runs with the permissions of the user.

## Dependencies

FFmpeg and dav1d are pinned to a tag and commit in the manifest. Update them when upstream publishes a security fix.

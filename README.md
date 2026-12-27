# Fingerprint Settings

A small GTK 4 window for adding, testing and removing fingerprints on Linux.
It's meant for desktops without a fingerprint settings page of their own, such
as Hyprland and Sway.

![The main window, listing one fingerprint](docs/main.png)

It talks to [fprintd](https://fprint.freedesktop.org/) over D-Bus, so your
reader has to work with fprintd first. If `fprintd-enroll` works in a terminal,
this should too.

> **Status: new.** Adding a finger is confirmed on one real reader, a Synaptics
> `06cb:00e7` with the
> [fpdrv](https://github.com/HansHoogerwerf/synaptics-00e7-fpdrv) driver.
> Everything else is covered by automated tests against a fake fprintd. Reports
> from other readers are welcome.

## Requirements

- fprintd, and a reader it supports
- Python 3 with PyGObject, GTK 4, and libadwaita 1.5 or newer
- A running polkit agent, for the password prompt

On Arch: `sudo pacman -S --needed fprintd python-gobject gtk4 libadwaita`

## Install

For your user only:

```sh
make install PREFIX=$HOME/.local
```

For everyone: `sudo make install`

Then open **Fingerprints** from your launcher, or run `fingerprint-settings`.
To remove it, run `make uninstall` with the same `PREFIX`.

## Using fingerprints to unlock

This app only manages fingerprints. Your lock screen has to be set up to use
them. For hyprlock, add this to `hyprlock.conf`:

```ini
auth {
    fingerprint {
        enabled = true
    }
}
```

Before relying on it, press **Test** and check that a finger you haven't added
is **not** recognised.

## Floating window in Hyprland

With a Lua config:

```lua
hl.window_rule({
    name   = "fingerprint-settings",
    match  = { class = [[^(io\.github\.PrateekSavanur\.FingerprintSettings)$]] },
    float  = true,
    size   = { 440, 520 },
    center = true,
})
```

## Tests

```sh
make test
```

This opens the window briefly in your session. It uses a private D-Bus bus and
a fake reader, so your own fingerprints aren't touched.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

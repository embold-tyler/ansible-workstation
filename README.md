# ansible-workstation

Provisions this workstation (Gigabyte AERO 17 KC, Fedora Workstation 44, GNOME,
dual-booting Windows) and, through a separate play, a MacBook (see
[macOS](#macos)). Fedora is the tested path; Ubuntu branches are kept from
the original playbook but are **untested** — package names there have not been
verified against live repos the way the Fedora ones have.

## Run

```bash
ansible-galaxy install -r requirements.yml
ansible-playbook playbook.yml --ask-become-pass
```

Useful tags: `repos`, `base`, `hardware`, `apps`, `dev`, `dotfiles`, `upgrade`.

```bash
# skip the full system upgrade on a re-run
ansible-playbook playbook.yml --ask-become-pass --skip-tags upgrade
```

## macOS

A separate play (`os_Darwin`) runs the `macos`, `development` and `dotfiles`
roles. The Linux play is unchanged. It is written for Apple Silicon and has not
yet been run on a real Mac.

Bootstrap on a fresh Mac:

```bash
xcode-select --install          # git, python3, compilers
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
eval "$(/opt/homebrew/bin/brew shellenv)"
brew install ansible
git clone https://github.com/embold-tyler/ansible-workstation.git && cd ansible-workstation
ansible-galaxy install -r requirements.yml
ansible-playbook playbook.yml   # no --ask-become-pass: the macos role asks once
```

Homebrew refuses to run as root, so the play runs as you and the `macos` role
prompts for your login password once. It uses that for `sudo` tasks and for
casks that ship a `.pkg`.

What replaces what:

| Fedora | macOS |
| --- | --- |
| dnf, Flatpak | Homebrew formulae and casks (`packages_*_macos`, `macos_casks`) |
| Ptyxis | iTerm2, with a Catppuccin profile generated from the Ptyxis palette |
| Vicinae, Emoji Copy, Caffeine, espanso | Raycast |
| Tiling Assistant | built-in tiling (double-click a window's top edge for full height) |
| lerd | Herd |
| Podman | Podman and Podman Desktop |
| Fingerprint, Gaze | Touch ID, also for `sudo` (`/etc/pam.d/sudo_local`) |
| LUKS and TPM | FileVault (the play warns if it is off) |
| Night Theme Switcher | Appearance: Auto |
| Remmina, FileZilla, Curtail, Upscaler | Windows App, Cyberduck, ImageOptim, Upscayl |
| Betterbird, Okular, gThumb, Kooha, Pika | Apple Mail, Preview, Cmd+Shift+5, Time Machine |
| GSConnect, RQuickShare | none (Pixel Quick Share works with AirDrop) |

Workspace switching is Ctrl+Cmd+Left/Right, which is the same physical chord as
Ctrl+Super on a PC keyboard (Win maps to Cmd). Spotlight's Cmd+Space is turned
off so Raycast can take it. macOS has no shortcut for moving a window to another
workspace; drag it instead.

Screenshots save to `~/Pictures/Screenshots` with window shadows disabled.
`ssh://` links open in iTerm2 and `ftp://`, `ftps://` and `sftp://` in Cyberduck
(set with `duti`, see `macos_url_handlers`).

iTerm2 draws emoji with Noto Color Emoji (`iterm_emoji_ranges`), which needs
GPU rendering off; the GPU renderer turns non-Apple emoji into silhouettes. The
profile is a dynamic profile with `Rewritable: false`: if iTerm2 offers to "Mark
as Rewritable", cancel, or it rewrites the file down to a few keys.

### Karabiner-Elements

`roles/macos/files/karabiner-pc-keys.json` holds the PC keyboard rules: Home/End
move within the line (Ctrl+A/E in terminals), Print Screen opens the screenshot
toolbar, Ctrl+Super+L locks the screen, and tapping Super alone opens Raycast. The play copies the file into
Karabiner's assets and merges its rules into the selected profile by
description, so rules added in Karabiner's UI are kept. A rule deleted from the
file stays in Karabiner until you remove it there.

Karabiner needs its driver and Input Monitoring approved once, by hand.

### Raycast

Raycast keeps its settings in its own database, so these are manual:

- Hotkey: Cmd+Space.
- Clipboard History: Cmd+Shift+V (Cmd+V is paste on a Mac, so Super+V can't carry over).
- Switch Windows: Option+Tab, for GNOME's Alt+Tab window switcher.
- Snippets: Raycast > Import Snippets, using a JSON file converted from espanso.
  Static snippets convert directly. Ones that used espanso `vars` (dates, shell
  output, forms) need re-creating with Raycast placeholders such as `{date}`
  and `{clipboard}`.

## Why the previous run died

The first run aborted in the `common` role and never reached the later roles.
Causes, all now fixed:

| Old value                                            | Problem                                  | Now                                                               |
| ---------------------------------------------------- | ---------------------------------------- | ----------------------------------------------------------------- |
| `neofetch`                                           | retired upstream, absent from F44        | `fastfetch`                                                       |
| `pandoc`                                             | renamed                                  | `pandoc-cli`                                                      |
| `p7zip`, `p7zip-plugins`                             | renamed                                  | `7zip`                                                            |
| `util-linux-user`                                    | merged upstream                          | `util-linux` (provides `chsh`)                                    |
| `vim`                                                | metapackage does not exist               | `vim-enhanced`                                                    |
| `wget`                                               | replaced by wget2                        | `wget2-wget`                                                      |
| `nodejs`                                             | F44 ships only `nodejs22`/`nodejs24`     | managed by `fnm`                                                  |
| copr `atim/vicinae`                                  | HTTP 404                                 | dropped                                                           |
| copr `espanso/espanso`                               | HTTP 404                                 | dropped (upstream copr is `eclipseo/espanso`, not currently used) |
| copr `elxreno/coolercontrol`                         | HTTP 404                                 | `codifryed/CoolerControl`                                         |
| `stdout_callback = yaml`                             | removed in community.general 12          | `result_format = yaml`                                            |
| PWA template ran `flatpak run com.google.Chrome`     | Chrome is an RPM at `/opt/google/chrome` | `google-chrome-stable --app=`                                     |
| `dotfiles` role wrote a stub `~/.zshrc`              | shadows the real chezmoi dotfiles        | `chezmoi init` from the dotfiles repo                             |
| flatpak `io.balena.etcher`                           | ID does not exist on Flathub             | vendor RPM from the balena GitHub release                         |
| flatpak `uk.co.screamingfrog.ScreamingFrogSEOSpider` | ID does not exist on Flathub             | vendor RPM, version pinned in `group_vars`                        |

Every Fedora package name in `group_vars/all.yml` was checked against the live
F44 repos, and every COPR against the Copr API, before being committed here.

## Fingerprint reader

`roles/hardware` installs a udev rule that keeps the ELAN `04f3:0c11` sensor out
of USB autosuspend. Without it, enrollment fails with _"Failed to enroll new
fingerprint"_ / `fprintd: transfer timed out`, because usbcore suspends the
sensor after 2s and the next libfprint transfer never completes.

After the run, enroll as your normal user (**not** with sudo):

```bash
fprintd-enroll
fprintd-list "$USER"
```

## Packaging policy

Prefer a vendor RPM over a flatpak wherever one exists to avoid permissions
issues from sandboxed flatpaks.

## Terminal

Ptyxis is the default terminal emulator, and the desktop role:

- writes `~/.config/xdg-terminals.list` to resolve "Open in Terminal" / open-in-console (`org.gnome.Ptyxis.desktop`)
- sets the legacy `org.gnome.desktop.default-applications.terminal` key
- registers a `ptyxis-ssh.desktop` as the `x-scheme-handler/ssh` handler, so
  ssh:// links clicked in a browser open in Ptyxis
- installs a Catppuccin dual-mode palette and configures default window dimensions, font, and opacity (see `roles/desktop/tasks/ptyxis.yml`)

### Stray characters when pasting, and dead Home/End

Both were the shell, not the terminal. In `dot_zshrc`:

- `unset zle_bracketed_paste` meant that when a TUI exited without clearing
  bracketed-paste mode, zle stopped stripping the `200~`/`201~` markers the
  terminal was still sending, so they landed in the buffer. Removed — zsh
  re-asserts the correct mode each prompt and always strips them.
- zsh binds neither Home nor End by default, and terminals disagree on CSI
  (`^[[H`) vs SS3 (`^[OH`). Both forms are now bound, plus Delete,
  Ctrl-Delete, Ctrl-Backspace and Ctrl-Left/Right.

## Keyboard shortcuts

| Shortcut                                    | Action                                      |
| ------------------------------------------- | ------------------------------------------- |
| `Alt+Tab` / `Shift+Alt+Tab`                 | switch **windows**                          |
| `Super+Tab` / `Shift+Super+Tab`             | switch **applications**                     |
| `Super+grave`                               | cycle windows of the current app            |
| `Ctrl+Super+Left` / `Ctrl+Super+Right`       | switch **workspaces** (matches Windows)     |
| `Ctrl+Shift+Super+Left` / `...Right`        | move window to workspace                    |
| `Super+Shift+Up`                            | toggle vertical maximize (Tiling Assistant) |
| `Super+Space`                               | Vicinae launcher                            |
| `Super+V`                                   | Vicinae clipboard history                   |
| `Super+.`                                   | Emoji Copy, inserted at the cursor          |
| `Super+Shift+D`                             | toggle light/dark                           |
| `Super+Shift+C`                             | colour picker (gcolor3)                     |
| `Super+Shift+O`                             | screenshot-region OCR to clipboard          |
| `Super+Shift+K`                             | Caffeine (inhibit sleep)                    |
| `Shift+Alt+Space`                           | espanso search bar                          |

Four bindings were already taken and are reassigned first, in
`gnome_keybinding_conflicts` — assigning over a live binding leaves neither
working:

- `Super+V` was `toggle-message-tray` → now `Super+M` only
- `Super+Tab` was `switch-group` → moved to `Super+grave`
- `Super+.` was ibus's emoji picker → cleared, handed to Emoji Copy
- `Super+Space` was `switch-input-source` → cleared (one `us` layout here)

## GNOME extensions

Installed from extensions.gnome.org into `~/.local/share/gnome-shell/extensions`
so there is a single location and update path. Fedora _does_ package Caffeine,
but the RPM installs system-wide and would duplicate a user copy.

Extension gsettings schemas are **not** on the default gsettings path, so every
`gsettings` call for one needs `--schemadir`. Without it the command exits 0 and
changes nothing.

`version_tag` values in `gnome_extensions_ego` pin the GNOME 50 build and must be
bumped by hand on a Shell upgrade.

EGO's `/download-extension` endpoint returns 500 from time to time while the
rest of the site stays up, so the role stats each extension first, only fetches
what is missing, retries, and fails only if something is _still_ absent
afterwards. A download failure for an already-installed extension is not an
error. Note the download uses `ignore_errors` rather than `failed_when: false`:
the latter rewrites `failed` to `false` on the result, so a failed download
would pass the filter and the install step would run against a zip that was
never written.

Extensions are enabled by writing `org.gnome.shell enabled-extensions` directly
rather than calling `gnome-extensions enable`, which fails with "does not exist"
for anything the running Shell has not rescanned — always the case for an
extension installed in the same run. Emoji Selector (1162) is not included — it
supports GNOME 43 at most.

## Launcher

**Clipboard history needs the `vicinae@dagimg-dot` Shell extension.** GNOME's
Mutter implements no clipboard-monitoring Wayland protocol — it has neither
`zwlr_data_control_manager_v1` nor `ext_data_control_manager_v1` — so Vicinae
cannot watch the clipboard on its own. Without the extension it silently falls
back to a dummy clipboard server and the UI reads "Clipboard monitoring
unavailable". The extension is in `gnome_extensions_ego`.

Vicinae ships a tarball and an AppImage. **The tarball cannot run on Fedora 44**:
it is linked against glibc 2.44 (Fedora 44 has 2.43) plus Qt private API, and
needs `libqalculate.so.23`, `libLayerShellQtInterface.so.6` and
`libKF6SyntaxHighlighting.so.6`. The AppImage bundles all of that and works, so
that is what the playbook installs.

### Extensions (manual — no CLI install exists yet)

Vicinae has no `vicinae extension install` command (open feature request:
[vicinaehq/vicinae#1884](https://github.com/vicinaehq/vicinae/issues/1884)), so
this can't be scripted here. Installing is still one click each from Vicinae's
built-in Raycast store — this is just the checklist, carried over from the
Windows Raycast setup, with Windows-only extensions dropped and duplicates
resolved:

- [ ] unicode-symbols · gmail · diff-checker · gif-search · random · docker ·
      tailwindcss · github · web-converter · visual-studio-code ·
      google-tasks · regex-tester · font-awesome · search-mdn ·
      unix-timestamp · tw-colorpicker · gitmoji · vim-bro · placeholder ·
      base64 · lorem-ipsum · slack · whois · media-converter · cheatsheets ·
      get-favicon · search-npm · ip-geolocation · cloudflare · 1password
- [ ] espanso — a Vicinae-store version exists and is installed; unverified
      whether it actually works yet.

Dropped as Windows-only (no Linux build, or Vicinae's built-in window switcher
already covers it): `wsl-manager`, `windows-terminal`,
`powertoys-tool-runner`, `ports` (admin-rights process killing, Windows
10+ only), `window-walker` (superseded by Vicinae's built-in window switcher).

`runcloud` and `wphaven` are our own extensions (source in the Windows box's
`Code/raycast`), not store installs — `runcloud` was already forked from
macOS to Windows and needs the same treatment for Linux; `wphaven` still
needs porting too.

## Face unlock

`roles/gaze` installs [Gaze](https://github.com/GunduLabs/gaze) from the Gundu Labs
repo and selects a custom authselect profile for it. It uses the IR camera in a
Windows Hello webcam (Logitech Brio 4K, the original; the MX Brio and Brio
100/300/500 have no IR sensor).

- **Packages stay at `latest`.** 0.3.3 broke the lock screen (keyring unlock under
  SELinux) and hung on the colour → IR camera hand-off; 0.3.4 fixed both.
- **Camera by USB ID.** `gaze_camera_usb_id` is used for both `rgb` and `ir`, and
  Gaze picks the colour and IR nodes from it at runtime. Port-based PipeWire paths
  break when the Brio moves between the dock and the laptop, and Gaze rejects
  `/dev/v4l/by-id` symlinks.
- **No emitter setup.** The Brio pulses its own IR LED, so `emitter_enabled` stays
  off. In the dark the colour camera reports too dark and IR takes over.
- **Keyring unlock.** `unlock_gnome_keyring` hands a TPM-sealed copy of your
  password to GNOME Keyring on face login.

Enrollment is manual: `gaze add-face <name>`, then `gaze refine-face <name>` if a
profile lacks IR captures, and `sudo gaze keyring` for keyring unlock.

When it misbehaves, `gaze doctor` checks the install. It does not show why an
attempt failed. For that, add a gazed drop-in with
`Environment=RUST_LOG=gazed=debug,gaze_vision=debug`, which logs per-frame match
and liveness scores.

## Disk encryption

See [docs/disk-encryption.md](docs/disk-encryption.md) for the in-place
LUKS2 conversion. `roles/luks_tpm` handles TPM2 enrolment afterwards and is a
no-op until the volume is actually encrypted.

## Secrets and SSH

Keys live in 1Password, not `~/.ssh`, so one vault serves Fedora, Windows and
Coder workspaces. The dotfiles role points `ssh` at `~/.1password/agent.sock`
and masks gnome-keyring's competing agent, which otherwise wins `$SSH_AUTH_SOCK`.

`gh` is wrapped by the 1Password shell plugin (`op plugin run -- gh`), so raw
`gh auth status` reports "not logged in" and any _non-interactive_ `gh` call
(scripts, CI, an agent's shell) has no credentials. That is expected, not a
broken setup.

## What is deliberately not automated

- **1Password sign-in** and `op plugin init gh` — interactive.
- **`coder login`** — interactive.
- **Chrome web apps.** Generating `--app=<url>` launchers here produced a
  second, icon-less copy of every app alongside the real Chrome-installed ones,
  and the generated copies could not be uninstalled from the app grid. Install
  them from inside Chrome instead; the playbook only prints a reminder.
- **Dotfiles** are skipped unless SSH auth to GitHub already works; the play
  prints how to re-run just that tag afterwards.

# Nightdrive packages

RPM specs for the Hyprland stack that [Nightdrive](https://github.com/nightdrive-sh/nightdrive) installs on Fedora,
built for **aarch64** (Apple Silicon with Asahi Linux) and **x86_64** in the COPR repo
[@nightdrive/nightdrive](https://copr.fedorainfracloud.org/coprs/g/nightdrive/nightdrive/), owned by the Fedora
Accounts group `nightdrive` (until 21.10.2026 the personal project `jarilehtinen/nightdrive`).

For Fedora 44 and 45. Neither ships Hyprland, and their Hyprland libraries are too old for Hyprland 0.56 and later. Nightdrive used the
`arcaneon/arcos` COPR until its aarch64 builds fell behind; this repo keeps both architectures building.

## Use

```sh
sudo dnf copr enable @nightdrive/nightdrive
sudo dnf install hyprland hyprlock hypridle hyprpolkitagent xdg-desktop-portal-hyprland
```

Nightdrive's `install.sh` does this itself, with `includepkgs` limiting the repo to these packages.

## Packages

| Package | Version | What |
| --- | --- | --- |
| hyprutils | 0.14.3 | Shared utility library |
| hyprwayland-scanner | 0.4.6 | Wayland protocol code generator (build tool) |
| hyprland-protocols | 0.8.0 | Hyprland's Wayland protocol extensions |
| lua5.5 | 5.5.1 | Lua 5.5, for Hyprland's Lua config: only for Fedora 44, which has 5.4 (45 has 5.5) |
| uwsm | 0.27.1 | Universal Wayland Session Manager |
| hyprlang | 0.6.8 | Hyprland's config language |
| hyprwire | 0.3.1 | Hyprland's IPC wire protocol |
| hyprgraphics | 0.5.1 | Image loading and rendering |
| hyprcursor | 0.1.13 | Cursor theme format |
| aquamarine | 0.16.0 | Rendering backend |
| hyprtoolkit | 0.6.0 | UI toolkit (hyprpolkitagent, hyprland-guiutils) |
| hyprland | 0.57.2 | The compositor (with hyprland-uwsm) |
| xdg-desktop-portal-hyprland | 1.4.1 | Screen sharing and other portals |
| hyprlock | 0.9.6 | Screen locker |
| hypridle | 0.1.8 | Idle daemon |
| hyprpolkitagent | 0.2.0^git (main, 19.11.2026) | Polkit authentication agent |
| hyprland-guiutils | 0.2.2 | Hyprland's dialogs (hyprland-dialog, update screen) |
| ghostty | 1.3.1 | Terminal (Install › Software › Terminals): not in Fedora or on Flathub |
| deck | 0.1.1 | Nightdrive's Spotify player (the Deck app), so it isn't compiled on every machine |
| wayvnc | 0.10.2 | VNC server for Nightdrive's VNC Display plugin: Fedora 44 and 45 have 0.9.1, which crashes on Hyprland |
| quickshell | 0.3.2 | The toolkit Nightdrive's bar, menus and apps run on: Fedora's 0.2.1 snapshot crashes on Hyprland 0.57 |

Each lives in its own folder as `<name>/<name>.spec`. The sources are downloaded from the spec's `Source` URLs, so the
repo holds only specs. Ghostty's Zig dependencies can't be: `ghostty/sources.sh` fetches them when the SRPM is made, and
the build uses Zig's own release of the version Ghostty needs (Fedora's is newer). COPR may make the SRPM on a
ppc64le builder: the script then downloads that Zig itself, so a new Zig version needs its sum in `sources.sha256` too. Deck's crates are vendored the
same way (`deck/sources.sh`), as COPR's builds have no network. wayvnc has neatvnc and aml built in (meson subprojects, static,
versions at the top of its spec): their 1.0 sonames would replace the ones Fedora's Weston needs. Its patch (Hyprland's
black cursor off the output) is beside the spec, and `wayvnc/sources.sh` puts it with the sources. It leaves the COPR
once Fedora's own wayvnc is 0.10 or later. On Fedora 45 neatvnc gets upstream's four patches for nettle 4 (`neatvnc-nettle4*.patch`; the last, `-dh`, on 44 too). Quickshell's spec is Fedora's at 0.3.2, with upstream's fix after
it and five patches of ours, all beside the spec, and no crash handler (cpptrace isn't in Fedora). The first of ours adds
`PointerHold` to `Quickshell.Wayland`, the touchpad's hold gesture, which Qt's wayland client ignores: Nightdrive's
apps stop a scroll's glide when the fingers land on it, and without it at their first move (Nightdrive #5645). The second adds the
pragma `EnableQtWebEngineQuick`, so a config can show a `WebEngineView` (Nightdrive's Maps, #5930): it loads QtWebEngine
by name when asked for, so the package doesn't require it. The third keeps the compiled QML on disk
(`~/.cache/quickshell/qml-units`), which Qt does only for `file:` addresses and not for Quickshell's `qs:` ones, so a
warm start no longer compiles the whole config (Nightdrive #5941). It imitates Qt's own `qmlcachegen` with its private
compiler API: with each new Qt version run `quickshell/test-unit-cache/run.sh QS` on the new build, which compares a config's
output with and without the cache. The fourth ends the config before the application: a `qs kill`
while the reload popup showed crashed on its way out (Nightdrive #5969, upstream's issue 950). The fifth reads the
.desktop files again only when an applications folder changes, not at every file made in the home folder (Nightdrive #6382);
`quickshell/test-desktop-entry-scan/run.py QS` tries it on a build. Quickshell uses Qt's private API, so it requires
the exact Qt version it was built with: a Fedora Qt update makes it uninstallable (the weekly check's broken
dependencies) and holds Qt back until it is rebuilt here. It leaves the COPR once Fedora's own is 0.3.2 or later and Qt or Quickshell has the hold gesture, and Quickshell a way to start QtWebEngine and a QML cache.
Hyprland carries its patches beside the spec (`hyprland/sources.sh` puts them with the sources). Two are upstream fixes
from after its release, which go with Hyprland 0.58: input capture's wheel ticks in value120 units (79d3046f), which Lan
Mouse needs to scroll the right way on a Mac, and a monitor without a mode skipped in the blur refresh (1aa477bed3). Two
are Nightdrive's own: a window group's tabs (groupbar) get the windows' drop shadow
(`hyprland-groupbar-tab-shadow.patch`), kept until Hyprland has an option for it, and input capture's keyboard keeps
emulating when a keymap update re-creates it mid-capture (`hyprland-input-capture-keyboard-reset.patch`: a Bluetooth
keyboard waking up left Cmd stuck on Lan Mouse's Mac), kept until upstream fixes it. Check both still apply on every
Hyprland update. hyprpolkitagent is a snapshot of
upstream's main for its fix that wraps a long message instead of cutting it (#85), with a patch of ours beside the spec
for the config path main broke (`~/.config/.config/…` without `XDG_CONFIG_HOME`); back to a release once one has both.

Each package's downloaded sources are checked against its `<name>/sources.sha256` before the SRPM is made
(`tools/verify-sources.sh`): an upstream archive that was re-tagged or replaced stops the build. The file's comment
says what each sum was checked against. Most of the Hyprland specs come from the `arcaneon/arcos` COPR by Christoph Pracht (their changelogs keep his
entries); hyprwire, hyprlock and hypridle were written here, as their arcos sources were no longer available.

## Building

COPR builds each package from this repo with the `make_srpm` method (`.copr/Makefile`), in the order of
`build-order.txt`: a line's packages need only the lines above it. A push to `main` rebuilds the packages whose
folder changed (GitHub webhook: the project's Settings › Integrations has its URL, which goes in this repo's
Settings › Webhooks, content type `application/json`).

Setting the COPR up (once; a member of the `nightdrive` group):

```sh
copr-cli create @nightdrive/nightdrive --chroot fedora-44-aarch64 --chroot fedora-44-x86_64 \
  --chroot fedora-45-aarch64 --chroot fedora-45-x86_64
for p in $(grep -vE '^\s*(#|$)' build-order.txt); do
  skip=(); [[ $p != *'<45' ]] || skip=(--chroot-denylist 'fedora-45-*'); p=${p%<*}   # lua5.5: Fedora 45 has its own
  copr-cli add-package-scm @nightdrive/nightdrive --name "$p" --clone-url https://github.com/nightdrive-sh/nightdrive-packages \
    --subdir "$p" --spec "$p.spec" --method make_srpm --webhook-rebuild on "${skip[@]}"
done
```

## Weekly checks

A GitHub Actions workflow (`.github/workflows/check.yml`, Mondays, or by hand under Actions) keeps an issue open for
each of these until the next run finds nothing:

- **Upstream updates:** releases newer than the specs (`tools/check-versions.py`; Quickshell's tags from its Forgejo), and of the libraries built into a
  package (its `Provides: bundled(…)`: neatvnc and aml in wayvnc, glaze in Hyprland) within their major version.
- **Broken dependencies (aarch64 / x86_64):** packages in the COPR that can't be installed on Fedora any more
  (`dnf repoclosure`, on each Fedora), usually a Fedora library update that changed its soname. They need a rebuild.

Nothing is rebuilt by the workflow itself.

## Updating a package

1. In `<name>/<name>.spec`: the new `Version`, `Release` back to `1`, and a `%changelog` entry. Its
   `sources.sha256` needs the new sources' sums: the failed build prints those of what it downloaded. Check
   them first against a source of their own: the SHA512 in Fedora's `sources` file (`src.fedoraproject.org/rpms/<name>`),
   as `sha512sum` gives it for the same download, the `sha256sums` in Arch Linux's PKGBUILD for the same URL
   (`gitlab.archlinux.org/archlinux/packaging/packages/<name>`), or upstream's own signature or checksums.
2. `./test-build.sh <name>` builds it in Fedora 44 and 45 containers (Podman) against the RPMs of an
   earlier full `./test-build.sh` in `out/` (`FEDORA=45` only one, `JOBS=6` at most so many cores). A library update needs its dependants rebuilt too: run them all.
3. Push. COPR builds the package; when a library's soname changes, rebuild its dependants there in build order.

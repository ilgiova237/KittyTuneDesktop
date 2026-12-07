# Experimental Snap package

This strict-confinement recipe repacks the official, checksum-pinned 2.0.0 deb
for amd64 and arm64. It targets core24 with the GNOME extension; it does not
request classic confinement. `grade: devel` deliberately keeps it out of stable
publication while desktop integration is being tested.

From the repository root on an Ubuntu host with Snapcraft:

```bash
# Snapcraft expects snap/snapcraft.yaml. Stage the recipe in a clean source checkout:
mkdir -p snap
cp packaging/snap/snapcraft.yaml snap/snapcraft.yaml
snapcraft pack
sudo snap install --dangerous ./kittytune_2.0.0_amd64.snap
snap run kittytune
sudo snap remove kittytune
```

Keep `packaging/snap/local/` in that checkout: the launcher part reads it relative
to the project root. Do not copy the YAML alone into an empty directory.
The local `--dangerous` install accepts an unsigned local snap only; store
publication uses the normal publisher/account and assertion process.

Before store submission, run on both architectures: cold launch, local playback,
streaming, account login/OAuth return, URL/file opening, media keys/MPRIS, tray,
Wayland/X11, downloads and persistence across refresh/removal. Test microphone
recognition and removable-media import with their optional interfaces connected.
These permissions may require a manual `snap connect`; microphone and removable
storage are not assumed to be automatically granted. Discord IPC and downloaded
native helpers also need sandbox testing. Do not grant blanket host access to
make those features appear to work.

The native binary and libraries are preserved beneath `/opt/KittyTune` inside
the snap; the wrapper uses SNAP and declares package ownership. The separate
managed-updates app change must be released before in-app update prompts fully
respect that declaration. Existing 2.0.0 does not implement that new contract.

Validation here covers the actual Snapcraft Core24Project model on both architectures, both official deb hashes and their real
package/executable/desktop layouts, plus launcher behavior with a fixture binary.
It does not establish a successful Snapcraft build or strict-sandbox runtime.
The publisher must reserve/check `kittytune`, build and review these tests, and
promote a release only after successful store review. No publisher credentials,
name registration or store upload are included in this branch.

The `Snap candidate native architecture builds` workflow now packs the recipe
on native amd64 and ARM64 Ubuntu 24.04 runners with the official Snapcraft build
action. It inspects strict confinement, installs the unsigned candidate locally,
records its interfaces and removes it. No Snap Store credentials or publication
are involved, and optional recording/removable-media access is not connected.
This does not replace GUI, audio or OAuth tests on an actual desktop. Hosted
snapd/AppArmor support must be assessed from the run, not assumed from the YAML.

The launcher explicitly routes AppDirs' APPDATA/LOCALAPPDATA contract into
SNAP_USER_COMMON, so settings and cache remain writable and survive refreshes
without depending on how the native runtime derives user.home. User music is
not relocated or deleted by the wrapper.

The first hosted build attempts stopped while installing the GNOME SDK/Mesa
build snaps, before the application recipe was built. CI now prepares those
required dependencies explicitly and retains Snapcraft logs, so a Store or
snapd infrastructure failure remains visible rather than being reported as
a successful package build.

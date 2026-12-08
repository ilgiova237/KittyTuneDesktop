# Installation lifecycle smoke checks

The `Package install, upgrade and removal smoke` workflow runs on clean
GitHub-hosted Windows, Ubuntu and macOS runners. It downloads two explicitly
selected stable releases, verifies the exact asset URLs, upload state, size and
SHA-256, installs/upgrades them, opens the GUI for ten seconds, removes the app,
and checks that settings/cache/download sentinels remain untouched.

It can be started manually, and changes to this dedicated `packaging/install-checks`
branch also run the matrix for the 1.9→2.0 transition. Pushes to other branches do
not trigger it. This is intentionally restricted because it runs real installers. The script refuses ordinary
machines and runners with pre-existing KittyTune user data. It does not sign in
to accounts, play protected content or modify a user's actual collection. Child
processes started by the launch probe are terminated, and installer logs are
uploaded on success or failure. Do not run these checks on self-hosted runners.

MSI uses an isolated install path and reads each ProductCode from the actual MSI
through the native Windows Installer API in read-only mode. Every database, view
and record handle is closed before invoking installation. macOS tests DMG mount/copy/upgrade/removal in a
temporary directory rather than replacing an existing /Applications bundle.
Linux uses apt on the disposable runner so dependency resolution and package
renames are visible. A clean process launch is not proof of audio playback,
OAuth callbacks, notifications, media controls, signing or Gatekeeper acceptance.

## Known migration issue to check

The published 1.9 deb is named `kitty-tune`, while the 2.0 deb is named
`kittytune` and uses a different `/opt` path. The smoke check intentionally fails
if installing 2.0 leaves 1.9 registered alongside it. Do not mask that result by
removing the old package before testing. The package maintainer must review the
upgrade relationship and resolve it in the actual installers if the test fails.

The local environment validated Python syntax and the downloaded release
metadata/layouts. It did not execute the hosted installation matrix. The workflow
has not been dispatched here; its logs and final status are still pending.
After merging, run it manually with the intended pair of tags and review each
platform's logs before publishing package-manager updates.

The first hosted Linux attempt stopped while configuring the 1.9 package because
the minimal runner lacked a writable desktop-menu directory. The Linux setup
now installs desktop-file-utils and gnome-menus, providing the desktop-menu
scaffolding expected by the real installer scripts. No installer hook is skipped
or forced to succeed. The upgrade/package-name checks still run unchanged.

A later Linux attempt was stopped before installation by GitHub's anonymous API
rate limit. Metadata requests now use the runner's read-only GITHUB_TOKEN, which
is never attached to release-asset downloads or their redirects. Windows MSI
operations are bounded to three minutes, with one-minute cleanup limits, to
produce useful failure logs instead of consuming the whole job timeout.

## Debian transition correction

The hosted test confirmed that the unmodified published 2.0 deb leaves 1.9
installed alongside it. `debian_transition.py` adds Provides, Conflicts and
Replaces for the legacy `kitty-tune` name to a new `kittytune` package before
publication. Other control fields, maintainer scripts and payload files are
preserved. Packages already named `kitty-tune` are copied without self-conflicts.
The original input is never overwritten.

The release workflow applies this correction before copying the final deb into
its distribution directory, before publishing checksums. The smoke matrix tests
a locally rebuilt candidate for Linux; its log and artifact explicitly identify
that candidate. Windows and macOS continue to test the published installers.
The published 2.0 deb is not changed by this branch. A maintainer release is
required to deliver the fix to users and refresh catalog checksums afterwards.

Reference: https://www.debian.org/doc/debian-policy/ch-relationships.html#replacing-whole-packages-forcing-their-removal

The Windows identity reader now uses msi.dll directly instead of starting a
PowerShell COM process. The workflow retains a progress log and bounds the
Windows process-termination probe. These changes provide diagnostics for the
previous cancelled runs; they do not establish that the cancellation cause was
COM, and a passing Windows run is still required.

Windows runs use native PowerShell on `windows-2022`, with separate bounded
download, MSI-identity and lifecycle steps. Diagnostic artifacts are uploaded
between phases so an installer or launch failure cannot hide earlier output.
Each phase revalidates cached installer bytes against authenticated upstream
metadata. MSI worker processes do not inherit the runner's output pipe; full
MSI logging remains enabled. All install/upgrade/launch/removal assertions are
retained. macOS now uses the alternate Apple Silicon `macos-26` runner.

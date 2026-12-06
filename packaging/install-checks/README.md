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
through Windows Installer COM. macOS tests DMG mount/copy/upgrade/removal in a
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

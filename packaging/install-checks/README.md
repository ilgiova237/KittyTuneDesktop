# Installation lifecycle smoke checks

The dedicated workflow tests the official 1.9.0-to-2.0.0 transition on disposable
GitHub-hosted Windows, Ubuntu and native Apple Silicon runners. It verifies
release asset origin, upload state, size and SHA-256; installs and upgrades;
opens each application version for ten seconds; removes the app; and checks
that settings, cache and music sentinels are preserved.

The script refuses ordinary machines, self-hosted runners and profiles with
pre-existing KittyTune data. It does not sign in to a service or use an actual
user collection. GUI child processes are terminated after the launch probes.
These checks do not establish audio playback, SoundCloud/OAuth login, protected
content, notifications, microphone access or signing/Gatekeeper acceptance.

## Windows

Native PowerShell on `windows-2022` runs separately bounded download, MSI
identity and lifecycle phases. Each phase revalidates cached bytes against the
upstream release metadata. The native Windows Installer API reads ProductCode
and ProductVersion in read-only mode and closes all database/view/record
handles before installation. Both versions use an isolated installation path.

MSI worker processes do not inherit the runner's output pipe. Full `/L*v`
installer logs remain enabled, and diagnostic artifacts are uploaded between
phases so completed phases remain inspectable if a later phase fails. Installer
and cleanup operations are bounded; unexpected exits still fail the test.

The complete Windows lifecycle passed, including both GUI launch probes and
user-data preservation:
https://github.com/ilgiova237/KittyTuneDesktop/actions/runs/48039122802/job/147383476550

## macOS

The workflow uses the native Apple Silicon `xcode-27` runner after unassigned
jobs on other Mac labels were cancelled. Each official DMG is mounted read-only,
its application copied into a temporary directory, launched, replaced during
upgrade and removed. An existing `/Applications` bundle is not replaced.

Native Apple Silicon DMG installation, upgrade, launch, removal and user-data
preservation passed alongside the Homebrew cask checks:
https://github.com/ilgiova237/KittyTuneDesktop/actions/runs/48043201909

## Debian transition correction

The published 1.9 Debian package is named `kitty-tune`, while the published 2.0
package is named `kittytune` and uses a different `/opt` path. Testing confirmed
that a plain upgrade leaves both packages installed. `debian_transition.py`
adds Provides, Conflicts and Replaces for the legacy name before future release
publication. Other control fields, maintainer scripts and payload files are
preserved. Packages already named `kitty-tune` are copied without self-conflicts.
The original input is never overwritten.

The release workflow applies this correction before copying the final Debian
artifact into its distribution directory, before publishing checksums. Linux
smoke checks test that rebuilt transition candidate with real apt dependency
resolution, a GUI launch, removal and preserved data. The original published
2.0 bytes are unchanged. A maintainer release is needed to deliver the fix;
catalog manifests and hashes must then be refreshed against the new bytes.

The candidate lifecycle passed:
https://github.com/ilgiova237/KittyTuneDesktop/actions/runs/48039122802/job/147383477082

## Running and reviewing

Changes to the dedicated `packaging/install-checks` branch trigger the workflow.
It can also be started manually with explicit stable from/to tags. It downloads
from Alan's original repository; the runner's read-only GITHUB_TOKEN is used
for api.github.com metadata only, never for release-download redirects.

Five focused unit tests cover the Debian control/payload transition, metadata
credential boundary, invalid tags and verification of cached installer bytes.
All installer logs and diagnostics are uploaded for review. Review the intended
release pair, runtime requirements and current platform logs before submitting
package updates.

Reference: https://www.debian.org/doc/debian-policy/ch-relationships.html#replacing-whole-packages-forcing-their-removal

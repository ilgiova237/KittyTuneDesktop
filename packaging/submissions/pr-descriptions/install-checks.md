Prevent the 1.9 kitty-tune package remaining alongside the renamed 2.0 kittytune package by adding the legacy package relationships before future Debian release publication. Add disposable-runner install, upgrade, launch, removal and user-data checks.

Validation and publication scope: The rebuilt Debian transition candidate and macOS lifecycle passed. Windows verified both installer identities, installed/upgraded 1.9 to 2.0, launched both versions, removed the app and preserved user data on windows-2022: https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48039122802/job/147383476550 . The published 2.0 Debian artifact is unchanged. Ship the Debian fix through a maintainer release, then regenerate catalog hashes.

Native Apple Silicon DMG installation, upgrade, both launch probes, removal and user-data preservation also passed: https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48043201909 .

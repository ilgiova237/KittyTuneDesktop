Add versioned WinGet manifests using the original alan7383/KittyTuneDesktop MSI releases. Keep packaging and submission instructions under packaging/winget.

Validation and publication scope: The pinned MSI identities, versions and hashes were inspected and the manifests validated. The direct Windows installation/upgrade/launch/removal and data-preservation check passed: https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48039122802/job/147383476550 . This does not publish an entry in microsoft/winget-pkgs.

Native WinGet client validation, local-manifest install, exact MSI identity/version,
Windows Installer per-user context and WinGet uninstall passed on Windows Server
2025: https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48065143261.
The manifest uses schema 1.10 for these standard MSI fields and explicitly sets
ALLUSERS=2 MSIINSTALLPERUSER=1. External catalog publication remains separate.

## Description

Add KittyTune 2.0.0, using the official Windows x64 MSI from
https://github.com/alan7383/KittyTuneDesktop/releases/tag/v2.0.0.

## Checklist

- [ ] Signed the [Contributor License Agreement](https://cla.opensource.microsoft.com)
- [x] Linked to an issue if applicable: no separate package request is required.

## Manifest checklist

- [x] Checked for an existing KittyTune PR before submission; the helper repeats this check.
- [x] Only one package version is changed: its three-file manifest set.
- [x] Validated with `winget validate --manifest <path>` on a native Windows CI runner.
- [x] Installed with `winget install --manifest <path>` on a native Windows CI runner.
- [ ] Manifest conforms to the 1.28 schema.

These manifests use the documented 1.10 schema for wider client compatibility.
Native WinGet validation, local-manifest installation, MSI identity/version,
per-user context and uninstall/removal passed on Windows Server 2025:
https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48065143261.
The official MSI's direct lifecycle also passed install/upgrade/launch/removal:
https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48039122802/job/147383476550.

Download URLs, MSI product/upgrade codes and the published SHA-256 were checked.
The contributor must personally review any Microsoft CLA request.

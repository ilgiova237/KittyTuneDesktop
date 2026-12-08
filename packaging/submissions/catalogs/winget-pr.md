## Description

Add KittyTune 2.0.0, using the official Windows x64 MSI from
https://github.com/alan7383/KittyTuneDesktop/releases/tag/v2.0.0.

## Checklist

- [ ] Signed the [Contributor License Agreement](https://cla.opensource.microsoft.com)
- [x] Linked to an issue if applicable: no separate package request is required.

## Manifest checklist

- [x] Checked for an existing KittyTune PR before submission; the helper repeats this check.
- [x] Only one package version is changed: its three-file manifest set.
- [ ] Validated with `winget validate --manifest <path>`.
- [ ] Installed with `winget install --manifest <path>`.
- [ ] Manifest conforms to the 1.28 schema.

These manifests use the documented 1.10 schema for wider client compatibility. Native WinGet client
validation/install/removal is being checked separately; do not mark it passed
without the successful workflow result. The official MSI's direct lifecycle
already passed on Windows:
https://github.com/ilgiova237/KittyTuneDesktop/actions/runs/48039122802/job/147383476550.

Download URLs, MSI product/upgrade codes and the published SHA-256 were checked.
The contributor must personally review any Microsoft CLA request.

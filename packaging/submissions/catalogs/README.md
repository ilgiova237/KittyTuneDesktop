# External catalog publication

Updated 8 December 2026. All application, download and update URLs point to
https://github.com/alan7383/KittyTuneDesktop or its official website.

| Platform | Actual result | Remaining work |
| --- | --- | --- |
| WinGet | [PR #500128](https://github.com/microsoft/winget-pkgs/pull/500128) is open in Microsoft's repository. It adds exactly the three 2.0.0 manifests. | The contributor posted CLA acceptance; the CLA and all Microsoft validations passed (Validation-Completed and Azure-Pipeline-Passed). Moderator approval, merge and publication remain. This is not yet a live WinGet entry. |
| Scoop | [Public custom bucket](https://github.com/ilgiova237/scoop-kittytune), with bucket/kittytune.json at its root. | Public-bucket installation, GUI launch and removal passed: [run](https://github.com/ilgiova237/scoop-kittytune/actions/runs/48080473997). |
| Homebrew | [Public custom tap](https://github.com/ilgiova237/homebrew-kittytune), with Casks/kittytune.rb at its root. | Fresh public-tap checks: [run](https://github.com/ilgiova237/homebrew-kittytune/actions/runs/48080428259). Public-tap style, audit, livecheck, installation and removal passed on both native Apple Silicon and Intel runners. |
| AppImageHub | [Existing live entry](https://appimage.github.io/KittyTuneDesktop/) points to Alan. | None for the listing. Existing [PR #11241](https://github.com/AppImage/appimage.github.io/pull/11241) was merged on 7 November. No duplicate named KittyTune is needed. |

Scoop and Homebrew are custom community catalogs. This does not claim inclusion
in Scoop Extras or Homebrew's main Cask catalog, whose popularity criteria the
project currently does not meet. The catalog repositories contain recipes and
maintenance tools; they do not host application binaries or replace Alan's repo.
The KittyTuneDesktop development fork remains for development and tests.

## Install now from the published custom catalogs

PowerShell:

```powershell
scoop bucket add kittytune https://github.com/ilgiova237/scoop-kittytune
scoop install kittytune/kittytune
```

macOS:

```sh
brew install --cask ilgiova237/kittytune/kittytune
```

Quit KittyTune before updating through its package manager. Normal uninstall
preserves app data. The published 2.0.0 app does not yet include the prepared
package-ownership integration, so use the package manager for updates.

## Active maintenance without GPT

Both custom catalogs have an enabled `.github/workflows/catalog.yml` on main,
scheduled daily at **07:23 UTC**, and supporting a manual Actions run.
The normal Python updater selects Alan's highest stable semantic release,
checks official uploaded asset metadata, file size and SHA-256, then inspects
the portable ZIP's version/x64 executable or both DMGs' identity/version and
minimum macOS. A changed identity/layout/checksum or increased minimum OS
stops the update. Only the recipe can be committed, with a non-forced push.
An already-current release makes no commit and downloads no binaries.

The workflows include write-guard tests, a real upstream-asset refresh in a
disposable fixture, and an idempotent second run. Those checks passed for both
catalogs. Public installation checks run on Windows and native Intel/Apple
Silicon Mac runners. Workflow `maintain` is intentionally skipped on a push:
scheduled/manual runs perform maintenance, preventing commit loops.

No GPT task, LLM API key, external publisher credential or development-fork
branch is used at runtime. GitHub's built-in token handles catalog commits.
WinGet's external review and contributor-license agreement remain separate;
this does not claim automatic external WinGet PR publication for future releases.

## WinGet validation and review

The contributor personally posted [CLA acceptance](https://github.com/microsoft/winget-pkgs/pull/500128#issuecomment-7520470626). The CLA check passed. All Microsoft catalog validations passed and the PR has `Validation-Completed` and `Azure-Pipeline-Passed`. The bot now asks for a community moderator's approval; the PR is still open and is not yet a live WinGet entry.

Native WinGet validation, local-manifest installation, exact MSI identity and
version, per-user scope (Windows Installer context 2), and WinGet uninstall
passed before submission: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48065143261).
The standard MSI fields use documented schema 1.10 for client compatibility.
The manifest explicitly sets ALLUSERS=2 MSIINSTALLPERUSER=1.

## Initial-publication helper

`../publish_catalogs.py` remains available for an initial-publication preview
and authenticated GitHub CLI submission. It is an ordinary Python program,
with eight guard checks, not a GPT automation. It skips an existing WinGet PR
and matching published recipes without rewriting evolved README files.
Do not open another WinGet PR or recreate the already-published catalogs.
`../open_prs.py` is a different helper for the prepared application-repository
PRs to Alan; this external work does not claim those app PRs were submitted.

## Remaining external platforms

| Platform | Actual result | Remaining work |
| --- | --- | --- |
| Pacstall | [PR #9727](https://github.com/pacstall/pacstall-programs/pull/9727), one commit / four files, with exact upstream 2.0.0 amd64 and arm64 assets. Local Git/pre-commit checks passed, including generated indexes. Native installation/removal previously passed on both architectures. | Catalog CI/review/merge. Do not duplicate the PR or call it live. |
| Chocolatey | [Windows package build](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48103819511) passed and produced artifact `kittytune-chocolatey-2.0.0`. It contains `kittytune.2.0.0.nupkg`, `SHA256SUMS` and `BUILD.txt`. The nupkg holds recipes only; its MSI URL is Alan's original release. | Publisher account and environment secret are configured. [Publication run 48170959420](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48170959420) passed both verify and publish jobs, submitting the package to Chocolatey moderation. Approval/public availability has not been confirmed. |
| Snap | Native builds and strict local installation/removal passed on both architectures. | Publisher access/name registration and target-desktop functionality tests. Keep `grade: devel`; do not publish to stable before verification. |
| AM / AppMan | Both managers' native lifecycle tests passed on both architectures. | AM requires a human to review the code line by line, author their own commit/PR description and respond to review. The agent has not claimed that human review or submitted for the user. |
| Nixpkgs | Native x86_64-linux and aarch64-linux derivation builds passed. | A responsible human must review/understand the contribution, provide required assistance attribution, write the external prose and handle review under Nixpkgs' policy. |
| AlternativeTo | Factual listing text is ready on `packaging/alternativeto`. The live site search found no KittyTune entry. | Account sign-in and actual listing submission/moderation. No votes, ratings or reviews are involved. |
| Flathub | Research and artifact audit only. | Flathub prohibits agent-authored/assisted manifests and agent submission/review interactions. A human must do that packaging and submission. No Flatpak manifest or PR has been created. |
| AppStream | Validated integration metadata. | Alan must merge/integrate it in the application release. This is not a separate store. |

The Chocolatey nupkg SHA-256 is
`eba542c0917153f57a82fec6a75a8532588e5c65b2df87aea1b656e2486721ac`.
Its package lifecycle (install, 1.9-to-2.0 upgrade, removal and data preservation)
already passed in [run 47850559993](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/47850559993).
The package build above does not upload to Chocolatey and needs no publisher secret.
Artifact retention is 30 days; rerun the workflow to rebuild the upload package.

Policies: [Pacstall](https://github.com/pacstall/pacstall-programs/blob/master/CONTRIBUTING.md),
[AM](https://github.com/ivan-hc/AM/blob/main/CONTRIBUTING.md),
[Nixpkgs](https://github.com/NixOS/nixpkgs/blob/master/CONTRIBUTING.md#automationai-policy),
[Flathub](https://docs.flathub.org/docs/for-app-authors/requirements#generative-ai-policy).

Chocolatey now has a [tested explicit publication workflow](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48110233980) on this fork's default branch. The verification job passed and publication intentionally skipped. Its `chocolatey-publish` environment allows only the `master` branch. See [the one-time secure setup](chocolatey/README.md). No API key has been read or stored in source files.

The development fork was renamed to `ilgiova237/KittyTuneDesktop237`; its repository ID remains `1448325061`. Publisher checks use that ID and resolve downloads from the current `GITHUB_REPOSITORY`. Verification passed after the rename in [run 48175130514](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48175130514), with publication intentionally skipped. Alan's original repository and application download URLs are unchanged.

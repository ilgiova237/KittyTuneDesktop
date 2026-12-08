# External catalog publication

Updated 8 December 2026. All application, download and update URLs point to
https://github.com/alan7383/KittyTuneDesktop or its official website.

| Platform | Actual result | Remaining work |
| --- | --- | --- |
| WinGet | [PR #500128](https://github.com/microsoft/winget-pkgs/pull/500128) is open in Microsoft's repository. It adds exactly the three 2.0.0 manifests. | Microsoft's bot requires personal CLA acceptance, then catalog validation/review and publication. This is not yet a live WinGet entry. |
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

## WinGet's personal agreement step

Microsoft posted its agreement and exact acceptance instructions in
[this bot comment](https://github.com/microsoft/winget-pkgs/pull/500128#issuecomment-7519688597).
The contributor must read it and choose the correct personal/employer option.
No acceptance has been posted on the contributor's behalf. This is a real
required step, not a timed publishing queue. After acceptance, Microsoft still
needs to validate and merge the catalog change.

Native WinGet validation, local-manifest installation, exact MSI identity and
version, per-user scope (Windows Installer context 2), and WinGet uninstall
passed before submission: [run](https://github.com/ilgiova237/KittyTuneDesktop/actions/runs/48065143261).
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

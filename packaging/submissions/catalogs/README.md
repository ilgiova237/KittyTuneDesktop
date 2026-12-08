# External catalog publication

Checked 8 December 2026. Package version: 2.0.0.
All application, asset and update URLs point to Alan's original repository:
https://github.com/alan7383/KittyTuneDesktop.

| Platform | Verified status | Publication route |
| --- | --- | --- |
| AppImageHub | Already live, pointing to Alan | https://appimage.github.io/KittyTuneDesktop/. Existing catalog PR https://github.com/AppImage/appimage.github.io/pull/11241 was merged on 7 November. Do not submit a duplicate named KittyTune. |
| WinGet | Native WinGet validate/install/per-user scope/uninstall passed: [run](https://github.com/ilgiova237/KittyTuneDesktop/actions/runs/48065143261). Direct MSI upgrade/launch/data-preservation testing also passed. | One draft PR in microsoft/winget-pkgs containing only the 2.0.0 directory. The contributor personally handles any Microsoft CLA request; the program does not sign it. |
| Scoop | Real installation/upgrade/launch/removal passed | Publish a dedicated ilgiova237/scoop-kittytune bucket, with bucket/kittytune.json at its root. Scoop Extras' package-request criteria require greater popularity than the current 33 stars/7 forks. Do not falsely tick that requirement. |
| Homebrew | Intel and native Apple Silicon checks passed | Publish a dedicated ilgiova237/homebrew-kittytune tap, with Casks/kittytune.rb at its root. Homebrew Cask's main catalog currently rejects GitHub projects below its notability threshold. |

The two dedicated repositories contain package definitions only. They are not
application forks and do not host or substitute the application binaries.
They are community catalogs, not official Alan-owned feeds. The existing
KittyTuneDesktop fork remains the development/test repository.

## Preview and publish

Use the fresh checkout described in ../README.md. Install the GitHub CLI and
authenticate as ilgiova237, then run in PowerShell:

```powershell
py -3 packaging/submissions/publish_catalogs.py
gh auth login
py -3 packaging/submissions/publish_catalogs.py --submit
```

This ordinary Python program makes GitHub API calls through your authorized
GitHub CLI session. It does not use GPT, another LLM, or a scheduled chat task.
Preview creates nothing and does not require authentication. `--only winget`,
`--only scoop homebrew`, or `--only appimagehub` limits its scope.

Publication verifies the highest stable upstream release is still 2.0.0 and
compares the four relevant asset digests to the prepared definitions. It stops
if the release changed. It creates the two public dedicated repositories and
their real root-level package definitions, plus a WinGet fork and draft PR.
It uses one meaningful package commit per destination, does not force-update
branches, does not overwrite differing pre-existing catalog files, and checks
for existing WinGet PRs before opening another. It never submits AppImageHub
again. Re-running after a partial failure skips matching published catalogs;
inspect any differing or incompletely initialized repository before retrying.

Creating the WinGet PR is not catalog publication: Microsoft must validate and
merge it, and its source must refresh. Review the draft, resolve any feedback,
handle the CLA personally if requested, then mark the PR ready.

## Install after the custom catalogs are actually published

```powershell
scoop bucket add kittytune https://github.com/ilgiova237/scoop-kittytune
scoop install kittytune
```

On macOS:

```sh
brew install --cask ilgiova237/kittytune/kittytune
```

These commands depend on repositories that are not created merely by this
handoff. Neither feed is claimed live until publication succeeds and its files
are checked. The program does not add a schedule to these new catalogs: Scoop's
checkver/autoupdate and Homebrew's livecheck are included, but those definitions
alone do not commit future releases. The separate release-tools PR prepares
future definition updates in Alan's repository after merge; external catalog
propagation still needs to be connected after publication.

## Access blocker observed during preparation

The connected integration can write the development fork but has no repository
creation/forking operation and cannot create upstream PRs with its current
permissions. The GitHub CLI has no authenticated account, and the cloud browser
redirects the fork action to sign-in. No WinGet PR or custom catalog has been
created through this session. This is not a review queue or a timed wait.

## Contribution policies checked

- https://github.com/microsoft/winget-pkgs/blob/master/AGENTS.md
- https://github.com/microsoft/winget-pkgs/blob/master/.github/copilot-instructions.md
- https://github.com/microsoft/winget-pkgs/blob/master/.github/PULL_REQUEST_TEMPLATE.md
- https://github.com/ScoopInstaller/.github/blob/main/.github/CONTRIBUTING.md
- https://github.com/ScoopInstaller/Extras/blob/master/.github/ISSUE_TEMPLATE/package-request.yml
- https://github.com/Homebrew/homebrew-cask/blob/main/AGENTS.md
- https://github.com/AppImage/appimage.github.io/blob/master/README.md

The native WinGet test uses the documented 1.10 schema for its standard MSI
fields. It verifies MSI context 2 through the Windows Installer API and the
manifest explicitly passes ALLUSERS=2 MSIINSTALLPERUSER=1. The publication
helper passed seven guard tests and was checked against live upstream release
metadata and all four relevant asset digests. Actual external writes remain
blocked by authentication and have not been claimed tested or published.

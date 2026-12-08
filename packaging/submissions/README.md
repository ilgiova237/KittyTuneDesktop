# KittyTune Desktop submission handoff

Preparation snapshot: 8 December 2026, for upstream release **v2.0.0**.
The original application is **https://github.com/alan7383/KittyTuneDesktop**.
The `ilgiova237` fork holds development branches and disposable test runs.
Package downloads, update metadata and project links use Alan's upstream
repository or official website. AppImageHub's upstream listing and the custom Scoop/Homebrew catalogs are live.
WinGet catalog PR #500128 passed the CLA and all Microsoft validations and awaits moderator approval/merge/publication. Pacstall catalog PR #9727 is also open.

This directory contains 15 application-repository PR descriptions, branch links,
a machine-readable index and an optional GitHub CLI submission helper. They are
for PRs **to Alan's application repository**, not automated external catalog PRs.
External platforms have separate review, account and contribution requirements.

For the external catalog work, see [live publication status and commands](catalogs/README.md).
WinGet PR https://github.com/microsoft/winget-pkgs/pull/500128 is open with Validation-Completed and Azure-Pipeline-Passed. Pacstall PR https://github.com/pacstall/pacstall-programs/pull/9727 is open.
The custom Scoop bucket and Homebrew tap are published under ilgiova237, with
all app sources/downloads pointing to Alan. They include an active daily Python
maintenance workflow with no GPT runtime. Do not create duplicate submissions.
`publish_catalogs.py` remains an initial-publication helper and safely skips
matching existing recipes and an existing WinGet PR; eight guard checks pass.

## When back at your PC

Use a new checkout so your existing local project is untouched:

```bash
git clone --branch packaging/submission-guide https://github.com/ilgiova237/KittyTuneDesktop237.git kittytune-submissions
cd kittytune-submissions
python3 packaging/submissions/open_prs.py
```

The default is a preview and creates nothing. Review the files in
`pr-descriptions/`, then use your authorized GitHub CLI session:

```bash
gh auth status
python3 packaging/submissions/open_prs.py --submit --only scoop chocolatey pacstall
```

Omit `--only` to open all 15 application PRs as drafts. The helper requires the
`ilgiova237` account, skips any branch that already has an open or closed PR,
and reads exact multiline descriptions from files. It does not merge PRs, push
commits, create external catalog PRs or publish packages. Pending/research items
are explicitly described as such; opening a draft does not mark checks passed.
You can also use the comparison links in `prs.json` and paste the corresponding
PR description manually in GitHub's UI.

The connected integration still returns HTTP 403 for upstream PR creation.
Browser authentication resolved external publication: WinGet PR #500128 is now
open. The 15 application-repository PRs in this handoff remain separate and
are not claimed submitted to Alan by this external publication work.

## Verified automated checks and release follow-up

| Check | Evidence / remaining work |
| --- | --- |
| Scoop | Real 1.9-to-2.0 installation, upgrade, launch, removal and data preservation passed: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/47783266118) |
| Chocolatey | Real install/upgrade/uninstall, exact MSI registration and data preservation passed: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/47850559993) |
| Pacstall | Actual native installation and removal passed on both architectures: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/47783894017) |
| Nixpkgs | Full native x86_64-linux and aarch64-linux derivation builds passed: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/47780216145) |
| AM / AppMan | Both managers' install/update/removal, path handling and data preservation passed on both architectures: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/47783850107) |
| Snap | Native builds and strict local installation/removal passed on both architectures: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/47784013077). Desktop launch, audio and confinement behavior still require a target-desktop check before stable publication. |
| Homebrew | Style, online audit, livecheck, installation and removal passed on [Intel](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48038399337/job/147381002868) and [native Apple Silicon](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48043201909). The Apple Silicon run also passed the official DMG install/upgrade/launch/removal and data-preservation lifecycle. Normal workflows now use the verified `xcode-27` arm64 runner and preserve normal tap trust, quarantine and Gatekeeper behavior. |
| Direct Windows MSI lifecycle | Passed on native `windows-2022`: verified downloads, both MSI identities, 1.9-to-2.0 installation/upgrade, both GUI launch probes, removal and user-data preservation: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48039122802/job/147383476550). Native PowerShell phases and isolated MSI output replaced the stalled monolithic Bash invocation. |
| Debian transition / macOS lifecycle | Rebuilt Linux transition candidate passed: [Linux job](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48039122802/job/147383477082). Native Apple Silicon DMG lifecycle passed: [Mac run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48043201909). Published 2.0 Debian bytes remain unchanged. |
| Managed updates | Sources compiled and seven ownership-policy tests passed on Windows, Ubuntu and macOS: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/47694614798). A future app release must include the behavior. |
| Package maintenance program | Ordinary Python + GitHub Actions, with no GPT runtime. 16 tests and the real eight-asset/eight-format integration passed, including an idempotent second run: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48053338617). It can create update PRs after Alan merges it and enables Actions PR creation; external catalog publishing remains separate. |
| WinGet | Native client checks passed: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48065143261). [Catalog PR #500128](https://github.com/microsoft/winget-pkgs/pull/500128) is open; The CLA and all Microsoft validations passed; moderator approval, merge and publication remain. |
| AppImageHub | Already live at https://appimage.github.io/KittyTuneDesktop/, with Alan as the upstream/download source. |
| AppStream | Metadata validated; this is integration metadata, not an independent store listing. |

A successful package build or ten-second launch probe does not establish audio,
SoundCloud/OAuth login, protected playback, MPRIS, notifications, microphone or
removable-media access. Check those on target desktops where applicable.
Do not label a platform fully done until the real catalog/store entry is live.

## Order of work after review

1. Review and open the application-repository PRs, resolving any conflicts with
   upstream's current code. Each branch remains separate for focused review.
2. Have the maintainer merge the application changes needed for release,
   including managed update ownership and the Debian package transition.
3. Ship a new maintainer release for installer fixes. Do not silently overwrite
   existing 2.0 assets. Refresh manifests against the actual new bytes and
   regenerate every affected architecture checksum with the release tool.
4. Complete pending platform/runtime checks, agree who maintains each external
   package, then submit to each platform using its current contribution process.
5. Record the external PR/package URL and review outcome. Only mark publication
   complete after users can actually install from that catalog or store.

All packaging sources and hashes currently target 2.0.0. The `/latest` GitHub
endpoint still points to the 1.9 bridge release; use the highest stable semantic
version from the release list when refreshing. Review any newer release that
appears after this snapshot instead of copying stale hashes.

## Program-based maintenance after merge

The release-tools PR now includes the real Python program, with no GPT runtime:

- [Updater source](https://github.com/ilgiova237/KittyTuneDesktop237/blob/packaging/release-tools/packaging/release-tools/auto_update.py)
- [Git/PR writer](https://github.com/ilgiova237/KittyTuneDesktop237/blob/packaging/release-tools/packaging/release-tools/publish_update.py)
- [Scheduled workflow](https://github.com/ilgiova237/KittyTuneDesktop237/blob/packaging/release-tools/.github/workflows/prepare-package-update.yml)
- [Setup and test documentation](https://github.com/ilgiova237/KittyTuneDesktop237/blob/packaging/release-tools/packaging/release-tools/README.md)

Once Alan merges the desired package definitions and the release-tools PR into
the default branch, a repository administrator enables **Settings > Actions >
General > Workflow permissions > Allow GitHub Actions to create and approve
pull requests**. The program creates drafts; it does not approve or merge them.
Run **Maintain package-manager definitions** manually with publication disabled
once to inspect its report. The daily 07:17 UTC schedule and stable-release
trigger can then create versioned update PRs using the built-in GitHub token.
No external catalog credentials or LLM service/API keys are needed for that.

The schedule is not active merely because the files exist on this fork feature
branch. Fork preparation runs are tests only. Source/download links continue to
point to Alan, and program publication is restricted to the original repository.

## External destinations and human steps

| Platform | Prepared files | Destination / remaining action |
| --- | --- | --- |
| WinGet | `packaging/winget/manifests/` on `packaging/winget` | Already submitted as [catalog PR #500128](https://github.com/microsoft/winget-pkgs/pull/500128). The CLA and all Microsoft validations passed. Moderator approval, merge and publication remain; do not duplicate it. |
| Scoop | `packaging/scoop/bucket/kittytune.json` on `packaging/scoop` | Published in [ilgiova237/scoop-kittytune](https://github.com/ilgiova237/scoop-kittytune), with the correct root-level bucket directory and active Python maintenance. Public-bucket install/launch/removal passed. |
| Chocolatey | `packaging/chocolatey/` on `packaging/chocolatey` | An uploadable 2.0.0 recipe-only nupkg was built with Chocolatey on Windows: [run](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48103819511). Publisher sign-in is complete and the package was submitted successfully in [run 48170959420](https://github.com/ilgiova237/KittyTuneDesktop237/actions/runs/48170959420). Community Repository moderation/public availability remains unconfirmed. |
| Homebrew | `packaging/homebrew/Casks/kittytune.rb` on `packaging/homebrew` | Published in [ilgiova237/homebrew-kittytune](https://github.com/ilgiova237/homebrew-kittytune), with root-level Casks and active Python maintenance. Fresh public-tap style/audit/livecheck/install/removal passed on both native Intel and Apple Silicon runners; see the linked live status. |
| Pacstall | `packaging/pacstall/kittytune-deb.pacscript` on `packaging/pacstall` | Submitted as [catalog PR #9727](https://github.com/pacstall/pacstall-programs/pull/9727), with the pacscript, generated .SRCINFO, packagelist and srclist. Local Git/pre-commit checks passed and both official deb hashes were checked again. Catalog checks/review/merge remain. |
| AppImageHub | Existing `data/KittyTuneDesktop` in the external catalog | Already live at https://appimage.github.io/KittyTuneDesktop/, pointing to Alan. PR #11241 was merged on 7 November 2026. Do not submit a duplicate named KittyTune. |
| AM / AppMan | `packaging/am/programs/{x86_64,aarch64}/kittytune` on `packaging/am` | A human reviews the generated scripts and copies them into the matching [ivan-hc/AM](https://github.com/ivan-hc/AM) catalog paths and architecture app lists. AppMan uses that same catalog. Follow AM's human authorship and review rules for the external contribution. |
| Nixpkgs | `packaging/nixpkgs/pkgs/by-name/ki/kittytune-bin/package.nix` on `packaging/nixpkgs` | A responsible human reviews the derivation, adds agreed maintainer metadata, runs current [NixOS/nixpkgs](https://github.com/NixOS/nixpkgs) checks and submits with the required assistance attribution. Write external review communication according to its current policy. |
| Snap | `packaging/snap/` on `packaging/snap` | Alan or an agreed publisher registers/uses the Snap name and account, checks the desktop behavior and store metadata, then uploads an appropriately reviewed build. Current `grade: devel` permits development testing; stable/candidate publishing requires `grade: stable` after readiness review. Never grant classic confinement just to hide a strict-confinement failure. |
| AlternativeTo | `packaging/alternativeto/README.md` on `packaging/alternativeto` | Check for duplicates and publish the factual draft through an appropriate account. No reviews, ratings or votes are prepared. |
| Flathub | `packaging/flatpak-readiness/` on `packaging/flatpak-readiness` | Research only. A human must author/review the actual packaging and handle submission in line with [Flathub requirements](https://docs.flathub.org/docs/for-app-authors/requirements). This handoff contains no Flathub manifest, external submission text or automation. |
| AppStream | `packaging/appstream/` on `packaging/appstream` | Merge and integrate metadata into the application's Linux artifacts. AppStream is metadata, not an independent store account. |

The linked Scoop/Homebrew catalogs, WinGet PR and Pacstall PR are actual external results.
Other external catalog descriptions above remain routing instructions, not completed
submissions. Do not name yourself or Alan as an external package maintainer
without agreement to maintain it. Follow the specific catalog's current human
review/disclosure requirements; the application PR descriptions in this folder
are not replacements for external contribution text where human authorship is
required.

Useful references:

- [Snap publishing](https://ubuntu.com/docs/snapcraft/latest/how-to/publishing/publish-a-snap/)
- [Snap project grade](https://ubuntu.com/docs/snapcraft/latest/reference/snapcraft-yaml/)
- [Nixpkgs contribution policy](https://github.com/NixOS/nixpkgs/blob/master/CONTRIBUTING.md)
- [AM contribution policy](https://github.com/ivan-hc/AM/blob/main/CONTRIBUTING.md)
- [Flathub requirements](https://docs.flathub.org/docs/for-app-authors/requirements)

# Flatpak / Flathub readiness

This branch contains research and an artifact audit, not a Flatpak manifest or a
Flathub submission. Flathub's current requirements prohibit AI-written manifests
and agent-submitted PRs. A human maintainer must author and handle any submission
under that policy. Generated AppStream or application changes also require the
disclosure and review described in those requirements.

Reference: https://docs.flathub.org/docs/for-app-authors/requirements

## Findings from the current source and 2.0.0 artifacts

| Area | Finding | Work before a functional submission |
| --- | --- | --- |
| App identity | The project owns `alan7383/KittyTuneDesktop`; native launchers use `kittytune` | A repository-based ID is `io.github.alan7383.KittyTuneDesktop`; align the exported desktop ID, icon, window identity and D-Bus permissions together |
| Release selection | `/latest` remains on the 1.9 bridge | Select the intended stable version explicitly; pin source URLs and hashes |
| Binary layout | The 2.0 deb installs at `/opt/KittyTune`; the Arch archive uses `/opt/kitty-tune` | Inspect the chosen artifact instead of assuming the layouts match |
| Persistence | AppDirs uses APPDATA/LOCALAPPDATA or `user.home/.config` and `.cache` | Honor sandbox XDG_CONFIG_HOME/XDG_CACHE_HOME or use narrowly scoped persistence; test migration and data preservation |
| Updater | The standalone updater launches host package tools | Include the managed-updates change in the application release and test manual, automatic and stale-install paths |
| Audio/graphics | The executable loads native libraries beside itself | Audit every ELF library and choose a supported runtime; verify graphics and actual audio playback |
| Local files | Native file pickers are implemented through FileKit/desktop portals | Verify portal-selected files and downloads; do not assume broad home-directory access is required |
| OAuth/URLs | `sc:` and `kittytune:` return schemes are registered | Verify browser launch and protocol return to the correct sandboxed application |
| Media controls | The existing MPRIS name differs from a repository-based app ID | Review the needed bus name and test play, pause, next and metadata through the sandbox |
| Desktop features | Tray, Discord IPC, background companion and downloaded helpers use native integration | Test each feature and document limitations; do not request blanket host access as a substitute |
| App metadata | A separate branch supplies AppStream text/screenshots | Human-review metadata and content rating, then align it with the chosen Flatpak identity |
| Runtime tests | No Flatpak runtime build has been performed here | Run clean install, offline launch, account login, playback, update, removal and persistence tests on a real Flatpak host |

## Artifact audit

The adjacent tool collects architecture, needed shared libraries and RPATH/RUNPATH
for ELF files under an extracted installation without executing application code:

```bash
python packaging/flatpak-readiness/audit-elf.py /path/to/extracted/opt/KittyTune
```

It needs Python 3 and binutils (`readelf`). Its output is evidence for runtime
selection, not proof of sandbox compatibility. A successful ELF audit does not
establish that dynamically loaded libraries, services or GPU drivers are present.
Do not submit an untested manifest or describe this branch as Flathub support.

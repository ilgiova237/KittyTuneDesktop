# Package-managed updates

KittyTune must not replace a package-managed installation with a standalone
MSI/deb/rpm. This change guards download, install, local-install testing and
restart entry points, including a stale installer from an earlier session.
Automatic update checks stay quiet; manual checks display the manager's update
instructions. No package-manager command is executed by the application.

Detection accepts only known manager names in `KITTYTUNE_PACKAGE_MANAGER` or
a packaging-owned `kittytune-package-manager` file adjacent to the executable.
Markers are limited to 64 bytes. Flatpak uses this application's FLATPAK_ID;
Snap needs both the expected SNAP_NAME and an executable within SNAP. Nix store
and Scoop application paths are recognized directly. Existing NixOS and AUR
behavior remains available for installations without a new manager declaration.

Values: flatpak, snap, nix, scoop, chocolatey, winget, homebrew, pacstall, am.
Packagers can set the environment in their wrapper, or create the marker after
installing the app and remove it when uninstalling. Do not modify signed Mac
bundles to add a marker. A manager with no reliable ownership signal continues
to use the existing behavior; mere presence of WinGet, Chocolatey or Homebrew is
not evidence that it owns this particular installation. MSI managers share an
installer and cannot be distinguished safely by the executable path alone.

Validation: `./gradlew headlessTest --tests '*ManagedInstallationTest' -PdesktopOnly=true`.
The focused policy tests cover explicit declarations, unknown tokens, ordinary
MSI installations, both Scoop layouts, Nix paths and sandbox identity boundaries.
Full application/Compose and native-image builds still require normal CI.

Local verification: all seven policy tests passed against the actual policy
source with Kotlin 2.2.20/JUnit 4 on Java 21. The full Gradle build did not start
because its wrapper distribution could not be fetched in this environment.
This isolated run does not compile UpdateManager or the Compose UI.

The `Managed updater compile and policy tests` workflow runs on clean Windows,
Ubuntu and macOS runners after changes to the dedicated source branch, or by
manual dispatch. ManagedInstallationTest is explicitly included in the project's
headless test allowlist. This compiles the application's Kotlin/Java sources
and runs the policy tests; native C++ recompilation is excluded because these
regressions do not load those libraries. It is not a native-image package build,
GUI test or audio test. Inspect the hosted result before declaring compilation
successful; a queued workflow is not evidence that these checks have passed.

Hosted verification completed successfully on Windows, Ubuntu and macOS:
https://github.com/ilgiova237/KittyTuneDesktop/actions/runs/47694614798
All three jobs compiled the application/test sources and ran the managed-owner
policy tests. Native C++ recompilation, native-image packaging, GUI behavior
and audio were outside this focused check.

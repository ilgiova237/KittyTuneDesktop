# AppImageHub catalog

`data/KittyTune` is the submission payload for
[AppImage/appimage.github.io](https://github.com/AppImage/appimage.github.io),
the AppImageHub catalog. It points to the upstream repository so the catalog
can discover future releases automatically instead of pinning one AppImage.
This catalog helps discovery; it is not an additional binary distribution.

## Submit

Copy **only** `data/KittyTune` into `data/KittyTune` in a fork of the catalog
repository and open a PR there. Do not copy this README or the parent packaging
directory: the catalog requires a single data-file change per application.
Check for an existing listing first to avoid a duplicate submission.

Its CI downloads the latest suitable x86_64 AppImage, checks metadata and
runtime compatibility, and takes a screenshot. Review that screenshot and
resolve reported problems before requesting merge. An upstream PR containing
this payload does not itself create an AppImageHub listing.

## Verification and maintenance

The submission file contains exactly one repository URL with a trailing
newline, as required by the catalog. Release `v1.9.0` includes one suitable
x86_64 AppImage and a separate aarch64 build, with no ambiguous x86_64 variants.
The catalog intentionally selects x86_64; this entry does not imply catalog
validation of arm64. GUI launch, catalog CI and its screenshot are pending.

As long as releases remain in this repository, no per-version update of this
file is needed. If the project moves, update the URL and explain the ownership
change in the catalog PR. Keep the application name consistent with the desktop
entry inside the AppImage.

Reference: [catalog submission rules](https://github.com/AppImage/appimage.github.io#how-to-submit-appimages-to-the-catalog).

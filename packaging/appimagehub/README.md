# AppImageHub: existing live listing

KittyTune is already published at https://appimage.github.io/KittyTuneDesktop/.
This was checked on 8 December 2026. Catalog PR
https://github.com/AppImage/appimage.github.io/pull/11241 was merged on
7 November 2026 after its screenshot test passed.

The catalog's existing `data/KittyTuneDesktop` contains exactly:

```text
https://github.com/alan7383/KittyTuneDesktop
```

Both the project's link and download link use Alan's original repository.
The application's development fork is not a download source.

Do not submit a second entry named `KittyTune`; the existing catalog name is
`KittyTuneDesktop`. The old duplicate submission payload has been removed from
this packaging directory. No external catalog PR is needed to make the app
listed, and this documentation does not claim the old test validated every
feature or the current 2.0.0 runtime.

The repository URL remains stable across releases, so the entry itself does
not require a version-bump PR. AppStream metadata and AppImage improvements
belong in upstream builds. Follow the catalog's documented retest process only
when a new runtime test is actually needed; do not generate duplicate entries
or unrelated review comments.

Reference: https://github.com/AppImage/appimage.github.io#how-to-submit-appimages-to-the-catalog.

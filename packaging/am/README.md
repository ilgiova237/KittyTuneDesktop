# AM / AppMan catalog candidates

The self-contained scripts under `programs/x86_64/kittytune` and
`programs/aarch64/kittytune` embed the same Python 3 installer. Run
`python packaging/am/generate.py` after changing `installer.py`; do not edit the
embedded copies directly. Both scripts pass shell syntax checks, and fixture
tests cover stable-release/architecture selection, bad metadata and preservation
of the previous executable after failed verification or interrupted downloads.

The helper selects the highest stable version from the latest 100 releases,
verifies the asset URL, published SHA-256 and size, and atomically replaces the
AppImage. It creates AM's `version`, `AM-updater`, `remove` and desktop files and
a wrapper declaring `KITTYTUNE_PACKAGE_MANAGER=am`. Settings and music outside
the installation directory are preserved on removal. An AppImage remains subject
to the host's runtime/library requirements; this does not make it universal.

Python 3 is required for installation and updates. Standard installation uses
`/opt/kittytune` and `/usr/local`; AppMan rewrites catalog scripts for per-user
installation. **Actual AM and AppMan installation/removal tests are still required**
to validate those transformations and file ownership. Do not claim AppMan
compatibility from the helper's fixture tests alone.

On disposable target hosts with the respective manager installed:

```bash
am -i ./packaging/am/programs/x86_64/kittytune
am -u kittytune
am -r kittytune
```

Repeat with AppMan and on aarch64. The wrapper's updater declaration requires a
future application release containing the separate managed-updates change;
2.0.0 does not understand that new variable yet.

For submission, a human must review every generated line, test both managers,
copy the two payloads into AM's matching `programs/` directories and add the
application to the architecture app lists using AM's current contribution flow.
Do not add yourself to a catalog as maintainer without agreeing to maintain it.
AM asks contributors to write their own external commit/PR descriptions and
handle review themselves. No AM submission or catalog-list mutation is made here.

The icon comes from upstream's fixed 2.0.0 tag with a pinned checksum. No binary,
icon image or generated credentials are committed. The install/update helper
downloads from upstream rather than redistributing binaries from this fork.

References: https://github.com/ivan-hc/AM/blob/main/CONTRIBUTING.md
and https://github.com/ivan-hc/AppMan

A local helper-level lifecycle check staged the actual verified 2.0.0 x86_64
AppImage without launching it, validated the generated desktop file, parsed the
updater shell, and removed only the test installation while preserving an
unrelated music sentinel. This does not exercise AM/AppMan itself or its path
rewriting.

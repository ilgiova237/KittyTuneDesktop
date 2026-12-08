Add a read-only release refresh tool that selects the highest stable version, verifies asset bytes and installer identity, and prepares reviewable package metadata changes.

Validation and publication scope: Five focused tests pass, including atomic failure behavior, stable-version selection, source validation and normalization of the Chocolatey MSI uninstall arguments. The tool prepares changes; it does not publish catalogs. Coordinate merging with the packaging branches it refreshes.

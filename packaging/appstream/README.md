# AppStream metadata

This metadata describes KittyTune to Linux software catalogs. It is installed
into the Arch staging root by the release workflow and inherited by the
AppImage built from that root. It does not publish an application to a store.

The component has a repository-based ID and launches `kittytune.desktop`, matching
the existing launcher/window identity. Keep that identity unchanged for native
packages. A future Flatpak maintainer must align the Flatpak app ID, exported
desktop file, icon, window identity and D-Bus names together before submission.

The metadata text is CC0-1.0; the application remains GPL-3.0-only. Screenshot
URLs refer to upstream's 2.0.0 tag rather than moving files on master. No OARS
rating, verification claim or unsupported hardware requirement is invented.
The project maintainer should supply and review those fields where a catalog
requires them. Third-party screenshot contents retain their respective rights.

```bash
appstreamcli validate --no-net packaging/appstream/io.github.alan7383.KittyTuneDesktop.metainfo.xml
stage=$(mktemp -d)
bash packaging/appstream/install.sh "$stage"
appstreamcli validate --no-net "$stage/usr/share/metainfo/io.github.alan7383.KittyTuneDesktop.metainfo.xml"
```

Metadata is not yet embedded in the separate Nucleus-generated deb/rpm packages.
Their staging integration needs a supported Nucleus packaging hook rather than
silently changing the packages after they have been built or signed. Catalog
acceptance, screenshots and launch behavior still need platform review.

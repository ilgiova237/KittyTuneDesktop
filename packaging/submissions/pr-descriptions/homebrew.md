Add an architecture-aware Homebrew cask using the official Intel and Apple Silicon DMGs and stable release discovery. Preserve normal quarantine and Gatekeeper behavior.

Validation and publication scope: Both DMG checksums and bundle metadata were inspected. The new Homebrew matrix uses explicit macos-26 and macos-15-intel runners; Intel style, audit, livecheck and installation passed; the Apple Silicon job must also pass before this is described as fully tested: https://github.com/ilgiova237/KittyTuneDesktop/actions/runs/48038399337 .

The Apple Silicon fixture now explicitly trusts only the local test cask before audit/livecheck, supporting Homebrew 6 without disabling tap trust or quarantine.

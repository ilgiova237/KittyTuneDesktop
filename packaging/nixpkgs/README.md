# Nixpkgs package candidate

The existing project flake remains available. This separate candidate is laid
out for a Nixpkgs by-name submission as `kittytune-bin`, using the official 2.0.0
AppImage with independent, verified hashes for x86_64 and aarch64.

It uses Nixpkgs' AppImage FHS wrapper instead of importing this repository's
flake or allowing every unresolved ELF dependency to be ignored. The package
records GPL-3.0-only and binary-native provenance. Its wrapper declares Nix
ownership for the separate managed-updates change; that source change must be
released before the 2.0 binary understands the new environment variable.

With Nix and a current Nixpkgs checkout/channel:

```bash
nix-build -E 'with import <nixpkgs> {}; callPackage ./packaging/nixpkgs/pkgs/by-name/ki/kittytune-bin/package.nix {}'
./result/bin/kittytune
```

In a Nixpkgs checkout, copy the candidate directory to
`pkgs/by-name/ki/kittytune-bin/`, then run:

```bash
nix-build -A kittytune-bin
nix-shell -p nixfmt --run 'nixfmt pkgs/by-name/ki/kittytune-bin/package.nix'
```

Run actual GUI, audio, local file, OAuth return, MPRIS, update and removal tests
on both Linux architectures. Hash and metadata checks alone do not prove that
the FHS wrapper supplies every dynamically loaded library or desktop service.
Do not call this accepted or available in Nixpkgs until the catalog PR is merged.
A human maintainer must search for existing packages/PRs, agree to maintain the
package, review all source lines and complete the required Nixpkgs checks.

Nixpkgs' current automation policy requires a responsible human reviewer and
transparent disclosure of non-trivial generated contributions. When preparing
an external contribution, retain the required Assisted-by attribution and write
an accurate description of the human review and testing. Do not remove it to
conceal assisted authorship. No external Nixpkgs PR is opened by this branch.

References:
- https://github.com/NixOS/nixpkgs/blob/master/CONTRIBUTING.md#automationai-policy
- https://nixos.org/manual/nixpkgs/stable/

Local verification: Nix parsed the expression, evaluated it against the current
nixos-unstable checkout, fetched and extracted the real 2.0.0 x86_64 AppImage,
and completed the full package/FHS-wrapper build. The generated launcher and
desktop/icon installation passed the derivation. Aarch64 build and actual
GUI/audio/desktop-integration tests remain pending.

The `Nixpkgs candidate native architecture builds` workflow now builds on both
native x86_64 and ARM64 Ubuntu runners, using the Nixpkgs revision in the project
lock file. It checks the resulting executable wrapper, desktop file and icon.
These are full derivation builds, not emulated ARM syntax checks. Read the actual
run results before marking ARM support verified; GUI/audio checks remain separate.

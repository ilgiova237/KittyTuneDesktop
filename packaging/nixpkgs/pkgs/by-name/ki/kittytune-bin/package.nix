{
  lib,
  stdenv,
  fetchurl,
  appimageTools,
}:
let
  pname = "kittytune-bin";
  version = "2.0.0";
  sources = {
    x86_64-linux = {
      arch = "x86_64";
      hash = "sha256-f82MY94xXKFlhe0dn5TUo1J9CVk5I05lJBXJonzuEtY=";
    };
    aarch64-linux = {
      arch = "aarch64";
      hash = "sha256-lRnjEjQQoTEigSJWAKVRLXPgyZXl6Yw17SINzUNqC6w=";
    };
  };
  source = sources.${stdenv.hostPlatform.system} or (throw "Unsupported KittyTune system");
  src = fetchurl {
    url = "https://github.com/alan7383/KittyTuneDesktop/releases/download/v${version}/KittyTune-${version}-${source.arch}.AppImage";
    inherit (source) hash;
  };
  contents = appimageTools.extract {
    inherit pname version src;
  };
in
appimageTools.wrapType2 {
  inherit pname version src;

  extraPkgs = pkgs: [
    pkgs.gtk3
    pkgs.alsa-plugins
    pkgs.libsecret
    pkgs.systemd
  ];
  profile = ''
    export KITTYTUNE_PACKAGE_MANAGER=nix
    export ORT_DISABLE_TELEMETRY=1
  '';

  extraInstallCommands = ''
    mv "$out/bin/${pname}" "$out/bin/kittytune"
    install -Dm644 "${contents}/kittytune.desktop" "$out/share/applications/kittytune.desktop"
    substituteInPlace "$out/share/applications/kittytune.desktop" \
      --replace-fail 'Exec=kitty-tune' 'Exec=kittytune'
    install -Dm644 "${contents}/kittytune.png" "$out/share/icons/hicolor/512x512/apps/kittytune.png"
  '';

  meta = {
    description = "Music player with SoundCloud synchronization and live lyrics";
    homepage = "https://github.com/alan7383/KittyTuneDesktop";
    changelog = "https://github.com/alan7383/KittyTuneDesktop/releases/tag/v${version}";
    license = lib.licenses.gpl3Only;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames sources;
    mainProgram = "kittytune";
  };
}

package com.alananasss.kittytune.data

import java.util.Locale

/** Guidance only: commands are displayed for the user and are never executed by the app. */
internal enum class ManagedInstallation(val displayName: String, val updateHint: String) {
    FLATPAK("Flatpak", "flatpak update io.github.alan7383.KittyTuneDesktop"),
    SNAP("Snap", "sudo snap refresh kittytune"),
    NIX("Nix", "Update KittyTune through your Nix configuration or profile."),
    SCOOP("Scoop", "scoop update kittytune"),
    CHOCOLATEY("Chocolatey", "choco upgrade kittytune"),
    WINGET("WinGet", "winget upgrade --exact --id KittyTune.KittyTune"),
    HOMEBREW("Homebrew", "brew upgrade --cask kittytune"),
    PACSTALL("Pacstall", "pacstall -Up kittytune-deb"),
    AM("AM / AppMan", "Update KittyTune with the AM or AppMan command you used to install it."),
}

/**
 * Do not infer MSI ownership from installed package-manager executables or a generic installation path.
 * Wrappers can opt in using KITTYTUNE_PACKAGE_MANAGER; unrecognized values are ignored.
 */
internal fun managedInstallation(
    environment: Map<String, String>,
    executablePath: String?,
    osName: String,
    marker: String? = null,
): ManagedInstallation? {
    fun declared(value: String?): ManagedInstallation? = ManagedInstallation.entries.firstOrNull {
        it.name.equals(value?.trim(), ignoreCase = true)
    }
    declared(environment["KITTYTUNE_PACKAGE_MANAGER"])?.let { return it }
    declared(marker)?.let { return it }
    val path = executablePath?.replace('\\', '/').orEmpty()
    val os = osName.lowercase(Locale.ROOT)
    if (os.contains("linux")) {
        if (environment["FLATPAK_ID"] == "io.github.alan7383.KittyTuneDesktop") return ManagedInstallation.FLATPAK
        val snap = environment["SNAP"]?.trimEnd('/').orEmpty()
        if (environment["SNAP_NAME"] == "kittytune" && snap.isNotEmpty() && path.startsWith("$snap/")) {
            return ManagedInstallation.SNAP
        }
        if (path.startsWith("/nix/store/")) return ManagedInstallation.NIX
    }
    if (os.startsWith("windows")) {
        val scoop = Regex("(?:^|/)scoop/apps/kittytune/[^/]+/KittyTune\\.exe$", RegexOption.IGNORE_CASE)
        if (scoop.containsMatchIn(path)) return ManagedInstallation.SCOOP
    }
    return null
}

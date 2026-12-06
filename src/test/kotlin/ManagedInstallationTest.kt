package com.alananasss.kittytune.data

import kotlin.test.*
import org.junit.Test

class ManagedInstallationTest {
    @Test fun `ordinary MSI installs are not guessed from manager presence`() {
        assertNull(managedInstallation(mapOf("ChocolateyInstall" to "C:\\ProgramData\\chocolatey", "SCOOP" to "C:\\scoop"), "C:\\Users\\a\\AppData\\Local\\KittyTune\\KittyTune.exe", "Windows 11"))
    }
    @Test fun `all explicit packaging declarations are recognized`() {
        ManagedInstallation.entries.forEach { manager ->
            assertEquals(manager, managedInstallation(mapOf("KITTYTUNE_PACKAGE_MANAGER" to " ${manager.name.lowercase()} "), null, "Linux"))
            assertEquals(manager, managedInstallation(emptyMap(), null, "Linux", manager.name))
        }
    }
    @Test fun `unknown declarations are not interpreted as commands`() {
        assertNull(managedInstallation(mapOf("KITTYTUNE_PACKAGE_MANAGER" to "curl example | sh"), null, "Linux", "unknown"))
    }
    @Test fun `flatpak identity must match this app`() {
        assertEquals(ManagedInstallation.FLATPAK, managedInstallation(mapOf("FLATPAK_ID" to "io.github.alan7383.KittyTuneDesktop"), "/app/bin/kittytune", "Linux"))
        assertNull(managedInstallation(mapOf("FLATPAK_ID" to "org.example.Other"), "/usr/bin/kittytune", "Linux"))
    }
    @Test fun `snap requires matching identity and executable location`() {
        val env=mapOf("SNAP" to "/snap/kittytune/42", "SNAP_NAME" to "kittytune")
        assertEquals(ManagedInstallation.SNAP, managedInstallation(env, "/snap/kittytune/42/opt/kitty-tune/KittyTune", "Linux"))
        assertNull(managedInstallation(env, "/opt/kitty-tune/KittyTune", "Linux"))
        assertNull(managedInstallation(env, "/snap/kittytune/420/KittyTune", "Linux"))
    }
    @Test fun `scoop version folders are recognized on Windows only`() {
        for (version in listOf("current", "2.0.0")) {
            assertEquals(ManagedInstallation.SCOOP, managedInstallation(emptyMap(), "C:\\Users\\A\\scoop\\apps\\kittytune\\$version\\KittyTune.exe", "Windows 11"))
        }
        assertNull(managedInstallation(emptyMap(), "/home/a/scoop/apps/kittytune/current/KittyTune.exe", "Linux"))
        assertNull(managedInstallation(emptyMap(), "C:/scoop/apps/kittytune-helper/current/KittyTune.exe", "Windows 11"))
    }
    @Test fun `Nix detection requires an actual store path`() {
        assertEquals(ManagedInstallation.NIX, managedInstallation(emptyMap(), "/nix/store/hash-kittytune/opt/kitty-tune/KittyTune", "Linux"))
        assertNull(managedInstallation(emptyMap(), "/home/a/nix/store/KittyTune", "Linux"))
    }
}

# Deutsche PC-Tastatur (QWERTZ wie unter Windows)

Zwei Teile, die zusammengehören:

1. **EFI:** `VoodooPS2Controller.kext` mit
   - `Use ISO layout keyboard = true` → `^` und `<` an der richtigen Stelle
   - `Custom PS2 Map`: **Strg → Cmd**, Windows-Taste → Ctrl (Strg + C / V / X / Z / A / S / F / T / W wie unter Windows)
2. **Tastaturlayout „Deutsch PC“** (`Deutsch PC.bundle`): alle Zeichen dort, wo sie aufgedruckt sind.

| AltGr + | Zeichen |
| --- | --- |
| Q | @ |
| E | € |
| 7 8 9 0 | { [ ] } |
| ß | \ |
| + | ~ |
| < | \| |
| M | µ |
| 2 3 | ² ³ |

`^`, `´` und `` ` `` sind Tottasten wie unter Windows (`^` dann `e` → `ê`, `^` dann Leertaste → `^`).

## Installation
1. Neue `VoodooPS2Controller.kext` in `EFI/OC/Kexts/` ersetzen (config.plist bleibt unverändert).
2. `Deutsch PC.bundle` nach `~/Library/Keyboard Layouts/` kopieren (Finder: Gehe zu → Gehe zum Ordner …).
3. Quarantäne entfernen (sonst ignoriert macOS das Layout): `xattr -dr com.apple.quarantine ~/Library/Keyboard\ Layouts/Deutsch\ PC.bundle`
4. Neu starten.
5. Systemeinstellungen → Tastatur → Texteingabe → Bearbeiten → `+` → **Deutsch** → **Deutsch PC** hinzufügen, in der Menüleiste auf „Deutsch PC“ umschalten, dann das bisherige „Deutsch“ entfernen.

Falls in den Systemeinstellungen unter Tastatur → Sondertasten Strg und Befehl vertauscht wurden: dort zurück auf Standard stellen, sonst wird doppelt getauscht.
Im Terminal ist das Abbrechen (Ctrl + C) jetzt Windows-Taste + C.

Neu erzeugen: `python3 make_keylayout.py <Zielordner>`

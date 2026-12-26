#!/usr/bin/env python3
"""Erzeugt das macOS-Tastaturlayout "Deutsch PC" (QWERTZ wie unter Windows) als .bundle.

Voraussetzung: VoodooPS2 mit "Use ISO layout keyboard" = true (in dieser EFI gesetzt),
dann liefert die ^-Taste den Mac-Keycode 10 und die <-Taste den Keycode 50.
Aufruf: python3 make_keylayout.py <Zielordner>
"""
import os
import sys
from xml.sax.saxutils import quoteattr

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
NAME = "Deutsch PC"
ID = "-21480"  # negative ID = eigenes Layout

# Mac-Keycode: (normal, Shift, AltGr/Option)   None = wie normal bzw. nichts
KEYS = {
    10: ("dead:circ", "°", None),          # ^ °  (links neben 1)
    18: ("1", "!", None),
    19: ("2", '"', "²"),
    20: ("3", "§", "³"),
    21: ("4", "$", None),
    23: ("5", "%", None),
    22: ("6", "&", None),
    26: ("7", "/", "{"),
    28: ("8", "(", "["),
    25: ("9", ")", "]"),
    29: ("0", "=", "}"),
    27: ("ß", "?", "\\"),
    24: ("dead:acute", "dead:grave", None),  # ´ `
    12: ("q", "Q", "@"),
    13: ("w", "W", None),
    14: ("e", "E", "€"),
    15: ("r", "R", None),
    17: ("t", "T", None),
    16: ("z", "Z", None),
    32: ("u", "U", None),
    34: ("i", "I", None),
    31: ("o", "O", None),
    35: ("p", "P", None),
    33: ("ü", "Ü", None),
    30: ("+", "*", "~"),
    0: ("a", "A", None),
    1: ("s", "S", None),
    2: ("d", "D", None),
    3: ("f", "F", None),
    5: ("g", "G", None),
    4: ("h", "H", None),
    38: ("j", "J", None),
    40: ("k", "K", None),
    37: ("l", "L", None),
    41: ("ö", "Ö", None),
    39: ("ä", "Ä", None),
    42: ("#", "'", None),
    50: ("<", ">", "|"),                    # < > |  (neben linkem Shift)
    6: ("y", "Y", None),
    7: ("x", "X", None),
    8: ("c", "C", None),
    9: ("v", "V", None),
    11: ("b", "B", None),
    45: ("n", "N", None),
    46: ("m", "M", "µ"),
    43: (",", ";", None),
    47: (".", ":", None),
    44: ("-", "_", None),
    49: (" ", " ", " "),
}

# Tasten ohne Zeichen-Unterschiede (Steuerzeichen), in allen Ebenen gleich
SPECIAL = {
    36: "\x0d", 48: "\x09", 51: "\x08", 53: "\x1b", 76: "\x03", 71: "\x1b",
    117: "\x7f", 115: "\x01", 119: "\x04", 116: "\x0b", 121: "\x0c", 114: "\x05",
    123: "\x1c", 124: "\x1d", 125: "\x1f", 126: "\x1e",
    122: "\x10", 120: "\x10", 99: "\x10", 118: "\x10", 96: "\x10", 97: "\x10",
    98: "\x10", 100: "\x10", 101: "\x10", 109: "\x10", 103: "\x10", 111: "\x10",
    105: "\x10", 107: "\x10", 113: "\x10", 106: "\x10",
    # Ziffernblock
    65: ",", 67: "*", 69: "+", 75: "/", 78: "-", 81: "=",
    82: "0", 83: "1", 84: "2", 85: "3", 86: "4", 87: "5", 88: "6", 89: "7", 91: "8", 92: "9",
}

DEAD = {
    "circ": ("^", {"a": "â", "e": "ê", "i": "î", "o": "ô", "u": "û",
                   "A": "Â", "E": "Ê", "I": "Î", "O": "Ô", "U": "Û", " ": "^"}),
    "acute": ("´", {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú", "y": "ý",
                    "A": "Á", "E": "É", "I": "Í", "O": "Ó", "U": "Ú", "Y": "Ý", " ": "´"}),
    "grave": ("`", {"a": "à", "e": "è", "i": "ì", "o": "ò", "u": "ù",
                    "A": "À", "E": "È", "I": "Ì", "O": "Ò", "U": "Ù", " ": "`"}),
}


def enc(s):
    """XML-Attributwert; Steuerzeichen als &#x..; schreiben."""
    out = []
    for ch in s:
        o = ord(ch)
        if o < 0x20 or o == 0x7F:
            out.append("&#x%04X;" % o)
        elif ch == "&":
            out.append("&amp;")
        elif ch == "<":
            out.append("&lt;")
        elif ch == ">":
            out.append("&gt;")
        elif ch == '"':
            out.append("&quot;")
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def layer_char(code, layer):
    """layer: base, shift, caps, alt, altshift, cmd, ctrl"""
    if code in SPECIAL:
        return SPECIAL[code]
    base, shift, alt = KEYS[code]
    if layer == "base" or layer == "cmd":
        return base
    if layer == "shift":
        return shift
    if layer == "caps":
        # Feststelltaste: nur Buchstaben groß, Ziffern/Zeichen bleiben
        return shift if (len(base) == 1 and base.isalpha()) else base
    if layer == "alt":
        return alt if alt else base
    if layer == "altshift":
        return alt if alt else shift
    if layer == "ctrl":
        if len(base) == 1 and "a" <= base <= "z":
            return chr(ord(base) - 96)
        return base
    raise ValueError(layer)


LAYERS = ["base", "shift", "caps", "alt", "altshift", "cmd", "ctrl"]

lines = []
w = lines.append
w('<?xml version="1.1" encoding="UTF-8"?>')
w('<!DOCTYPE keyboard SYSTEM "file://localhost/System/Library/DTDs/KeyboardLayout.dtd">')
w(f'<keyboard group="126" id="{ID}" name={quoteattr(NAME)} maxout="2">')
w('  <layouts>')
w('    <layout first="0" last="254" mapSet="ANSI" modifiers="mods"/>')
w('  </layouts>')
# Reihenfolge = Priorität: Command und Control zuerst
w('  <modifierMap id="mods" defaultIndex="0">')
w('    <keyMapSelect mapIndex="5"><modifier keys="command anyShift? anyOption? caps? anyControl?"/></keyMapSelect>')
w('    <keyMapSelect mapIndex="6"><modifier keys="anyControl anyShift? anyOption? caps?"/></keyMapSelect>')
w('    <keyMapSelect mapIndex="4"><modifier keys="anyShift anyOption caps?"/></keyMapSelect>')
w('    <keyMapSelect mapIndex="3"><modifier keys="anyOption caps?"/></keyMapSelect>')
w('    <keyMapSelect mapIndex="1"><modifier keys="anyShift caps?"/></keyMapSelect>')
w('    <keyMapSelect mapIndex="2"><modifier keys="caps"/></keyMapSelect>')
w('    <keyMapSelect mapIndex="0"><modifier keys=""/></keyMapSelect>')
w('  </modifierMap>')
w('  <keyMapSet id="ANSI">')
codes = sorted(set(KEYS) | set(SPECIAL))
for idx, layer in enumerate(LAYERS):
    w(f'    <keyMap index="{idx}">')
    for c in codes:
        ch = layer_char(c, layer)
        if ch.startswith("dead:"):
            w(f'      <key code="{c}" action="{ch[5:]}"/>')
        else:
            # Buchstaben, die als Basis für Akzente dienen, über eine Aktion ausgeben
            if layer not in ("cmd", "ctrl") and any(ch in m for _, m in DEAD.values()) and ch != " ":
                w(f'      <key code="{c}" action="c_{ord(ch):04X}"/>')
            elif ch == " " and layer not in ("cmd", "ctrl"):
                w(f'      <key code="{c}" action="c_0020"/>')
            else:
                w(f'      <key code="{c}" output={enc(ch)}/>')
    w('    </keyMap>')
w('  </keyMapSet>')
w('  <actions>')
for state, (term, _) in DEAD.items():
    w(f'    <action id="{state}"><when state="none" next="{state}"/></action>')
bases = sorted({b for _, m in DEAD.values() for b in m})
for b in bases:
    w(f'    <action id="c_{ord(b):04X}">')
    w(f'      <when state="none" output={enc(b)}/>')
    for state, (_, m) in DEAD.items():
        if b in m:
            w(f'      <when state="{state}" output={enc(m[b])}/>')
    w('    </action>')
w('  </actions>')
w('  <terminators>')
for state, (term, _) in DEAD.items():
    w(f'    <when state="{state}" output={enc(term)}/>')
w('  </terminators>')
w('</keyboard>')
xml = "\n".join(lines) + "\n"

bundle = os.path.join(OUT, f"{NAME}.bundle", "Contents")
os.makedirs(os.path.join(bundle, "Resources"), exist_ok=True)
with open(os.path.join(bundle, "Resources", f"{NAME}.keylayout"), "w", encoding="utf-8") as f:
    f.write(xml)
info = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>CFBundleIdentifier</key>
	<string>com.github.wuse123mann.keyboardlayout.deutschpc</string>
	<key>CFBundleName</key>
	<string>{NAME}</string>
	<key>CFBundleVersion</key>
	<string>1.0</string>
	<key>KLInfo_{NAME}</key>
	<dict>
		<key>TISInputSourceID</key>
		<string>com.github.wuse123mann.keyboardlayout.deutschpc.deutschpc</string>
		<key>TISIntendedLanguage</key>
		<string>de</string>
	</dict>
</dict>
</plist>
"""
with open(os.path.join(bundle, "Info.plist"), "w", encoding="utf-8") as f:
    f.write(info)
print("geschrieben:", os.path.join(OUT, f"{NAME}.bundle"))

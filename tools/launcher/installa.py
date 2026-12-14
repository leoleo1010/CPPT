#!/usr/bin/env python3
"""Prepara il launcher CPT su questo PC (da rilanciare dopo ogni modifica all'estensione).

    python tools/launcher/installa.py

1. Impacchetta l'estensione vscode-topoviewer in build/cpt-topoviewer-<versione>.vsix
   (zip nel formato VSIX, senza vsce) e la installa nel VS Code server di WSL: gira nella
   finestra di VS Code collegata a WSL, accanto all'estensione containerlab.
2. Crea sul desktop il collegamento "CPT" che avvia cpt_launcher.py con pythonw (niente console).
"""
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

DISTRO = "Ubuntu-24.04"
QUI = Path(__file__).resolve().parent
REPO = QUI.parent.parent
ESTENSIONE = QUI / "vscode-topoviewer"
BUILD = REPO / "build"


def vsix():
    pkg = json.loads((ESTENSIONE / "package.json").read_text(encoding="utf-8"))
    nome = f"{pkg['name']}-{pkg['version']}.vsix"
    manifesto = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="{escape(pkg['name'])}" Version="{escape(pkg['version'])}" Publisher="{escape(pkg['publisher'])}" />
    <DisplayName>{escape(pkg['displayName'])}</DisplayName>
    <Description xml:space="preserve">{escape(pkg['description'])}</Description>
    <Tags></Tags>
    <Categories>Other</Categories>
    <GalleryFlags>Public</GalleryFlags>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="{escape(pkg['engines']['vscode'])}" />
      <Property Id="Microsoft.VisualStudio.Code.ExtensionDependencies" Value="{escape(','.join(pkg.get('extensionDependencies', [])))}" />
      <Property Id="Microsoft.VisualStudio.Code.ExtensionPack" Value="" />
      <Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="{escape(','.join(pkg.get('extensionKind', [])))}" />
      <Property Id="Microsoft.VisualStudio.Code.LocalizedLanguages" Value="" />
    </Properties>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code" />
  </Installation>
  <Dependencies />
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true" />
  </Assets>
</PackageManifest>
"""
    tipi = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension=".json" ContentType="application/json" />
  <Default Extension=".js" ContentType="application/javascript" />
  <Default Extension=".vsixmanifest" ContentType="text/xml" />
</Types>
"""
    BUILD.mkdir(exist_ok=True)
    out = BUILD / nome
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("extension.vsixmanifest", manifesto)
        z.writestr("[Content_Types].xml", tipi)
        for f in ("package.json", "extension.js"):
            z.write(ESTENSIONE / f, f"extension/{f}")
    return out


def percorso_wsl(p):
    p = Path(p).resolve()
    return f"/mnt/{p.drive[0].lower()}{p.as_posix()[2:]}"


def installa_estensione(pacchetto):
    script = ('cs=$(ls -t ~/.vscode-server/bin/*/bin/code-server 2>/dev/null | head -1); '
              '[ -n "$cs" ] || { echo "VS Code server non trovato in WSL"; exit 1; }; '
              f'"$cs" --install-extension "{percorso_wsl(pacchetto)}" --force')
    r = subprocess.run(["wsl.exe", "-d", DISTRO, "-e", "bash", "-c", script], capture_output=True)
    print(r.stdout.decode("utf-8", "replace").strip() or r.stderr.decode("utf-8", "replace").strip())
    return r.returncode == 0


def collegamento():
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    if not pythonw.exists():
        pythonw = Path(sys.executable)
    launcher = QUI / "cpt_launcher.py"
    ps = f"""
$desk = [Environment]::GetFolderPath('Desktop')
$s = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $desk 'CPT.lnk'))
$s.TargetPath = '{pythonw}'
$s.Arguments = '"{launcher}"'
$s.WorkingDirectory = '{REPO}'
$s.Description = 'Sito CPT in locale, con Avvia ambiente virtuale'
$s.IconLocation = '%SystemRoot%\\System32\\imageres.dll,109'
$s.Save()
Write-Output (Join-Path $desk 'CPT.lnk')
"""
    r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    return r.returncode == 0


if __name__ == "__main__":
    pacchetto = vsix()
    print(f"pacchetto: {pacchetto}")
    ok = installa_estensione(pacchetto)
    ok = collegamento() and ok
    sys.exit(0 if ok else 1)

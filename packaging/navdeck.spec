# PyInstaller recipe for NavDeck: builds dist/NavDeck/NavDeck.exe and the files it needs.
# Run from the repository folder:  pyinstaller packaging/navdeck.spec
#
# One folder, not one file: it starts faster and antivirus programs flag it less often
# (docs/tech_stack.md §11). Windowed: no black console window opens with NavDeck.
# Paths below are relative to this file's folder (packaging/).

a = Analysis(
    ["../src/navdeck/__main__.py"],  # the same start as "python -m navdeck"
    pathex=["../src"],  # where the navdeck package lives
    datas=[("../assets", "assets")],  # icons; the app finds them through sys._MEIPASS
)
# NavDeck uses Qt's network module only to stay a single copy, never for secure connections, so
# Qt's OpenSSL part stays out. PyInstaller would take its DLLs from any program on this PC's PATH
# (here MySQL's). Python brings its own OpenSSL for the update check.
QT_OPENSSL = ("libcrypto-3-x64.dll", "libssl-3-x64.dll", "qopensslbackend.dll")
a.binaries = [file for file in a.binaries if not file[0].endswith(QT_OPENSSL)]
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,  # the libraries go next to the .exe (one-folder build)
    name="NavDeck",
    console=False,  # windowed
    icon="../assets/navdeck.ico",
    version="version_info.txt",
)
coll = COLLECT(exe, a.binaries, a.datas, name="NavDeck")

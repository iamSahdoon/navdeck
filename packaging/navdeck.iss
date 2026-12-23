; Inno Setup recipe for NavDeck's installer: dist\NavDeck-Setup-<version>.exe (docs/tech_stack.md §11).
; Build NavDeck first (pyinstaller packaging/navdeck.spec), then compile this file with Inno Setup 6:
;   "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" packaging\navdeck.iss
;
; Per-user install: no administrator rights, files go to %LOCALAPPDATA%\Programs\NavDeck.
; NavDeck's data (%LOCALAPPDATA%\NavDeck) is never touched, so upgrades and reinstalls keep it.

; Keep the version the same as src/navdeck/__init__.py.
#define AppVersion "1.0.2"

[Setup]
; The AppId never changes: it is how a newer installer finds and replaces the installed NavDeck.
AppId={{6F3C2A51-8B7E-4D19-9C2E-1A5B7D3E9F40}
AppName=NavDeck
AppVersion={#AppVersion}
AppVerName=NavDeck {#AppVersion}
AppPublisher=NavDeck
VersionInfoVersion={#AppVersion}
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\NavDeck
DisableDirPage=yes
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=NavDeck-Setup-{#AppVersion}
SetupIconFile=..\assets\navdeck.ico
UninstallDisplayIcon={app}\NavDeck.exe
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; Windows 10 21H2 or newer (requirements N08).
MinVersion=10.0.19044
; A running NavDeck holds its files open, so Setup closes it before replacing them.
CloseApplications=force
RestartApplications=no

[InstallDelete]
; Remove the old version's libraries first, so files a newer build no longer has don't linger.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\dist\NavDeck\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; The licences of NavDeck and of the software it includes (Qt's LGPL asks for them in every copy).
Source: "..\LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion
Source: "licenses\*"; DestDir: "{app}\licenses"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\NavDeck"; Filename: "{app}\NavDeck.exe"

[Registry]
; NavDeck itself writes this start-up value (Settings -> Start with Windows). Setup creates nothing
; here; it only deletes the value when NavDeck is uninstalled (requirements R01).
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "NavDeck"; Flags: uninsdeletevalue dontcreatekey

[Run]
Filename: "{app}\NavDeck.exe"; Description: "Start NavDeck"; Flags: nowait postinstall skipifsilent

[UninstallRun]
; Quit a running NavDeck so its files can be removed.
Filename: "{sys}\taskkill.exe"; Parameters: "/IM NavDeck.exe /F"; Flags: runhidden; RunOnceId: "QuitNavDeck"

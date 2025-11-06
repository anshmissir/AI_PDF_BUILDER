; ───────────────────────────────────────────────
; AnshTech AI PDF Builder Installer Script
; Created for AnshTech by ChatGPT 🧠
; ───────────────────────────────────────────────

[Setup]
AppName=AnshTech AI PDF Builder
AppVersion=1.0
AppPublisher=AnshTech
AppPublisherURL=https://anshtech.app
DefaultDirName={autopf}\AnshTech AI PDF Builder
DefaultGroupName=AnshTech
UninstallDisplayIcon={app}\AnshTech AI PDF Builder.exe
Compression=lzma
SolidCompression=yes
OutputDir=dist
OutputBaseFilename=AnshTech_AI_PDF_Builder_Setup
SetupIconFile=icon.ico
WizardStyle=modern

[Files]
Source: "dist\AnshTech AI PDF Builder.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\AnshTech AI PDF Builder"; Filename: "{app}\AnshTech AI PDF Builder.exe"
Name: "{autodesktop}\AnshTech AI PDF Builder"; Filename: "{app}\AnshTech AI PDF Builder.exe"

[Run]
Filename: "{app}\AnshTech AI PDF Builder.exe"; Description: "Launch AnshTech AI PDF Builder"; Flags: nowait postinstall skipifsilent


#define MyAppName "NEX"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Sage Tech"
#define MyAppExeName "NEX.exe"

[Setup]
AppId={{A7D39E21-6B41-4F80-9C32-5E8B1A4D7F20}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\NEX
DefaultGroupName=NEX
UninstallDisplayIcon={app}\{#MyAppExeName}
OutputDir=Output
OutputBaseFilename=NEX_Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "dist\NEX\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\NEX"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\NEX"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch NEX"; Flags: postinstall nowait skipifsilent

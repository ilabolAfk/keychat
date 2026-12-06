; KeyChat installer — Inno Setup
; Ставит приложение в папку пользователя (локальные данные), т.к. KeyChat пишет
; БД/ключ/логи рядом с exe (портабельная модель) — в Program Files это нельзя.

#define MyAppName "KeyChat"
#define MyAppVersion "1.1.1"
#define MyAppPublisher "KeyChat"
#define MyAppExeName "KeyChat.exe"

[Setup]
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppId={{9C4E8A7B-2D3F-4A5E-8B7C-1C0E5C9F4A3B}
DefaultDirName={localappdata}\{#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=release\keychat-{#MyAppVersion}
OutputBaseFilename=KeyChat-Setup-{#MyAppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#MyAppExeName}
; Иконка установщика
SetupIconFile=icon_white.ico

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
; Всё из dist\KeyChat (exe + _internal + ресурсы)
Source: "dist\KeyChat\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
; MJ POS Desktop Installer Script for Inno Setup
; This creates a proper Windows installer without symlink issues

#define MyAppName "MJ POS"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "MJ Electricals Ghana Limited"
#define MyAppURL "https://mjelectricals.com"
#define MyAppExeName "MJ-POS.exe"

[Setup]
AppId={{A3B2C1D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=..\backend\installer\dist
OutputBaseFilename=MJ-POS-Setup
SetupIconFile=build\icon.ico
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
DisableDirPage=no
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
; Backend executable
Source: "backend-dist\mj-pos-backend.exe"; DestDir: "{app}\backend"; Flags: ignoreversion

; Frontend build
Source: "frontend-build\.next\*"; DestDir: "{app}\frontend\.next"; Flags: ignoreversion recursesubdirs createallsubdirs

; Node.js portable (we'll bundle a minimal Node.js)
Source: "node-portable\*"; DestDir: "{app}\node"; Flags: ignoreversion recursesubdirs createallsubdirs

; Launcher script
Source: "launcher.js"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\node\node.exe"; Parameters: """{app}\launcher.js"""; WorkingDir: "{app}"; IconFilename: "{app}\icon.ico"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\node\node.exe"; Parameters: """{app}\launcher.js"""; WorkingDir: "{app}"; Tasks: desktopicon; IconFilename: "{app}\icon.ico"

[Run]
Filename: "{app}\node\node.exe"; Parameters: """{app}\launcher.js"""; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    // Create data directory
    ForceDirectories(ExpandConstant('{userappdata}\mj-pos\data'));
  end;
end;

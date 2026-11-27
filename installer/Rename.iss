#ifndef AppVersion
  #define AppVersion "2.0.0"
#endif

[Setup]
AppId={{A2D6D2D4-85AF-4A0F-8F41-1C38F20E2B29}
AppName=Rename
AppVersion={#AppVersion}
AppVerName=Rename {#AppVersion}
AppPublisher=YJH9999
AppPublisherURL=https://github.com/YJH9999/Rename
AppSupportURL=https://github.com/YJH9999/Rename/issues
AppUpdatesURL=https://github.com/YJH9999/Rename/releases/latest
DefaultDirName={autopf}\Rename
DefaultGroupName=Rename
DisableProgramGroupPage=yes
AllowNoIcons=yes
OutputDir=..\release
OutputBaseFilename=Rename-Setup-{#AppVersion}
SetupIconFile=..\src\rename_app\resources\icon.ico
UninstallDisplayIcon={app}\Rename.exe
LicenseFile=..\LICENSE
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
CloseApplications=yes
RestartApplications=no
VersionInfoVersion={#AppVersion}
VersionInfoCompany=YJH9999
VersionInfoDescription=Rename batch rename installer
VersionInfoProductName=Rename
VersionInfoProductVersion={#AppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "startmenuicon"; Description: "Create a &Start menu shortcut"; GroupDescription: "Shortcuts:"; Flags: checkedonce
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Shortcuts:"; Flags: unchecked

[Files]
Source: "..\dist\Rename\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Icons]
Name: "{group}\Rename"; Filename: "{app}\Rename.exe"; Tasks: startmenuicon
Name: "{group}\Uninstall Rename"; Filename: "{uninstallexe}"; Tasks: startmenuicon
Name: "{autodesktop}\Rename"; Filename: "{app}\Rename.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Rename.exe"; Description: "{cm:LaunchProgram,Rename}"; Flags: nowait postinstall skipifsilent

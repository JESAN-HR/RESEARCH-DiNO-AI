#define Name "RESEARCH-DiNO-A!"
#define Publisher "RESEARCH-DiNO-A! contributors"
#define Exe "RESEARCH-DiNO-A.exe"
[Setup]
AppId=ResearchDinoA.Private.{#Version}
AppName={#Name}
AppVersion={#Version}
AppPublisher={#Publisher}
VersionInfoCompany={#Publisher}
VersionInfoVersion={#Version}.0
VersionInfoDescription={#Name} offline setup
DefaultDirName={localappdata}\Programs\RESEARCH-DiNO-A\{#Version}
UsePreviousAppDir=no
DisableDirPage=no
DisableWelcomePage=no
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
MinVersion=10.0
AllowUNCPath=no
AllowNetworkDrive=no
UninstallDisplayIcon={app}\{#Exe}
UninstallDisplayName={#Name} {#Version}
SetupIconFile={#Art}\brand.ico
WizardImageFile={#Art}\side.bmp
WizardSmallImageFile={#Art}\small.bmp
WizardStyle=modern
OutputBaseFilename=RESEARCH-DiNO-A-Setup-{#Version}-x64
Compression=zip/2
SolidCompression=no
DiskSpanning=no
ExtraDiskSpaceRequired=268435456
CloseApplications=no
RestartApplications=no
SetupLogging=no
[Messages]
WelcomeLabel1=Welcome to {#Name}
WelcomeLabel2=Install the private CPU edition for this Windows account.%n%nThis unsigned development build includes the reader, verified model and offline guides. Keep the previous version until you have tested this one.%n%nUse the results for review only. They cannot establish authorship.
FinishedHeadingLabel=Your offline reader is ready
[Tasks]
Name: "desktop"; Description: "Create a &desktop shortcut"; Flags: unchecked
[Files]
Source: "{#Payload}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{userprograms}\{#Name} {#Version}"; Filename: "{app}\{#Exe}"; WorkingDir: "{app}"
Name: "{userdesktop}\{#Name} {#Version}"; Filename: "{app}\{#Exe}"; WorkingDir: "{app}"; Tasks: desktop
[Run]
Filename: "{app}\{#Exe}"; Description: "Open {#Name}"; Flags: postinstall nowait skipifsilent unchecked
[Code]
function SpaceOK(Available: Int64): Boolean;
begin
  Result := Available >= {#Required};
end;

// Build-only self-check. Decline installation before the wizard is created.
function InitializeSetup: Boolean;
var
  Base, Marker: String;
begin
  Result := ExpandConstant('{param:DinoVerify|0}') <> '1';
  if Result then exit;
  Marker := ExpandConstant('{src}\payload-verified.ok');
  if FileExists(Marker) then exit;
  if SpaceOK({#Required} - 1) or not SpaceOK({#Required}) then exit;
  try
    if ExtractTemporaryFiles('{app}\*') <> {#Count} then exit;
    Base := ExpandConstant('{tmp}\') + '{app}\';
    if CompareText(GetSHA256OfFile(Base + '{#Exe}'), '{#LauncherHash}') <> 0 then exit;
    if CompareText(GetSHA256OfFile(Base + 'models\desklib\model.safetensors'), '{#ModelHash}') <> 0 then exit;
    if not FileExists(Base + 'help\index.html') then exit;
    if not FileExists(Base + 'help\RESEARCH-DiNO-A-User-Manual.pdf') then exit;
    SaveStringToFile(Marker, '{#LauncherHash}', False);
  except
    Result := False;
  end;
end;

function Guard: String;
var
  Folder: String;
  FreeBytes, TotalBytes: Int64;
begin
  Result := '';
  Folder := ExpandConstant('{app}');
  if RegKeyExists(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\ResearchDinoA.Private.{#Version}_is1') then
    Result := 'This version is already installed. Use Installed apps to remove it before reinstalling.'
  else if DirExists(Folder) or FileExists(Folder) then
    Result := 'Choose a new folder. Setup will never replace an existing folder.'
  else if Length(Folder) + {#Longest} > 248 then
    Result := 'Please choose a shorter folder path.'
  else if not GetSpaceOnDisk64(ExtractFileDrive(Folder) + '\', FreeBytes, TotalBytes) then
    Result := 'Setup could not verify free disk space. Choose a local drive.'
  else if not SpaceOK(FreeBytes) then
    Result := 'Not enough free disk space. Allow at least the displayed size plus 256 MiB.';
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := Guard;
end;

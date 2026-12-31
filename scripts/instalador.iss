; Instalador de Trasvase. Se compila con scripts/instalador.sh
[Setup]
AppId={{7D0C6E52-3B0E-4C57-9E0B-5F0C5C1A7A11}
AppName=Trasvase
AppVersion=1.0.0
AppPublisher=Pedro Gómez
AppPublisherURL=https://pedrogomez.dev
DefaultDirName={autopf}\Trasvase
DisableProgramGroupPage=yes
DisableDirPage=auto
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
OutputDir=..\salida
OutputBaseFilename=Instalar-Trasvase
SetupIconFile=..\recursos\trasvase.ico
UninstallDisplayIcon={app}\Trasvase.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern dark
CloseApplications=yes

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "escritorio"; Description: "Crear un acceso directo en el escritorio"

[Files]
Source: "..\salida\Trasvase.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; DestName: "Licencia.txt"; Flags: ignoreversion
Source: "..\recursos\Avisos-de-terceros.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Trasvase"; Filename: "{app}\Trasvase.exe"
Name: "{autodesktop}\Trasvase"; Filename: "{app}\Trasvase.exe"; Tasks: escritorio

[Run]
Filename: "{app}\Trasvase.exe"; Description: "Abrir Trasvase"; Flags: nowait postinstall skipifsilent

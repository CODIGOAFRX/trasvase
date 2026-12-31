; Instalador de Trasvase. Se compila con scripts/instalador.sh
; Con /DPrueba sale otro programa aparte («Trasvase prueba»), para probar las actualizaciones sin tocar el instalado.
#ifdef Prueba
  #define Nombre "Trasvase prueba"
  #define Id "{{0E6B3C55-7C0B-4E2C-9C0E-1B5E0D9A2F77}"
  #define Salida "Instalar-prueba"
#else
  #define Nombre "Trasvase"
  #define Id "{{7D0C6E52-3B0E-4C57-9E0B-5F0C5C1A7A11}"
  #define Salida "Instalar-Trasvase"
#endif
[Setup]
AppId={#Id}
AppName={#Nombre}
AppVersion=1.1.0
AppPublisher=Pedro Gómez
AppPublisherURL=https://pedrogomez.dev
DefaultDirName={autopf}\{#Nombre}
DisableProgramGroupPage=yes
DisableDirPage=auto
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
OutputDir=..\salida
OutputBaseFilename={#Salida}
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
Name: "{autoprograms}\{#Nombre}"; Filename: "{app}\Trasvase.exe"
Name: "{autodesktop}\{#Nombre}"; Filename: "{app}\Trasvase.exe"; Tasks: escritorio

[Run]
Filename: "{app}\Trasvase.exe"; Description: "Abrir Trasvase"; Flags: nowait postinstall skipifsilent
; Al actualizar desde el propio programa, se vuelve a abrir solo.
Filename: "{app}\Trasvase.exe"; Flags: nowait; Check: Reabrir

[Code]
function Reabrir: Boolean;
var i: Integer;
begin
  Result := False;
  for i := 1 to ParamCount do if CompareText(ParamStr(i), '/REABRIR') = 0 then Result := True;
end;

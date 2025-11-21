[Setup]
AppName=Marcaciones ZKT
AppVersion=1.0
DefaultDirName={pf}\Marcaciones
DefaultGroupName=Marcaciones
OutputDir=.\instalador
OutputBaseFilename=Setup_Marcaciones
Compression=lzma
SolidCompression=yes

[Files]
; Asegúrate de que estos paths coincidan con tus carpetas de PyInstaller
Source: "dist\pruebamarca\pruebamarca2.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\creartarea\creartarea.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Marcaciones"; Filename: "{app}\creartarea.exe"; WorkingDir: "{app}"

[Run]
; Ejecuta creartarea.exe al finalizar la instalación
Filename: "{app}\creartarea.exe"; Description: "Configurar tarea de ejecución de Marcaciones"; Flags: nowait postinstall skipifsilent

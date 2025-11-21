@echo off
echo Instalando Marcaciones ZKTeco...

REM Crear directorio de instalación
set INSTALL_DIR=%ProgramFiles%\MarcacionesZKTeco
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

REM Copiar archivos necesarios
copy /Y "dist\MarcacionesZKTeco.exe" "%INSTALL_DIR%"
copy /Y "credentials.json" "%INSTALL_DIR%"

REM Crear tarea programada
powershell -ExecutionPolicy Bypass -Command "& {Set-Location '%INSTALL_DIR%'; $Action = New-ScheduledTaskAction -Execute '%INSTALL_DIR%\MarcacionesZKTeco.exe'; $Trigger = New-ScheduledTaskTrigger -Daily -At '6:00 PM'; $Principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest; $Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable; Register-ScheduledTask -TaskName 'Obtener Marcaciones Diarias' -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Description 'Obtiene las marcaciones de los relojes ZKTeco diariamente a las 6 PM' -Force}"

echo Instalación completada.
echo El programa se ejecutará automáticamente todos los días a las 6:00 PM.
pause 
$Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$PSScriptRoot\ejecutar_marcaciones.bat`""
$Trigger = New-ScheduledTaskTrigger -Daily -At "6:00 PM"
$Principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask -TaskName "Obtener Marcaciones Diarias" `
                      -Action $Action `
                      -Trigger $Trigger `
                      -Principal $Principal `
                      -Settings $Settings `
                      -Description "Obtiene las marcaciones de los relojes ZKTeco diariamente a las 6 PM" 
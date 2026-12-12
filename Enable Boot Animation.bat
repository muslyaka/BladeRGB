@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
    echo Start BladeRGB.bat once before enabling boot playback.
    pause
    exit /b 1
)
powershell.exe -NoProfile -Command ^
 "$ErrorActionPreference='Stop'; $me=[Security.Principal.WindowsIdentity]::GetCurrent(); $admin=[Security.Principal.WindowsPrincipal]::new($me); if (-not $admin.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {throw 'Run this file as administrator using your usual Windows account.'};" ^
 "$root=(Get-Location).Path; $exe=Join-Path $root '.venv\Scripts\pythonw.exe'; $action=New-ScheduledTaskAction -Execute $exe -Argument 'boot_intro.py' -WorkingDirectory $root;" ^
 "$principal=New-ScheduledTaskPrincipal -UserId $me.Name -LogonType S4U -RunLevel Limited; $trigger=New-ScheduledTaskTrigger -AtStartup;" ^
 "$settings=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 2) -MultipleInstances IgnoreNew;" ^
 "Register-ScheduledTask -TaskName ('BladeRGB-Boot-'+$me.User.Value) -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description 'Play the BladeRGB intro once at Windows boot' -Force | Out-Null; Write-Host 'Boot animation enabled. Restart Windows to test.'"
if errorlevel 1 (
    echo Boot animation was NOT configured. See the error above.
    pause
    exit /b 1
)
pause

@echo off
setlocal
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $id=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value; Unregister-ScheduledTask -TaskName ('BladeRGB-Boot-'+$id) -Confirm:$false; Write-Host 'Boot animation task removed.'"
if errorlevel 1 echo Run as administrator with the same Windows account used for installation.
pause

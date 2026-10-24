@echo off
echo Creating YouTube Shorts Studio Pro Desktop Shortcut...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$WshShell = New-Object -ComObject WScript.Shell; $Desktop = [System.Environment]::GetFolderPath([System.Environment+SpecialFolder]::Desktop); $s = $WshShell.CreateShortcut(\"$Desktop\YouTube Shorts Studio Pro.lnk\"); $s.TargetPath = 'C:\Python314\pythonw.exe'; $s.Arguments = '\"%~dp0desktop_main.py\"'; $s.WorkingDirectory = '%~dp0'; $s.IconLocation = '%~dp0app_icon.ico, 0'; $s.Description = 'YouTube Shorts Studio Pro'; $s.Save(); Write-Host 'Shortcut created on Desktop successfully!'"
pause

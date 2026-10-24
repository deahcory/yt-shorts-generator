import os
import win32com.client

shell = win32com.client.Dispatch("WScript.Shell")
desktop = shell.SpecialFolders("Desktop")
programs = shell.SpecialFolders("Programs")

app_dir = r"C:\Users\deahc\.gemini\antigravity\scratch\yt-shorts-generator"
target_script = os.path.join(app_dir, "desktop_main.py")
icon_file = os.path.join(app_dir, "app_icon.ico")
pythonw_exe = r"C:\Python314\pythonw.exe"

for folder in [desktop, programs]:
    lnk_path = os.path.join(folder, "YouTube Shorts Studio Pro.lnk")
    shortcut = shell.CreateShortcut(lnk_path)
    shortcut.TargetPath = pythonw_exe
    shortcut.Arguments = f'"{target_script}"'
    shortcut.WorkingDirectory = app_dir
    shortcut.IconLocation = f"{icon_file},0"
    shortcut.Description = "YouTube Shorts Studio Pro"
    shortcut.Save()
    print("Updated shortcut:", lnk_path)

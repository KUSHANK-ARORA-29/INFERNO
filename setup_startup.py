import os
import winshell
from win32com.client import Dispatch

def create_startup_shortcut():
    # Path to the VBS script
    vbs_path = os.path.join(os.getcwd(), "inferno_bg.vbs")
    
    # Path to the Startup folder
    startup_folder = winshell.startup()
    
    # Shortcut path
    shortcut_path = os.path.join(startup_folder, "Inferno.lnk")
    
    # Create the shortcut
    shell = Dispatch('WScript.Shell')
    shortcut = shell.CreateShortCut(shortcut_path)
    shortcut.Targetpath = vbs_path
    shortcut.WorkingDirectory = os.getcwd()
    shortcut.IconLocation = vbs_path # Or a specific icon if we had one
    shortcut.save()
    
    print(f"Startup shortcut created at: {shortcut_path}")
    print(f"Targeting: {vbs_path}")

if __name__ == "__main__":
    create_startup_shortcut()

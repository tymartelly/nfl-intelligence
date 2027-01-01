Set shell = CreateObject("WScript.Shell")

shell.CurrentDirectory = "C:\Users\tyler\nfl-intelligence"

command = "powershell.exe -NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File ""C:\Users\tyler\nfl-intelligence\nba\automation\run_injury_sync.ps1"""

exitCode = shell.Run(command, 0, True)

WScript.Quit exitCode

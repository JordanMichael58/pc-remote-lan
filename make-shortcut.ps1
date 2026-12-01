# Puts "PC-Remote LAN.lnk" on your Desktop (the real one, also when Windows names it in your language or OneDrive moved
# it), pointing at PC-Remote-LAN.bat with the PC Remote LAN icon. Run it again after moving this folder:
#   powershell -NoProfile -ExecutionPolicy Bypass -File make-shortcut.ps1
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$lnk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'PC-Remote LAN.lnk'
$s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
$s.TargetPath = Join-Path $root 'PC-Remote-LAN.bat'
$s.WorkingDirectory = $root
$s.IconLocation = (Join-Path $root 'pc-remote-lan.ico') + ',0'
$s.Description = 'PC Remote LAN: control this PC from a phone on the same Wi-Fi'
$s.WindowStyle = 7  # the .bat's own window stays minimized; the server opens its own "PC Remote (LAN)" window
$s.Save()
Write-Output "Shortcut: $lnk"

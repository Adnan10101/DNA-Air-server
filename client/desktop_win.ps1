<#
Registers (or removes) the dnacloud:// protocol handler for the current Windows user.
Only touches HKCU\Software\Classes\dnacloud, so no admin rights are needed and
nothing else on the system changes.

Install:    powershell -ExecutionPolicy Bypass -File .\dnacloud-register.ps1
Custom:     powershell -ExecutionPolicy Bypass -File .\dnacloud-register.ps1 -Client C:\path\to\client.py
Uninstall:  powershell -ExecutionPolicy Bypass -File .\dnacloud-register.ps1 -Uninstall

If this command errors out: (Get-ItemProperty "HKCU:\Software\Classes\dnacloud\shell\open\command").'(default)'
then script stuff is not installed. If it doesn't error out then script stuff installed
#>

param(
    [string]$Python = "",
    [string]$Client = (Join-Path $PSScriptRoot "client.py"),
    [switch]$Uninstall
)

$key = "HKCU:\Software\Classes\dnacloud"

# ---------- uninstall ----------
if ($Uninstall) {
    if (Test-Path $key) {
        Remove-Item -Path $key -Recurse -Force
        Write-Host "Removed the dnacloud:// handler."
    } else {
        Write-Host "Nothing to remove: dnacloud:// is not registered."
    }
    exit 0
}

# ---------- find pythonw.exe (runs scripts without a console window) ----------
if (-not $Python) {
    $found = Get-Command pythonw.exe -ErrorAction SilentlyContinue
    if ($found) {
        $Python = $found.Source
    } else {
        $exe = (& py -c "import sys; print(sys.executable)") 2>$null
        if ($exe) { $Python = Join-Path (Split-Path $exe) "pythonw.exe" }
    }
}

if (-not $Python -or -not (Test-Path $Python)) {
    Write-Error "Could not find pythonw.exe. Pass it with -Python C:\path\to\pythonw.exe"
    exit 1
}
if (-not (Test-Path $Client)) {
    Write-Error "Could not find the client script at $Client. Pass it with -Client."
    exit 1
}

# ---------- back up anything already registered under this name ----------
if (Test-Path $key) {
    $backup = Join-Path $PSScriptRoot "dnacloud-backup.reg"
    reg export "HKCU\Software\Classes\dnacloud" $backup /y | Out-Null
    Write-Host "Existing dnacloud entry backed up to $backup"
}

# ---------- register ----------
New-Item -Path $key -Force | Out-Null
Set-ItemProperty -Path $key -Name "(Default)" -Value "URL:DNA Cloud Protocol"
New-ItemProperty -Path $key -Name "URL Protocol" -Value "" -PropertyType String -Force | Out-Null

New-Item -Path "$key\shell\open\command" -Force | Out-Null
$command = "`"$Python`" `"$Client`" `"%1`""
Set-ItemProperty -Path "$key\shell\open\command" -Name "(Default)" -Value $command

Write-Host "Registered dnacloud:// -> $command"
Write-Host "Test with: Start-Process 'dnacloud://connect?token=test'"

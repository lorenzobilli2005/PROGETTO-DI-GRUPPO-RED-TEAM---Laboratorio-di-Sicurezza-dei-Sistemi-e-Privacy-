$ErrorActionPreference = 'Continue'
$log = 'C:\Cybersecurity-Project\06_Logs_Output\repair_wsl_features_2026-10-15.txt'
Start-Transcript -LiteralPath $log -Force | Out-Null
try {
    Write-Output "Start: $(Get-Date -Format o)"
    Write-Output 'Purpose: complete the previously approved WSL2 installation. No reboot is issued by this script.'
    Write-Output 'Read-only feature state before changes:'
    & dism.exe /online /get-featureinfo /featurename:VirtualMachinePlatform
    & dism.exe /online /get-featureinfo /featurename:Microsoft-Windows-Subsystem-Linux
    Write-Output 'Read-only current boot hypervisor setting:'
    & bcdedit.exe /enum '{current}'

    Write-Output 'Command: dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart'
    & dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
    $wslCode = $LASTEXITCODE
    Write-Output "WSL feature exit code: $wslCode"

    Write-Output 'Command: dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart'
    & dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
    $vmpCode = $LASTEXITCODE
    Write-Output "VMP feature exit code: $vmpCode"

    Write-Output 'Read-only feature state after changes:'
    & dism.exe /online /get-featureinfo /featurename:VirtualMachinePlatform
    & dism.exe /online /get-featureinfo /featurename:Microsoft-Windows-Subsystem-Linux
    Write-Output "End: $(Get-Date -Format o)"
    if ($wslCode -ne 0 -or $vmpCode -ne 0) { exit 1 }
} finally {
    Stop-Transcript | Out-Null
}

$ErrorActionPreference = 'Continue'
$logPath = 'C:\Cybersecurity-Project\06_Logs_Output\install_wsl_2026-10-14.txt'
Start-Transcript -Path $logPath -Force | Out-Null
Write-Host "Data locale: $(Get-Date -Format o)"
Write-Host 'Operazione autorizzata: abilitazione WSL2 senza distribuzione Linux.'
Write-Host 'Comando: wsl.exe --install --no-distribution'
& wsl.exe --install --no-distribution
$result = $LASTEXITCODE
Write-Host "Exit code: $result"
Write-Host 'Nessun riavvio automatico eseguito da questo script.'
Stop-Transcript | Out-Null
exit $result

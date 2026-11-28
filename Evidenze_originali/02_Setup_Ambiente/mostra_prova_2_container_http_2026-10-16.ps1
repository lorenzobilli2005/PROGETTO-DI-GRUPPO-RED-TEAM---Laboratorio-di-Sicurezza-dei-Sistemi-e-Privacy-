$ErrorActionPreference = 'Stop'
$logPath = 'C:\Cybersecurity-Project\06_Logs_Output\PROVA_2_FINESTRA_POWERSHELL_2026-10-16.txt'

$Host.UI.RawUI.WindowTitle = 'VAPT - Prova 2 - Container e HTTP anonimo'
Set-Location 'C:\Cybersecurity-Project'
Clear-Host
Start-Transcript -LiteralPath $logPath -Force | Out-Null

try {
    Write-Host 'PROVA 2/4 - CONTAINER, PORTA E RISPOSTA ANONIMA' -ForegroundColor Cyan
    Write-Host ('Data locale: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'))
    Write-Host 'Ripetizione documentale in sola lettura; nessun login o exploit.'
    Write-Host ''

    Write-Host '> docker container inspect juice-shop-vapt' -ForegroundColor Yellow
    $containerJson = docker container inspect juice-shop-vapt
    if ($LASTEXITCODE -ne 0) { throw 'docker container inspect non riuscito' }
    $container = ($containerJson | ConvertFrom-Json)[0]
    $binding = $container.HostConfig.PortBindings.'3000/tcp'[0]
    [pscustomobject]@{
        Name     = $container.Name
        Image    = $container.Image
        State    = $container.State.Status
        HostIp   = $binding.HostIp
        HostPort = $binding.HostPort
    } | Format-List | Out-Host

    Write-Host '> docker ps --filter name=juice-shop-vapt --format {{.Names}} / {{.Image}} / {{.Status}} / {{.Ports}}' -ForegroundColor Yellow
    docker ps --filter name=juice-shop-vapt --format '{{.Names}} / {{.Image}} / {{.Status}} / {{.Ports}}' | ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { throw 'docker ps non riuscito' }
    Write-Host ''

    Write-Host '> curl.exe -sS -w "`nHTTP_STATUS:%{http_code}`n" http://127.0.0.1:3000/rest/user/whoami' -ForegroundColor Yellow
    curl.exe -sS -w "`nHTTP_STATUS:%{http_code}`n" 'http://127.0.0.1:3000/rest/user/whoami' | ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { throw 'GET anonimo non riuscito' }
    Write-Host ''
    Write-Host 'Fine prova 2. Finestra lasciata aperta per lo screenshot.' -ForegroundColor Green
} catch {
    Write-Host ('ERRORE: ' + $_.Exception.Message) -ForegroundColor Red
} finally {
    Stop-Transcript | Out-Null
}

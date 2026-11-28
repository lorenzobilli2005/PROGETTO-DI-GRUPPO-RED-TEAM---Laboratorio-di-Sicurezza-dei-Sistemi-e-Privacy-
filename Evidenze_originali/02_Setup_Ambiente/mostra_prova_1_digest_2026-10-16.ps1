$ErrorActionPreference = 'Stop'
$imageRef = 'bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e'
$logPath = 'C:\Cybersecurity-Project\06_Logs_Output\PROVA_1_FINESTRA_POWERSHELL_2026-10-16.txt'

$Host.UI.RawUI.WindowTitle = 'VAPT - Prova 1 - Digest e versione Docker'
Set-Location 'C:\Cybersecurity-Project'
Clear-Host
Start-Transcript -LiteralPath $logPath -Force | Out-Null

try {
    Write-Host 'PROVA 1/4 - VERIFICA DOCUMENTALE, SOLA LETTURA' -ForegroundColor Cyan
    Write-Host ('Data locale: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'))
    Write-Host 'Immagine originale di Lorenzo: riferimento immutabile per digest.'
    Write-Host ''

    Write-Host '> docker version --format {{.Client.Version}} / {{.Server.Version}}' -ForegroundColor Yellow
    docker version --format '{{.Client.Version}} / {{.Server.Version}}' | ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { throw 'docker version non riuscito' }
    Write-Host ''

    Write-Host ('> docker image inspect ' + $imageRef) -ForegroundColor Yellow
    $imageJson = docker image inspect $imageRef
    if ($LASTEXITCODE -ne 0) { throw 'docker image inspect non riuscito' }
    $image = ($imageJson | ConvertFrom-Json)[0]
    [pscustomobject]@{
        Id          = $image.Id
        RepoDigests = ($image.RepoDigests -join '; ')
        Created     = $image.Created
        Platform    = "$($image.Os)/$($image.Architecture)"
        Version     = $image.Config.Labels.'org.opencontainers.image.version'
    } | Format-List | Out-Host

    Write-Host 'Fine prova 1. Finestra lasciata aperta per lo screenshot.' -ForegroundColor Green
    Write-Host 'Il pull originale e il docker run del 15/10 non sono stati ripetuti.'
} catch {
    Write-Host ('ERRORE: ' + $_.Exception.Message) -ForegroundColor Red
} finally {
    Stop-Transcript | Out-Null
}

$ErrorActionPreference = 'Stop'
$requestPath = 'C:\Cybersecurity-Project\06_Logs_Output\MAN-001-ui-login.request.display.redacted.txt'
$responsePath = 'C:\Cybersecurity-Project\06_Logs_Output\MAN-001-ui-login.response.redacted.txt'
$logPath = 'C:\Cybersecurity-Project\06_Logs_Output\PROVA_3_FINESTRA_POWERSHELL_2026-10-16.txt'

$Host.UI.RawUI.WindowTitle = 'VAPT - Prova 3 - SQLi richiesta e risposta oscurate'
Set-Location 'C:\Cybersecurity-Project'
Clear-Host
Start-Transcript -LiteralPath $logPath -Force | Out-Null

try {
    Write-Host 'PROVA 3/4 - SQL INJECTION: TRACCE BROWSER DEL 15/10' -ForegroundColor Cyan
    Write-Host ('Visualizzazione locale: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'))
    Write-Host 'Nessun nuovo POST: le due tracce seguenti sono solo lette da file.'
    Write-Host 'La copia della richiesta oscura anche il valore di prova nel campo password.'
    Write-Host ''

    $request = Get-Content -LiteralPath $requestPath -Raw
    $response = Get-Content -LiteralPath $responsePath -Raw
    if ($request -notmatch '\[REDACTED_TEST_INPUT\]') { throw 'La richiesta per lo schermo non risulta oscurata' }
    if ($response -notmatch '"token":\s*"\[REDACTED\]"') { throw 'La risposta per lo schermo non risulta oscurata' }

    Write-Host '> Get-Content MAN-001-ui-login.request.display.redacted.txt' -ForegroundColor Yellow
    Write-Host $request.TrimEnd()
    Write-Host ''
    Write-Host '> Get-Content MAN-001-ui-login.response.redacted.txt' -ForegroundColor Yellow
    Write-Host $response.TrimEnd()
    Write-Host ''
    Write-Host 'Fine prova 3. Finestra lasciata aperta per lo screenshot.' -ForegroundColor Green
    Write-Host 'Content-Length si riferisce alla risposta originale, prima dell oscuramento.'
} catch {
    Write-Host ('ERRORE: ' + $_.Exception.Message) -ForegroundColor Red
} finally {
    Stop-Transcript | Out-Null
}

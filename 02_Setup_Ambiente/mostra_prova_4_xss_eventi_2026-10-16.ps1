$ErrorActionPreference = 'Stop'
$sourcePath = 'C:\Cybersecurity-Project\06_Logs_Output\MAN-002-browser-cdp.json'
$logPath = 'C:\Cybersecurity-Project\06_Logs_Output\PROVA_4_FINESTRA_POWERSHELL_2026-10-16.txt'

$Host.UI.RawUI.WindowTitle = 'VAPT - Prova 4 - XSS eventi browser salvati'
Set-Location 'C:\Cybersecurity-Project'
Clear-Host
Start-Transcript -LiteralPath $logPath -Force | Out-Null

try {
    Write-Host 'PROVA 4/4 - XSS: EVENTI BROWSER DEL 15/10' -ForegroundColor Cyan
    Write-Host ('Visualizzazione locale: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'))
    Write-Host 'Solo lettura della traccia: nessun nuovo payload eseguito oggi.'
    Write-Host ''

    Write-Host '> Get-Content MAN-002-browser-cdp.json -Raw | ConvertFrom-Json' -ForegroundColor Yellow
    $capture = Get-Content -LiteralPath $sourcePath -Raw | ConvertFrom-Json
    if ($capture.test_id -ne 'MAN-002') { throw 'Identificativo della traccia inatteso' }
    Write-Host ('Sorgente: ' + $capture.source)
    Write-Host ('Salvata il: ' + $capture.saved_local)
    Write-Host ('Payload dimostrativo: ' + $capture.payload)
    Write-Host ('URL del browser: ' + $capture.browser_url)
    Write-Host ''

    Write-Host 'Eventi HTTP e dialogo registrati dal browser:' -ForegroundColor Yellow
    foreach ($event in $capture.events) {
        if ($event.method -eq 'Network.requestWillBeSent') {
            Write-Host ('REQUEST  ' + $event.url)
        } elseif ($event.method -eq 'Network.responseReceived') {
            Write-Host ('RESPONSE ' + $event.url + '  HTTP ' + $event.status)
        } elseif ($event.method -eq 'Page.javascriptDialogOpening') {
            Write-Host ('DIALOG   ' + $event.method + '  type=' + $event.type + '  message=' + $event.message)
        }
    }
    Write-Host ''
    Write-Host 'Il payload nel fragment #/search non fu inviato nei GET HTTP.'
    Write-Host "La prova dell'esecuzione e' l'evento browser DIALOG alert/xss."
    Write-Host 'Fine prova 4. Finestra lasciata aperta per lo screenshot.' -ForegroundColor Green
} catch {
    Write-Host ('ERRORE: ' + $_.Exception.Message) -ForegroundColor Red
} finally {
    Stop-Transcript | Out-Null
}

# Preparazione del laboratorio — intervento da approvare

Data: 14 ottobre 2026. Nessuna installazione o modifica di Windows è stata eseguita finora.

## Stato del PC

Windows 11 Pro x64, circa 64 GB di RAM, sessione non amministrativa. WSL comunica di non essere installato. Docker Desktop, ZAP, Java, Python e VS Code non risultano disponibili; Chrome ed Edge sono già installati. Git 2.53.0.windows.3 è utilizzabile nel runtime di Codex, quindi non serve un'altra installazione per questo progetto. `winget` 1.29.380 è disponibile.

Il sistema segnala `HypervisorPresent=True`, mentre alcune proprietà CIM della CPU riportano `VirtualizationFirmwareEnabled=False` e `SecondLevelAddressTranslationExtensions=False`. Sono segnali discordanti: non cambiare BIOS o impostazioni di sicurezza sulla sola base di questi campi. Verificare l'effettiva capacità di avviare WSL2 dopo l'installazione.

## Intervento previsto

1. **WSL2** — da PowerShell elevato, `wsl --install --no-distribution`, secondo la documentazione Microsoft. L'abilitazione iniziale richiede privilegi amministrativi e può richiedere un riavvio. Non sarà riavviato il PC senza una decisione esplicita dell'utente. Dopo l'installazione: `wsl --version` e verifica che Docker supporti il backend WSL2. Se il comando non è accettato su questa build, seguire la procedura ufficiale equivalente e registrare il cambiamento.
2. **Docker Desktop** — installer ufficiale per utente con backend WSL2. `winget show --id Docker.DockerDesktop --exact` oggi indica Docker Desktop 4.95.0, editore Docker Inc., installer ufficiale `desktop.docker.com`, SHA-256 manifest `73431db38491f770543880366228a23c993f84d1e8e045f56d83b8a98940cf76`. Prima dell'avvio si verificheranno firma e hash del file scaricato. Nessuna accettazione automatica dei termini di licenza o accesso a un account.
3. **OWASP ZAP 2.17.0**, versione dello scanner usata nel report originale, disponibile tramite `winget` come `ZAP.ZAP`. La versione Windows richiede **Java 17+**; `Microsoft.OpenJDK.17` è disponibile nel catalogo. È uno strumento per replicare/catturare richieste, senza avviare scansioni ampie del target.
4. **Python 3** e **Visual Studio Code** — disponibili via `winget` per strumenti locali/PoC e modifica dei file. Versioni viste nel catalogo oggi: `Python.Python.3.13` 3.13.15 e `Microsoft.VisualStudioCode` 1.141.0. Si installeranno solo se necessari durante la prova, evitando pacchetti superflui.
5. **Browser/Git** — usare quelli già presenti.

Le installazioni dovranno produrre log con comando, versione, esito e, ove possibile, screenshot autentici. Se appare un prompt amministrativo o una richiesta di riavvio, l'utente dovrà autorizzarla/intervenire. Nessun passaggio prevede modifiche al firewall o esposizione del servizio sulla LAN.

## Dopo le installazioni

Verificare `docker version`, `docker info`, `wsl --version`, eventuale `zap -version`, `java -version`, `python --version`. Ottenere la versione/tag/digest di Juice Shop da Lorenzo prima di scegliere l'immagine. Avviare con binding solo `127.0.0.1:3000:3000`, poi documentare ID container, image ID, digest disponibile e risposta HTTP. Non contattare `192.168.1.73:3000`.

## Fonti aggiornate

- Microsoft, Install WSL: https://learn.microsoft.com/en-us/windows/wsl/install
- Docker, Install Docker Desktop on Windows: https://docs.docker.com/desktop/setup/install/windows-install/
- ZAP, Java support: https://www.zaproxy.org/faq/what-versions-of-java-are-supported/
- ZAP, download: https://www.zaproxy.org/download/

Il PDF universitario richiede l'immagine Docker Juice Shop ma non impone Docker Desktop, ZAP, Python, VS Code o versioni specifiche. La preparazione qui descritta segue le preferenze aggiuntive espresse nell'incarico dell'utente.

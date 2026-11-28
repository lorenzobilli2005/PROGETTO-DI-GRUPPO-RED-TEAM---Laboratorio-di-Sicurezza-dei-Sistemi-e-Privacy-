# Installazione e stato del laboratorio

Aggiornato: 15 ottobre 2026 (Europe/Rome). Le installazioni del 14 ottobre erano state approvate dall'utente. Questa sintesi rinvia agli output originali in 06_Logs_Output.

| Componente | Installazione/verifica | Stato raggiunto |
|---|---|---|
| WSL | wsl.exe --install --no-distribution da PowerShell elevato; WSL 3.0.3 e VirtualMachinePlatform installati, poi riavvio eseguito dall'utente | Il primo controllo successivo al riavvio segnalava un errore WSL2. Nessuna riparazione amministrativa ulteriore è stata eseguita in questa sessione. |
| Docker Desktop | Installer ufficiale 4.95.0, SHA-256 confrontato col manifest winget e firma Authenticode valida di Docker Inc.; install --user, exit code 0 | Dopo l'accesso completato dall'utente, docker desktop start --timeout 120 ha terminato con exit code 0. Server Docker Desktop 4.95.0, engine 29.8.2 linux/amd64. |
| Docker CLI | resources\bin\docker.exe | Client 29.8.2. Docker version e docker info hanno raggiunto il server con exit code 0 il 15 ottobre alle 14:13 CEST. |
| Python | winget install --id Python.Python.3.13 --exact --scope user --source winget --accept-source-agreements | 3.13.15; usato per servire la PoC solo su 127.0.0.1:8000. |
| Java | Dipendenza di ZAP installata da winget | Eclipse Temurin JRE 17.0.20.1. |
| OWASP ZAP | winget install --id ZAP.ZAP --exact --source winget --accept-source-agreements | 2.17.0 installato; nessuna nuova scansione del laboratorio è stata avviata. |
| Browser | Chrome ed Edge già presenti; browser in-app usato per la PoC | Lettura cross-origin della pagina pubblica documentata. |

## Errore iniziale e correzione

Il primo docker desktop start --timeout 60, dopo il riavvio, ha terminato con exit code 1 e context deadline exceeded. L'estratto derivato del log Docker host riporta WslVirtualMachinePlatformNotEnabled; il controllo CIM di quel momento mostrava VirtualMachinePlatform con InstallState=1 e Microsoft-Windows-Subsystem-Linux con InstallState=2. Queste osservazioni non dimostrano una causa nel BIOS.

È stato preparato 02_Setup_Ambiente/repair_wsl_features_2026-10-15.ps1. Il primo tentativo di aprire PowerShell elevato ha usato un powershell.exe inesistente nel runtime Codex; il secondo è terminato con Operazione annullata dall'utente nella richiesta UAC. **Lo script non è stato eseguito**: non esiste un transcript di riparazione, non sono state modificate funzionalità Windows da quei tentativi e non c'è stato un secondo riavvio. Dopo che l'utente ha completato l'accesso richiesto da Docker, il nuovo docker desktop start --timeout 120 è riuscito; lo script non è stato necessario. Conserviamo log iniziali e correzione senza riscrivere i fallimenti.

## Immagine storica di Lorenzo

Lo screenshot originale ricevuto da Lorenzo riporta RepoDigests bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e e Created 2026-08-11T05:23:51.224699303Z. Il tag latest nello screenshot identifica solo come la sua macchina etichettava allora l'immagine. Il tag 20.2.0, senza prefisso v, ha restituito not found nel controllo del registro. Si è quindi usato l'identificativo immutabile del report.

Comando eseguito il 15 ottobre alle 14:13 CEST:

    docker image pull bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e

Exit code 0. L'output originale contiene Digest: sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e e Downloaded newer image. Il comando, l'output e lo stderr sono in 06_Logs_Output/docker_pull_digest_2026-10-15.*.

Docker image inspect sullo stesso riferimento, exit code 0, ha restituito:
- Id e RepoDigests uguali al digest storico completo;
- Created 2026-08-11T05:23:51.224699303Z;
- OS/Architecture linux/amd64;
- org.opencontainers.image.version 20.2.0 e revision 5658473.

Il JSON originale è 06_Logs_Output/docker_image_inspect_digest_2026-10-15.json; il riepilogo è docker_image_verification_2026-10-15.txt. Lo screenshot autentico 05_Screenshots/SETUP02_01_Docker_digest_storico.jpg mostra nella GUI Docker Desktop il motore attivo, l'immagine e il prefisso ID 73c53fbf442e. Non mostra il comando né il digest integrale: per quelli valgono gli output CLI conservati.

## Container locale

Comando eseguito il 15 ottobre alle 14:17 CEST:

    docker run --detach --name juice-shop-vapt --publish 127.0.0.1:3000:3000 bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e

Exit code 0, ID container b01e98b8cf0d352f3cb9ff7c3eb9f8e7202206eddde66d56a12fafb742902af8. Docker container inspect registra Image uguale al digest storico e HostIp 127.0.0.1, HostPort 3000; i log applicativi indicano Server listening on port 3000. Nessuna pubblicazione sulla LAN e nessun contatto con l'IP storico 192.168.1.73. Il log di startup registra anche un controllo di raggiungibilità svolto dall'app verso alchemy.com; non è un target dei test dell'assistente. Il pull ha usato il registro Docker. Comando, output, JSON e log di avvio sono in 06_Logs_Output/docker_run_digest_2026-10-15.*, docker_container_inspect_2026-10-15.json e docker_container_startup_2026-10-15.txt.

## File probatori

Installazione: preflight_2026-10-14_v1_formatting_error.txt e v2.txt, install_wsl_2026-10-14.txt, install_docker_2026-10-14.txt, install_python_2026-10-14.txt, install_zap_2026-10-14.txt, docker_pre_reboot_2026-10-14.txt, wsl_status_pre_reboot_utf16_decoded_2026-10-14.txt. Diagnosi e correzione: docker_desktop_start_2026-10-15.*, docker_desktop_failure_excerpt_2026-10-15.txt, post_cancel_readonly_2026-10-15.txt, docker_desktop_start_retry_2026-10-15.*, docker_engine_ready_2026-10-15.txt. Verifica dell'immagine e del container: file citati nelle sezioni precedenti.

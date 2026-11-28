# Verifica documentale del terminale — 16 ottobre 2026

**Fonte primaria:** `VERIFICA_DOCUMENTALE_TERMINALE_2026-10-16.txt`, trascrizione di Windows PowerShell in due segmenti, 10:29:05–10:31:01 e 10:32:08–10:32:25 (Europe/Rome), SHA-256 finale `F5C3E815B9996461A4097F41ADA2469684716EC7960CAE8FDA9986050B826AC4`. È una registrazione testuale dei comandi e dell'output effettivamente acquisito, **non uno screenshot**. Il secondo segmento ripete in sola lettura i due controlli il cui stdout nativo non era apparso nel primo segmento e lo salva anche in file distinti tramite `Tee-Object`.

## Operazioni del 16 ottobre

| Mezzo | Comando o attività | Scopo ed esito visibile nella trascrizione |
| --- | --- | --- |
| Terminale | `Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'` | Data della ripetizione documentale: `2026-10-16 10:29:18 +02:00`. |
| Terminale | `docker version --format '{{.Client.Version}} \| {{.Server.Version}}'` | Ripetizione in sola lettura: client e server `29.8.2`. |
| Terminale | `docker image inspect` sul digest storico di Lorenzo | Ripetizione in sola lettura: `Id` e `RepoDigests` corrispondono al digest `sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e`; `Created` `2026-08-11T05:23:51.224699303Z`, `linux/amd64`, label applicativa `20.2.0`. La prima proiezione ha mostrato vuoti `Id`, `RepoDigests`, `Created`, `Os` e `Architecture`; il comando successivo con `(... \| ConvertFrom-Json)[0]` ha riportato i campi. L'errore iniziale resta nella trascrizione. |
| Terminale | `docker container inspect juice-shop-vapt` | Ripetizione in sola lettura: prima del riavvio documentale il container era `exited`, riferito alla stessa image ID; binding configurato `127.0.0.1:3000`. |
| Terminale | `docker start juice-shop-vapt` | Riavvio dello stesso container locale per questa verifica; non è una nuova installazione o un nuovo `docker run`. La trascrizione non mostra stdout di questo comando. |
| Terminale | `docker ps --filter name=juice-shop-vapt` | Primo comando presente, ma **nessuna riga di risultato è visibile** nel primo segmento della trascrizione. |
| Terminale | `curl.exe -sS -i http://127.0.0.1:3000/rest/user/whoami` | Il primo segmento mostra solo il corpo `{"user":{}}`; header e status HTTP non sono visibili in quel segmento. |
| Terminale | `docker ps --filter name=juice-shop-vapt --format ... \| Tee-Object '.\06_Logs_Output\VERIFICA_DOCKER_PS_2026-10-16.txt'` | Seconda verifica in sola lettura: `juice-shop-vapt \| 73c53fbf442e \| Up 2 minutes \| 127.0.0.1:3000->3000/tcp`. Il valore dell'immagine è abbreviato; il digest integrale è nell'inspect. |
| Terminale | `curl.exe -sS -i http://127.0.0.1:3000/rest/user/whoami \| Tee-Object '.\06_Logs_Output\VERIFICA_WHOAMI_2026-10-16.txt'` | Seconda verifica locale senza autenticazione: `HTTP/1.1 200 OK`, header e corpo `{"user":{}}` sono visibili nel secondo segmento e nel file separato. |
| Terminale | `Get-Content` delle tracce MAN-001 e degli eventi MAN-002 | **Solo rilettura** di file prodotti il 15 ottobre. Nessun nuovo login SQL injection o payload XSS è stato inviato il 16 ottobre. |

## Visualizzazione dei comandi Docker originali

La trascrizione separata `VISUALIZZAZIONE_COMANDI_SETUP_2026-10-16.txt` registra alle **10:33:36–10:34:18 del 16 ottobre** soltanto `Get-Content` su quattro file storici del 15 ottobre. SHA-256 della trascrizione: `315BFE083CCD1F68F9A5F44A73E00057D59CD181875E41B7A179EA6976455799`.

| File storico riletto nel terminale il 16/10 | Operazione originale documentata il 15/10 |
| --- | --- |
| `docker_pull_digest_2026-10-15.command.txt` | `docker image pull` del digest originale di Lorenzo; `Exit code: 0`, esecuzione 14:13:59–14:14:15. |
| `docker_pull_digest_2026-10-15.stdout.txt` (ultime quattro righe) | `Pull complete`, digest `sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e`, `Downloaded newer image`. L'intero output originale resta nel file storico. |
| `docker_run_digest_2026-10-15.command.txt` | `docker run --detach --name juice-shop-vapt --publish 127.0.0.1:3000:3000` con lo stesso digest; `ExitCode: 0`, esecuzione 14:17:33–14:17:34. |
| `docker_run_digest_2026-10-15.output.txt` | ID del container creato: `b01e98b8cf0d352f3cb9ff7c3eb9f8e7202206eddde66d56a12fafb742902af8`. |

**Distinzione temporale:** i comandi di pull e run qui documentati furono eseguiti il **15 ottobre**; il **16 ottobre** i quattro file sono stati semplicemente visualizzati in PowerShell. La trascrizione supplementare non è uno screenshot dell'esecuzione originale e non prova un nuovo pull o un nuovo run.

## Provenienza delle richieste e delle immagini

- **Interfaccia browser, 15 ottobre:** MAN-001 ha inviato `POST /rest/user/login` con email `' OR true--` e password `x`. Richiesta e risposta HTTP catturate dal browser sono in `MAN-001-ui-login.request.txt` e `MAN-001-ui-login.response.redacted.txt`; la risposta pubblica oscura il token. Le schermate di login, identità e amministrazione sono in `05_Screenshots/MAN001_*.jpg`.
- **Interfaccia browser, 15 ottobre:** MAN-002 ha navigato nella ricerca con `<iframe src="javascript:alert('xss')">`; l'evento del dialogo `alert` con messaggio `xss` è in `MAN-002-browser-cdp.json`. `05_Screenshots/MAN002_XSS_IFRAME_AFTER_ALERT.jpg` mostra la pagina dopo la chiusura del dialogo, non il dialogo aperto.
- **Terminale, 16 ottobre:** i comandi `Get-Content` hanno soltanto visualizzato queste tracce preesistenti. La trascrizione del 16 ottobre non è una nuova richiesta di exploitation.

## Screenshot autentici del terminale acquisiti dall'utente

In seguito alla trascrizione testuale, l'utente ha acquisito manualmente quattro screenshot delle finestre PowerShell preparate per la documentazione il **16 ottobre** e li ha allegati alla conversazione. Le copie in `05_Screenshots` sono identiche byte per byte ai PNG allegati in `C:\Users\leona\Pictures\Screenshots`; i file originali non sono stati modificati. L'acquisizione dell'immagine è un intervento umano distinto dall'esecuzione dei comandi e dalla cattura browser del 15 ottobre.

| ID | Screenshot nel progetto (SHA-256) | Che cosa è stato effettivamente visualizzato |
| --- | --- | --- |
| TERM01 | `TERM01_DOCKER_DIGEST_VERSION_2026-10-16.png` — `FC1B0D8D7AE1453377CAFDF5E81CD14B249052A178125CC20D9DA2FE773D0DE8` | `docker version` e ripetizione in sola lettura di `docker image inspect` sul digest originale. Lo screenshot mostra Id, RepoDigests, Created, piattaforma e versione applicativa 20.2.0. Non è la schermata del pull originale. |
| TERM02 | `TERM02_CONTAINER_HTTP_ANON_2026-10-16.png` — `0DC7263003A3887CB60E8DE9124B5AACC4B9D95366E81F336D8C512E60C0D290` | Ripetizione in sola lettura di `docker container inspect`, `docker ps` e GET anonimo `/rest/user/whoami`: `running`, binding `127.0.0.1:3000`, corpo `{"user":{}}` e stato HTTP 200. Non è un login. |
| TERM03 | `TERM03_SQLI_HTTP_REDACTED_2026-10-16.png` — `B11A8728E32612C9647DE55ED458D06094737E49146EAC5D13E5479B40B6EF3D` | `Get-Content` della copia di visualizzazione `MAN-001-ui-login.request.display.redacted.txt` e della risposta `MAN-001-ui-login.response.redacted.txt`, derivate dalla richiesta/risposta browser del 15 ottobre. Payload e HTTP 200 sono visibili; input password e token sono oscurati. **Nessun nuovo POST.** |
| TERM04 | `TERM04_XSS_CDP_EVENT_2026-10-16.png` — `FFB2F1922655C700EE656A3A1BA4BBED1CEF4D0AD3E66F860D0A1719B959494A` | `Get-Content` della traccia browser MAN-002 salvata il 15 ottobre e selezione di URL/payload, eventi HTTP 200 ed evento `Page.javascriptDialogOpening` `alert`/`xss`. Lo screenshot non mostra il dialogo aperto e **non deriva da una nuova esecuzione XSS**. |

La foto originale di Lorenzo, le catture browser MAN001/MAN002 e i quattro PNG del terminale hanno provenienze diverse. Non esiste una cattura del comando `docker image pull` o `docker run` nel momento della loro esecuzione il 15 ottobre; comando e output originali restano nei rispettivi log. Le immagini del 16 ottobre attestano ciò che è visibile in quelle verifiche successive e nella rilettura delle tracce, senza retrodatare i comandi.

**Integrità dei file distinti:** `VERIFICA_DOCKER_PS_2026-10-16.txt` SHA-256 `4D6BFF2E40B4DA00EF03818A7FB77E6F5AC223B84D60C8E04C8E956FF9E645EA`; `VERIFICA_WHOAMI_2026-10-16.txt` SHA-256 `1A051A2AE98DE950FFEA2DF244F498E1C6B5C9D078CDE3D1C97BD069BACE9276`.

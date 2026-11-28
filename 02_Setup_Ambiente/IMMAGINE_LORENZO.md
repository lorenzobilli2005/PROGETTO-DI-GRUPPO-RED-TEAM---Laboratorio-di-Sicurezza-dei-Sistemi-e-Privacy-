# Immagine Docker di Lorenzo — identità e verifica

Aggiornato: 15 ottobre 2026 (Europe/Rome). Questo documento collega lo screenshot ricevuto da Lorenzo alle verifiche del registro, al download locale dell'immagine storica e all'avvio del container. I comandi di download e avvio sono stati eseguiti e i loro output originali sono conservati.

## Fonte ricevuta

- File originale: `01_Report_Lorenzo/2026-10-14-Lorenzo-docker-image-inspect.jpg`.
- SHA-256 del file: `0A78377019F8B0DA1E3580163180E7EBBF2D12DB94EB07C63ACD12E469D908DD`.
- Comando visibile nello screenshot di Lorenzo: `docker image inspect bkimminich/juice-shop`.
- `RepoTags` visibile nell'ambiente di Lorenzo: `bkimminich/juice-shop:latest`. La parola `latest` indica il tag che aveva allora sul suo PC; non identifica il contenuto che il tag serve oggi.
- `Created` visibile: `2026-08-11T05:23:51.224699303Z`.
- `RepoDigests` visibile: **`bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e`**.
- Leonardo ha riferito «20.2.0» come versione di Juice Shop. La schermata di Lorenzo da sola non mostra la versione; l'etichetta OCI della specifica immagine è stata poi verificata come `20.2.0` sia nel registry sia nel `docker image inspect` locale.

## Disponibilità verificata nel registro il 14 ottobre

I controlli seguenti hanno consultato il registro Docker senza scaricare l'immagine nel motore locale:

```text
docker manifest inspect bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e
docker buildx imagetools inspect bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e
```

Entrambi i comandi hanno restituito exit code 0. Il digest risolve a un indice OCI con manifest per `linux/amd64` e `linux/arm64`; sono presenti anche manifest di attestazione. Gli output originali, i comandi, gli orari e gli eventuali errori standard sono conservati in `06_Logs_Output/registry_manifest_2026-10-14.*` e `06_Logs_Output/digest_registry_2026-10-14.*`.

Il controllo separato del tag Docker `bkimminich/juice-shop:20.2.0` ha restituito `not found` (`06_Logs_Output/tag_20.2.0_registry_2026-10-14.*`). Questo risultato riguarda **il tag nel registro**, non conferma né smentisce da solo la versione del software all'interno dell'immagine identificata dal digest.

## Download, verifica e avvio locali del 15 ottobre

Dopo il riavvio c'è stato un primo tentativo non riuscito di ripristino WSL: la richiesta UAC dello script amministrativo è stata annullata e lo script non è stato eseguito. In seguito l'utente ha completato l'accesso richiesto da Docker Desktop; il motore si è avviato e `docker version` ha confermato il server Linux. Il digest storico è stato poi scaricato e ispezionato con exit code 0:

```text
docker image pull bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e
docker image inspect bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e
docker run --detach --name juice-shop-vapt --publish 127.0.0.1:3000:3000 bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e
```

I log originali sono in `06_Logs_Output/docker_pull_digest_2026-10-15.*`, `docker_image_inspect_digest_2026-10-15.json`, `docker_image_verification_2026-10-15.txt`, `docker_run_digest_2026-10-15.*` e `docker_container_inspect_2026-10-15.json`. L'inspect locale riporta `RepoDigests` identico al digest di Lorenzo, `Created=2026-08-11T05:23:51.224699303Z`, `linux/amd64`, versione OCI `20.2.0` e revisione `5658473`. Il container `juice-shop-vapt` usa quel riferimento immutabile ed espone soltanto `127.0.0.1:3000`. Non è stato usato il tag `:latest` attuale.

Lo screenshot autentico `05_Screenshots/SETUP02_01_Docker_digest_storico.jpg` mostra Docker Desktop con motore attivo e prefisso dell'ID immagine `73c53fbf442e`. La GUI non mostra in questa cattura il digest integrale, il comando o la versione: per questi dati fanno fede i log CLI originali sopra. Le verifiche mirate sono documentate in `03_Exploitation`; la Post-Exploitation è stata valutata non applicabile sulla base dei risultati, senza accesso ottenuto.

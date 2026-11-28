# Versione dell'immagine Docker di Lorenzo: 20.2.0 verificata

**Verifica eseguita:** 15 ottobre 2026, ore 14:14 CEST. **Ambito:** sola lettura dei metadati pubblici del registry Docker Hub. Non sono stati scaricati layer dell'immagine, avviati container o eseguiti test sull'applicazione.

## Risultato

La riga `RepoDigests` dello screenshot di Lorenzo indica l'indice OCI `bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e`. Il registry ha restituito HTTP 200 e lo stesso digest nell'header `Docker-Content-Digest`; il SHA-256 del contenuto ricevuto coincide.

Il manifest `linux/amd64` selezionato dall'indice ha digest `sha256:2de55d24fbc5b690ea02e5e0edd08f94b3a43bc99a0c8eb18ecbc869f8c68568`. Il relativo file di configurazione (6.891 byte, digest `sha256:0cec496d878c6855a1c81694c9f91564082f418b84aece87538adb8850d2437e`) contiene:

- `org.opencontainers.image.version`: **`20.2.0`**;
- `org.opencontainers.image.revision`: **`5658473`**;
- `created`: `2026-08-11T05:23:51.224699303Z`.

La [release ufficiale v20.2.0](https://github.com/juice-shop/juice-shop/releases/tag/v20.2.0) riporta la stessa revisione `5658473`. Questo conferma la versione dichiarata dai metadati della **specifica immagine identificata dal digest di Lorenzo**. La data `created` è la data di creazione dell'immagine, non la data in cui Lorenzo l'ha scaricata.

Al momento della verifica, il tag `v20.2.0` del registry puntava a un indice diverso, `sha256:8739101ade29358abb5469ee66ae78e582c97ed0a5543a4ad102e5fa5193526b`. La riproduzione del laboratorio deve quindi riferirsi al digest storico esatto, senza sostituirlo con il tag `v20.2.0` o `latest`.

## Metodo e prove conservate

Comando di verifica eseguito (solo metadati):

```powershell
& 'C:\Users\leona\AppData\Local\Programs\Python\Python313\python.exe' 'C:\Cybersecurity-Project\02_Setup_Ambiente\verifica_versione_registry.py'
```

Lo script richiede un token pubblico al servizio `auth.docker.io` e interroga le URL dell'API del registry riportate in `06_Logs_Output/registry_2026-10-15_verification.json`. Il token resta in memoria e non è salvato nei file. Lo script scarica soltanto i due indici OCI, il manifest `linux/amd64` e il piccolo file di configurazione; verifica gli SHA-256 dei quattro contenuti contro i digest ricevuti. Non richiede i blob dei layer dell'immagine.

File originali delle risposte:

- `06_Logs_Output/registry_2026-10-15_historic_index.json`
- `06_Logs_Output/registry_2026-10-15_linux_amd64_manifest.json`
- `06_Logs_Output/registry_2026-10-15_linux_amd64_config.json`
- `06_Logs_Output/registry_2026-10-15_tag_v20.2.0_index.json`
- `06_Logs_Output/registry_2026-10-15_verification.json` (timestamp, URL richieste, codici HTTP, header non sensibili e SHA-256)

**Limite della prova:** questa specifica interrogazione del registry conferma la versione dichiarata dai metadati e la disponibilità del digest; da sola non prova il download o l'avvio sul PC. Il successivo download e avvio locali sono documentati separatamente in `06_Logs_Output/docker_pull_digest_2026-10-15.*`, `docker_image_inspect_digest_2026-10-15.json`, `docker_run_digest_2026-10-15.*` e `docker_container_inspect_2026-10-15.json`. Le verifiche applicative sono in `03_Exploitation`.

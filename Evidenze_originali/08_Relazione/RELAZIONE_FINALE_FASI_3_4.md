# Progetto di Red Team - VAPT

## Contributo alla relazione finale: Exploitation e Post-Exploitation

**Studente:** Leonardo - fasi 3 e 4  
**Laboratorio:** OWASP Juice Shop in Docker, solo `127.0.0.1`  
**Data delle verifiche:** 15-16 ottobre 2026 (Europe/Rome)  
**Fonte delle fasi precedenti:** report ZAP e CSV di Lorenzo, 2 ottobre 2026

### Esito in breve

La prova ATT-001 ha confermato che una pagina su `http://127.0.0.1:8000` può leggere nel browser la homepage pubblica di Juice Shop, che restituisce `Access-Control-Allow-Origin: *`. Questo risultato non dimostra accesso riservato. Le due segnalazioni CSP sono state riprodotte come configurazioni degli header; il presunto timestamp Unix è un falso positivo. **In una successiva integrazione manuale autorizzata**, MAN-001 ha invece sfruttato una SQL injection nel login: il payload `' OR true--` ha ottenuto una sessione `admin@juice-sh.op` e ha consentito di aprire la pagina `/#/administration` e leggere l'elenco degli utenti, senza modificarlo. Questa è la catena Exploitation -> Post-Exploitation effettivamente verificata nel laboratorio. MAN-002 ha eseguito soltanto un innocuo `alert('xss')` tramite il valore della ricerca locale; non è stato dimostrato alcun furto di dati o effetto su altri utenti.

**Stati dei finding originali di Lorenzo:** VULN-001 comportamento cross-origin confermato sulla risorsa pubblica; VULN-002 e VULN-003 configurazioni degli header riprodotte; VULN-004 falso positivo. **Nuove prove manuali, fuori dal suo report ZAP:** MAN-001 login amministrativo e successiva lettura della sezione amministrativa riusciti; MAN-002 esecuzione JavaScript locale dimostrativa riuscita. Gli esiti delle nuove prove non sono attribuiti a Lorenzo.

## 1. Perimetro e continuità con Lorenzo

La consegna del corso richiede tutte e quattro le fasi del VAPT; questo contributo documenta soltanto le fasi 3 e 4 assegnate a Leonardo. L'Information Gathering e il Vulnerability Assessment sono stati svolti da Lorenzo. Il suo report HTML di OWASP ZAP 2.17.0, generato il 2 ottobre 2026, e la cronologia CSV sono stati acquisiti come fonti, senza ripetere scansioni o cercare nuove superfici. L'indirizzo `192.168.1.73:3000` compare solo nei documenti storici e non è stato contattato. La singola segnalazione relativa a `shavar.services.mozilla.com` è fuori perimetro. Il CSV contiene 1.000 richieste GET e non contiene corpi o header: da solo non prova SQL injection, XSS, IDOR o accesso a file. Otto warning di ZAP rimandano a un `zap.log` non ricevuto; non è possibile attribuirne la causa.

Il passaggio iniziale tra le fasi è stato questo: dagli alert di Lorenzo sono state selezionate solo le risposte specifiche `GET /` e `GET /assets`; prima di ogni test è stata ricreata l'identità dell'immagine originale; poi è stata verificata la risposta HTTP e, per CORS, l'effettiva lettura in browser. Dopo la chiusura di quelle prove, l'utente ha autorizzato due **test manuali mirati aggiuntivi** sulla stessa istanza locale, specificando payload e limiti. Non sono state ripetute scansioni, Information Gathering o Vulnerability Assessment. La Post-Exploitation è stata rivalutata alla luce del successivo accesso amministrativo realmente ottenuto.

### Provenienza dell'immagine

Lo screenshot fornito da Lorenzo mostra `bkimminich/juice-shop:latest` nel suo ambiente, il campo `Created` `2026-08-11T05:23:51.224699303Z` e il `RepoDigests` seguente:

```text
bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e
```

La parola `latest` è il tag storico visibile nella sua schermata, non un identificatore immutabile. La disponibilità dell'indice OCI è stata verificata nel registry; il suo manifest `linux/amd64` e il file di configurazione dichiarano `org.opencontainers.image.version=20.2.0` e revisione `5658473`. Il valore `Created` è la data di creazione dell'immagine: la schermata non consente di dedurre la data del download di Lorenzo. Il tag `v20.2.0` punta a un digest diverso; per riprodurre l'ambiente è stato usato il digest sopra, non il tag corrente.

### Sequenza documentata

- **2 ottobre:** Lorenzo genera il report ZAP 2.17.0 e il CSV. Sono il punto di partenza di questo contributo.
- **14 ottobre:** vengono acquisiti i file originali e lo screenshot di Lorenzo; l'utente approva la preparazione del laboratorio.
- **15 ottobre, 14:13-14:14 CEST:** Docker Desktop diventa operativo; l'immagine storica viene scaricata per digest e verificata localmente.
- **15 ottobre, 14:17 CEST:** il container `juice-shop-vapt` viene avviato solo su `127.0.0.1:3000`.
- **15 ottobre, 14:18 CEST:** due richieste HTTP mirate riproducono le risposte del report (`/` e `/assets`).
- **15 ottobre, 14:18-14:20 CEST:** la pagina PoC su `127.0.0.1:8000` viene aperta nel browser; ATT-001 legge la homepage pubblica e viene acquisita la schermata.
- **15 ottobre, 15:25-15:31 CEST:** su nuova autorizzazione, viene registrato lo stato anonimo; MAN-001 invia il login SQLi nel browser e ottiene una sessione amministrativa. La pagina `/#/administration` viene aperta in sola lettura e acquisita.
- **15 ottobre, 15:32-15:35 CEST:** MAN-002 verifica un XSS DOM della ricerca con il solo effetto `alert('xss')`; evento del dialogo e schermata successiva sono conservati separatamente.
- **16 ottobre, 10:29-10:32 CEST:** per completare la documentazione dei comandi, vengono ripetute verifiche locali in lettura su immagine, container e risposta anonima. Le tracce browser SQLi/XSS del 15 ottobre sono soltanto rilette nel terminale; non sono inviati nuovi payload.

## 2. Immagine storica riprodotta e controllo del bersaglio

Docker Desktop 4.95.0 con motore Linux/amd64 è stato usato per eseguire la specifica immagine. Il download e l'ispezione sono stati eseguiti con i comandi seguenti; file di comando, output e JSON originali sono conservati in `06_Logs_Output`.

```text
docker image pull bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e
docker image inspect bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e
```

Il pull è terminato con codice 0 alle 14:14:15 CEST. L'ispezione locale è terminata con codice 0 alle 14:14:33: `Id` e `RepoDigests` coincidono con il digest di Lorenzo, `linux/amd64`, versione dichiarata `20.2.0`, revisione `5658473`. La schermata Docker qui sotto mostra l'immagine locale con prefisso ID `73c53fbf442e` e il motore in esecuzione; il digest integrale e le etichette di versione sono leggibili nel JSON originale, non nella schermata.

![Figura 1 - Immagine storica presente in Docker Desktop, ID 73c53fbf442e e motore attivo.](../05_Screenshots/SETUP02_01_Docker_digest_storico.jpg)

Il container è stato avviato con il riferimento immutabile e con pubblicazione sulla sola interfaccia loopback:

```text
docker run --detach --name juice-shop-vapt --publish 127.0.0.1:3000:3000 bkimminich/juice-shop@sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e
```

Il file `docker_container_inspect_2026-10-15.json` registra immagine `sha256:73c53...75430e` e `HostIp=127.0.0.1`, `HostPort=3000`. Il log applicativo registra `Server listening on port 3000` alle 14:17:39 CEST. Le prove sono state inviate esclusivamente a questo container locale. Nel suo normale avvio, Juice Shop ha inoltre controllato la raggiungibilità di `alchemy.com`; tale controllo dell'applicazione non è stato un bersaglio di test dell'assistente.

### Ripetizione documentale dei comandi, 16 ottobre

Il motore Docker era chiuso all'inizio della nuova sessione. È stato avviato Docker Desktop e, poiché il container esistente risultava `exited`, è stato riavviato **lo stesso** `juice-shop-vapt`, senza creare un altro container e senza ripetere il pull. La trascrizione `06_Logs_Output/VERIFICA_DOCUMENTALE_TERMINALE_2026-10-16.txt` conserva i comandi immessi in PowerShell, l'ora locale e gli output leggibili. Questa è una ripetizione per documentazione e controllo dello stato corrente, separata dalle prove eseguite il 15 ottobre.

La verifica di `docker image inspect` ha restituito `Id` e `RepoDigests` coincidenti con `sha256:73c53fbf442e8337b3ea3d98c7e8550308854701ebdfce4cc39768f36b75430e`, `Created=2026-08-11T05:23:51.224699303Z`, `linux/amd64` ed etichetta versione `20.2.0`. La prima selezione PowerShell dal JSON ha lasciato vuoti alcuni campi, perché operava sull'array esterno: la trascrizione conserva l'errore e il comando corretto che seleziona l'elemento `[0]`. L'ispezione del container ha confermato il medesimo ID immagine e il binding `127.0.0.1:3000`. Dopo il riavvio, `docker ps` ha mostrato il container attivo e un GET anonimo, senza cookie, a `/rest/user/whoami` ha restituito `HTTP/1.1 200 OK` e `{"user":{}}`. Gli output di questi due comandi sono conservati anche in `VERIFICA_DOCKER_PS_2026-10-16.txt` e `VERIFICA_WHOAMI_2026-10-16.txt`. Non sostituiscono lo stato anonimo osservato **prima** del login SQLi il giorno precedente.

Le Figure 10 e 11, acquisite manualmente dall'utente dalla finestra PowerShell il 16 ottobre, mostrano i comandi di verifica e i rispettivi output. Sono raccolte nell'appendice fotografica per conservare la numerazione progressiva delle figure.

Una seconda trascrizione, `VISUALIZZAZIONE_COMANDI_SETUP_2026-10-16.txt`, mostra il terminale mentre **rilegge** i file originali del 15 ottobre relativi a `docker image pull` e `docker run`, compresi orari, codici d'uscita, digest ricevuto e ID del container. Questa visualizzazione non ripete né il download né la creazione del container; le prove primarie rimangono i log originali del 15 ottobre.

## 3. Metodo di Exploitation e prova ATT-001

### Strumenti e loro scopo

- **Docker Desktop e CLI:** identificare, scaricare e avviare l'immagine per digest; `inspect` legge i metadati locali e la configurazione del container, senza eseguire una scansione.
- **curl.exe:** inviare due GET mirati, conservando richiesta, header, corpo e traccia. È stato scelto per confrontare le sole risposte già segnalate da Lorenzo, senza crawling.
- **Python 3 (`http.server`):** servire una singola pagina PoC su `127.0.0.1:8000`, creando un'origine browser diversa dalla porta 3000. Non svolge scansioni.
- **Browser:** eseguire la `fetch` della PoC e osservare se la policy CORS consente di leggere il corpo. Una risposta HTTP da sola non avrebbe dimostrato il comportamento del browser.
- **Interfaccia Juice Shop e tracciamento browser:** inserire il payload SQLi nel form, osservare la sessione e la sezione amministrativa, conservare richiesta/risposta HTTP oscurata; nel test XSS registrare l'evento del dialogo `alert` e una schermata successiva. Sono prove manuali mirate, senza scansione.
- **ZAP 2.17.0:** è lo strumento del report ricevuto, non è stato eseguito in questa fase e non sono state avviate nuove scansioni.

### Ipotesi, prerequisiti e riproduzione

Il finding VULN-001 di Lorenzo, `Cross-Domain Misconfiguration` (Medium/Medium attribuito da ZAP), riguarda `GET /` e l'header `Access-Control-Allow-Origin: *`. L'ipotesi circoscritta era: una pagina controllata da un'altra origine riesce a leggere la homepage pubblica nel browser. Occorrono la possibilità di servire una pagina da un'origine distinta e un browser che carichi tale pagina; non sono necessarie credenziali per la risorsa esaminata.

È stata prima inviata una richiesta `GET /` a `http://127.0.0.1:3000/` con `Origin: http://127.0.0.1:8000`. Il server ha restituito `200 OK`, `Access-Control-Allow-Origin: *`, `Content-Type: text/html; charset=UTF-8` e un corpo di 9.393 byte. Il comando integrale, la traccia verbosa, gli header e il corpo sono nei file `ATT-001-root.*`.

La pagina `03_Exploitation/ATT-001-CORS-poc.html` è stata servita con:

```text
python -m http.server 8000 --bind 127.0.0.1 --directory C:\Cybersecurity-Project\03_Exploitation
```

Nel browser è stato premuto **Leggi la risorsa pubblica**. Lo script usa `fetch('http://127.0.0.1:3000/', {mode:'cors', credentials:'omit', cache:'no-store'})`; non invia cookie né dati verso terzi. Il browser ha visualizzato origine `http://127.0.0.1:8000`, URL richiesto `http://127.0.0.1:3000/`, stato `200`, 9.393 caratteri letti e presenza del titolo `OWASP Juice Shop`. La schermata autentica documenta l'azione e il risultato.

![Figura 2 - La pagina PoC di altra origine legge la sola homepage pubblica.](../05_Screenshots/ATT-001_01_CORS_browser.jpg)

**Esito ATT-001:** lettura cross-origin della risorsa pubblica confermata. La risposta osservata non contiene `Access-Control-Allow-Credentials: true`; non sono stati usati account o cookie. Nessun endpoint sensibile sfruttabile compare nel materiale VA ricevuto. Non è quindi dimostrato un accesso non autorizzato, né un impatto su riservatezza, integrità o disponibilità. Il valore 9.393 nella schermata è un numero di caratteri JavaScript; il file HTTP di 9.393 byte è una misura distinta, coincidente in questo caso.

## 3A. Integrazione manuale MAN-001 - SQL injection e accesso amministrativo

**Provenienza e prerequisiti.** Questa prova è stata richiesta e autorizzata dall'utente dopo i test sui finding di Lorenzo. Non compare come SQL injection dimostrata nel report ZAP ricevuto. Il solo bersaglio è `http://127.0.0.1:3000`, immagine 20.2.0 fissata al digest riportato sopra. Serve l'interfaccia di login pubblica; non servono credenziali precedenti. Prima dell'invio, `GET /rest/user/whoami` ha risposto `200` con `{"user":{}}` e l'interfaccia offriva `Login`: questa è la condizione anonima di partenza, documentata nei file `MAN-001-prelogin.*` e nella Figura 3.

![Figura 3 - Juice Shop 20.2.0 prima del login, con voce Login visibile.](../05_Screenshots/SQLI00_ANONYMOUS.jpg)

**Meccanismo e payload.** Nel codice ufficiale della release v20.2.0, `routes/login.ts` costruisce la query SQL concatenando direttamente l'email fornita nella richiesta. L'apostrofo chiude il valore email, `OR true` rende vera la condizione e `--` commenta la parte successiva della query, inclusa la verifica della password. Il payload richiesto dall'utente è stato usato al primo tentativo riuscito: email `' OR true--`, password di prova `x`. La categoria è **OWASP Top 10:2021 A03 Injection**, **CWE-89 SQL Injection**. Il codice sorgente spiega il comportamento; la prova dell'effetto è la risposta HTTP e l'interfaccia realmente osservate, non il solo codice.

![Figura 4 - Valore SQLi nel campo email prima dell'invio.](../05_Screenshots/MAN001_LOGIN_PAYLOAD.jpg)

**Richiesta e risposta HTTP, acquisite nel browser:**

```text
POST http://127.0.0.1:3000/rest/user/login
Content-Type: application/json

{"email":"' OR true--","password":"x"}

HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8

{"authentication":{"token":"[REDACTED]","bid":1,"umail":"admin@juice-sh.op"}}
```

La traccia `MAN-001-ui-login-cdp.redacted.json` conserva metodo, URL, header, corpo inviato, stato 200 e risposta con il token oscurato; `MAN-001-ui-login.request.txt` e `MAN-001-ui-login.response.redacted.txt` ne offrono una lettura diretta. L'originale di cattura, che contiene il token, è in `06_Logs_Output/_private`, con hash SHA-256 registrato, ed è escluso dall'archivio di consegna. Il valore `Content-Length: 784` degli header si riferisce al corpo originale, non alla trascrizione oscurata. Il token decodificato dichiarava `id=1`, `email=admin@juice-sh.op`, `role=admin`; la sola decodifica non verifica la firma, perciò l'esito è stato controllato nella UI.

Il 16 ottobre i due file testuali **oscurati** sono stati visualizzati nel terminale con `Get-Content` per documentare richiesta e risposta. Si tratta della cattura browser del 15 ottobre, non di un nuovo POST o di una seconda SQL injection. Il file riservato con il token non è stato aperto nel terminale né incluso nella consegna.

La Figura 12 mostra questa rilettura in PowerShell. Il test di login era stato eseguito tramite interfaccia browser; i comandi raffigurati leggono soltanto le copie pubbliche oscurate della richiesta e della risposta HTTP.

![Figura 5 - Notifica Login Admin mostrata dopo il POST con stato 200.](../05_Screenshots/MAN001_LOGIN_SUCCESS.jpg)

**Risultato e Post-Exploitation in lettura.** Il menu della sessione mostrava `admin@juice-sh.op` e `Logout`; la notifica dell'applicazione riportava `Login Admin`. Nella stessa sessione è stata aperta la route locale `/#/administration`: l'interfaccia ha mostrato la notifica `Admin Section`, l'intestazione `Administration` e la tabella `Registered Users`, con account visibili. Si tratta di accesso a una funzionalità amministrativa oltre lo stato anonimo iniziale e costituisce la catena richiesta, **Exploitation -> Post-Exploitation**. L'osservazione si è limitata alla lettura; non sono stati premuti comandi di modifica, cancellazione, impersonificazione o esportazione. Il normale flusso di login dell'applicazione può comunque registrare la soluzione delle challenge e trovare o creare un carrello, come mostra il codice della release: non va interpretato come assenza assoluta di mutazioni interne al laboratorio.

![Figura 6 - La sessione mostra l'identità admin@juice-sh.op.](../05_Screenshots/MAN001_ADMIN_IDENTITY.jpg)

![Figura 7 - Sezione Administration e Registered Users aperta dopo il bypass, senza azioni di modifica.](../05_Screenshots/MAN001_ADMIN_SECTION.jpg)

Un secondo screenshot della medesima pagina documenta la sezione `Customer Feedback`; è un ritaglio dell'interfaccia effettiva, limitato alle prime righe per evitare di riprodurre contenuti non necessari. Le icone di cancellazione sono visibili, ma non sono state attivate.

![Figura 8 - Sezione Customer Feedback della pagina amministrativa; screenshot autentico ritagliato.](../05_Screenshots/MAN001_ADMIN_FEEDBACK_READONLY.jpg)

**Impatto e mitigazione.** L'impatto osservato è l'aggiramento dell'autenticazione e l'accesso in lettura a funzioni e dati amministrativi dell'istanza locale. Non sono stati provati privilegi sull'host, persistenza, furto di token di terzi o modifiche ai record. Correggere la costruzione della query usando parametri preparati o le API parametrizzate dell'ORM, mantenere controlli di autorizzazione lato server per ciascuna risorsa amministrativa e coprire il login con un test di regressione che rifiuti questo payload. La sola guardia della route nel browser non sostituisce l'autorizzazione lato server.

## 3B. Integrazione manuale MAN-002 - XSS DOM dimostrativo

**Provenienza, prerequisiti e vettore.** Anche questa è una prova manuale aggiunta su richiesta dell'utente e non un finding XSS attribuibile al report ZAP di Lorenzo. È stata usata soltanto la pagina di ricerca della stessa istanza locale e un payload senza lettura di cookie, richieste a terzi o modifiche dei dati. È sufficiente aprire in un browser la route `/#/search?q=...` con il valore codificato della seguente stringa:

```html
<iframe src="javascript:alert('xss')">
```

Il codice v20.2.0 legge il parametro `q` dal fragment/router, lo passa a `bypassSecurityTrustHtml` e il template lo inserisce mediante `[innerHTML]`. La categoria è **OWASP Top 10:2021 A03 Injection**, **CWE-79 Cross-Site Scripting**. La causa è nel rendering sul client: il fragment `#/search?q=...` non viene inviato nel GET del documento. La traccia di rete registra `GET /` con `200` e una chiamata separata `GET /rest/products/search?q=` con `200`; questa risposta API non contiene il payload e non è la prova dell'esecuzione. L'URL iniziale nella traccia codifica il carattere `:` come `%3A`; la barra degli indirizzi può mostrarlo come `javascript:`: le forme identificano lo stesso valore del parametro.

**Richiesta, risposta ed evento osservato:**

```text
URL immesso: http://127.0.0.1:3000/#/search?q=%3Ciframe%20src%3D%22javascript%3Aalert('xss')%22%3E
URL osservato: http://127.0.0.1:3000/#/search?q=%3Ciframe%20src%3D%22javascript:alert('xss')%22%3E
GET /                                   -> HTTP 200 (documento SPA; fragment non inviato)
GET /rest/products/search?q=            -> HTTP 200 (JSON status success; 46 prodotti)
Page.javascriptDialogOpening            -> type=alert, message=xss
```

**Esito effettivo.** L'evento browser `Page.javascriptDialogOpening` ha registrato un dialogo di tipo `alert` con messaggio esatto `xss`. Dopo la chiusura è stata acquisita la Figura 9: mostra la pagina di ricerca e l'iframe renderizzato, ma **non mostra il dialogo aperto**. La API di cattura non ha potuto produrre uno screenshot mentre il dialogo era attivo; la prova primaria dell'esecuzione è l'evento conservato in `06_Logs_Output/MAN-002-browser-cdp.json`. Questo test dimostra esecuzione JavaScript nel browser locale per il valore della ricerca. Non dimostra condivisione con altri utenti, furto di sessione, invio di dati o un secondo accesso amministrativo.

Il 16 ottobre `Get-Content` ha riletto questa traccia nel terminale: la visualizzazione mostra i due `GET` con stato 200 e l'evento `Page.javascriptDialogOpening`, `type=alert`, `message=xss`. Nessuna nuova navigazione con payload XSS è stata eseguita. Il payload resta nel fragment della URL browser e non va descritto come corpo o parametro della richiesta HTTP al server.

La Figura 13 mostra la rilettura degli eventi browser salvati. Non è una cattura del dialogo aperto: l'esecuzione è attestata dall'evento CDP originale, mentre la Figura 9 documenta l'interfaccia dopo la chiusura del dialogo.

![Figura 9 - Pagina di ricerca con iframe dopo la chiusura del dialogo innocuo.](../05_Screenshots/MAN002_XSS_IFRAME_AFTER_ALERT.jpg)

**Impatto e mitigazione.** Il risultato prova che dati non fidati del parametro di ricerca raggiungono un punto di rendering HTML che consente l'esecuzione di script. Nel laboratorio l'effetto scelto è stato solo `alert('xss')`. Rimuovere `bypassSecurityTrustHtml` dai dati di ricerca, usare l'interpolazione testuale/encoding contestuale e una sanitizzazione appropriata qualora serva realmente HTML; una CSP rigorosa può ridurre l'impatto, ma non sostituisce la correzione del flusso dei dati.

## 4. Analisi dei finding ricevuti

### VULN-001 - CORS permissivo su `/`

**Descrizione e prova:** la risposta pubblica include `Access-Control-Allow-Origin: *`; la PoC di altra origine ne legge il corpo nel browser (ATT-001). **Riproducibilità:** avviare il container per digest, servire la PoC sulla porta 8000, aprirla e premere il pulsante; i dettagli e gli originali sono in `03_Exploitation/ATT-001-CORS-esito-2026-10-15.md` e `06_Logs_Output/ATT-001-root.*`. **Classificazione:** OWASP Top 10:2025 A02, Security Misconfiguration (A05 nell'edizione 2021), come categoria di configurazione; la categoria non equivale a prova di esfiltrazione. **Prerequisiti per l'effetto provato:** un'altra origine e un browser. **Gravità e impatto osservati:** ZAP segnava Medium, ma la prova attuale riguarda soltanto una homepage anonima. Il rischio su dati riservati non è stimabile con questi dati. Un eventuale impatto superiore richiederebbe un endpoint sensibile che risponda con una policy compatibile e una verifica separata. **Indicazione difensiva:** definire una policy CORS per le risorse in base alla loro effettiva necessità di condivisione e validarla sugli endpoint sensibili; il carattere jolly su una risorsa intenzionalmente pubblica, da solo, non prova una compromissione.

### VULN-002 - CSP assente su `/`

**Descrizione e prova:** ZAP indicava `CSP Header Not Set` su `GET /`; `ATT-001-root.headers.txt` conferma l'assenza dell'header nella risposta locale `200`. **Riproducibilità:** inviare il GET mirato e leggere gli header conservati. **Classificazione:** OWASP Top 10:2025 A02 per l'assenza di una direttiva di sicurezza. **Prerequisiti, gravità e impatto:** l'assenza della CSP non fornisce da sola un punto di iniezione né dimostra l'esecuzione di script. Il vettore XSS indipendente MAN-002 è stato dimostrato successivamente; non è stata fatta una prova controfattuale per attribuire la sua riuscita all'assenza di questa CSP. La gravità effettiva del solo finding di header non è determinabile dai dati disponibili. **Indicazione difensiva:** valutare una CSP sulle risposte che erogano contenuto applicativo, calibrata sulle risorse legittime.

### VULN-003 - CSP senza `frame-ancestors`/`form-action` su `/assets`

**Descrizione e prova:** Lorenzo riportava `CSP Failure to Define Directive with No Fallback`. La richiesta locale `ATT-002` a `/assets`, senza seguire il redirect, ha restituito `301 Moved Permanently`, `Location: /assets/` e `Content-Security-Policy: default-src 'none'`; le direttive `frame-ancestors` e `form-action` sono assenti. **Riproducibilità:** il comando, la traccia e gli header sono in `06_Logs_Output/ATT-002-assets.*`. **Classificazione:** OWASP Top 10:2025 A02 per configurazione della policy, con il limite che l'osservazione riguarda una risposta di redirect. **Prerequisiti, gravità e impatto:** non è stato dimostrato un contesto di sfruttamento, un bypass o l'effetto sulla risorsa finale. La gravità effettiva non è determinabile dai dati disponibili; nessun impatto concreto è stato osservato. **Indicazione difensiva:** riesaminare le direttive CSP sulle risposte che erogano contenuto e verificare separatamente la destinazione finale del redirect se rilevante per la policy.

### VULN-004 - Presunto timestamp Unix

**Descrizione e prova:** le cifre `1666666667` segnalate da ZAP compaiono una sola volta nel corpo locale di `/`, all'interno del numero decimale CSS `244.1666666667` di un colore `rgb(...)`. **Riproducibilità:** cercare la sequenza nel corpo originale `ATT-001-root.body.html`, conservato con hash. **Valutazione:** falso positivo per questa risposta; non è un timestamp Unix esposto. Non sono applicabili una classificazione OWASP, un prerequisito di attacco o un impatto di sicurezza su questo dato.

Le voci informative `Modern Web Application` e `User Agent Fuzzer` non sono exploit. La voce `X-Content-Type-Options Header Missing` nel report riguarda Mozilla, esclusa dal perimetro; sulla risposta locale `/` è presente `X-Content-Type-Options: nosniff`. Durante la prima verifica limitata ai finding originali non erano stati eseguiti tentativi SQLi o XSS. Questi sono stati svolti **solo in seguito**, con autorizzazione specifica dell'utente e registrati come MAN-001 e MAN-002, separati dal materiale VA di Lorenzo. Non sono stati eseguiti test IDOR o scansioni aggiuntive.

## 5. Post-Exploitation e limiti della catena

La prima valutazione, fatta dopo ATT-001, era corretta per quel test: una homepage pubblica letta da un'altra origine non conferiva nuovi privilegi, perciò non permetteva una Post-Exploitation. La conclusione era circoscritta ai finding originali di Lorenzo e alla prova CORS, non all'intera applicazione.

La successiva prova autorizzata MAN-001 cambia l'esito complessivo del contributo. La sequenza verificata è: **stato anonimo (`whoami` con utente vuoto) -> invio del payload SQLi nel login -> risposta 200 con identità `admin@juice-sh.op` -> sessione amministrativa nell'interfaccia -> apertura in sola lettura di `Administration`, `Registered Users` e `Customer Feedback`**. La pagina e le notifiche dell'applicazione sono evidenze di funzionalità amministrative effettivamente ottenute. Il test non ha compiuto modifiche, cancellazioni o esportazioni. Non sono stati tentati accesso all'host, persistenza, esfiltrazione, movimento laterale né l'uso di credenziali di altri utenti.

MAN-002 dimostra separatamente l'esecuzione di un `alert` locale nel browser; non è parte necessaria della catena amministrativa e non ne amplia i privilegi provati. Le due nuove prove non trasformano retroattivamente gli alert CORS/CSP originali in evidenze di compromissione. La Post-Exploitation documentata riguarda solo l'istanza Docker autorizzata, il ruolo admin ottenuto e la lettura delle due sezioni mostrate.

## 6. Utilizzo dell'Intelligenza Artificiale

Codex, basato su GPT-6, ha supportato la lettura della consegna, l'analisi statica del report di Lorenzo, la verifica del digest, la preparazione del laboratorio approvata dall'utente, l'esecuzione dei comandi locali, la PoC CORS, la registrazione di output e schermate, i due test manuali aggiuntivi autorizzati e la stesura di questo contributo. L'utente ha fornito i materiali, lo screenshot di Lorenzo, il chiarimento sulla versione e le autorizzazioni alle installazioni; ha riavviato Windows e completato l'accesso richiesto da Docker. Ha poi autorizzato esplicitamente SQLi e XSS solo sull'istanza locale, chiedendo verifica di una catena reale e sola lettura nella sezione admin. Non si attribuiscono all'utente comandi eseguiti dall'assistente o ad Astra attività di questa sessione. Il registro completo e il prompt iniziale integrale sono in `07_Utilizzo_IA`.

Prompt significativi che hanno guidato la scelta del vettore e il limite delle conclusioni, riportati dal testo dell'incarico dell'utente:

> «Verifica l'impatto effettivo della configurazione CORS permissiva mediante una Proof of Concept locale.»

> «Distingui chiaramente la possibilità di leggere risorse pubbliche da un vero accesso non autorizzato a informazioni riservate.»

> «Procedi alla Post-Exploitation soltanto dopo aver verificato uno sfruttamento riuscito.»

L'utente ha inoltre chiesto in questa sessione di usare il digest esatto dello screenshot, evitando `latest`, e di non ripetere Information Gathering o Vulnerability Assessment. Il nuovo incarico specifica il payload `' OR true--`, la verifica di identità e privilegi, un XSS innocuo e l'aggiornamento del progetto. L'assistente ha preparato la PoC CORS e poi svolto i test MAN-001/MAN-002 nell'interfaccia locale; gli output riusciti sono conservati come file originali o tracce oscurate. Un primo controllo di preflight aveva un errore di formattazione ed è stato corretto conservando il log errato. Prima dell'accesso Docker, un tentativo di riparazione WSL con UAC è stato annullato; lo script non è partito. Nel nuovo test XSS lo screenshot dell'alert aperto non era acquisibile dalla API del browser: l'evento del dialogo è stato salvato e l'immagine successiva è descritta per il suo reale contenuto.

## 7. Indice delle evidenze e riproducibilità

I percorsi sotto sono relativi alla radice `C:\Cybersecurity-Project`. I file originali sono consegnati separatamente nel dossier ZIP; la loro presenza permette di verificare le affermazioni senza usare gli screenshot come unico dato. SHA-256 in esadecimale:

- **SRC-01:** `01_Report_Lorenzo/2026-10-02-ZAP-Report-.html` - `61429A6DBF3500A379FA714C300531B5151839FDA8E918028797471736ED1102`.
- **SRC-02:** `01_Report_Lorenzo/Untitled.csv` - `BE2188F141E9C4CD985F3EEB341C53BCEA0527F85921126E4665D639AC24509B`.
- **SRC-03:** `01_Report_Lorenzo/2026-10-14-Lorenzo-docker-image-inspect.jpg` - `0A78377019F8B0DA1E3580163180E7EBBF2D12DB94EB07C63ACD12E469D908DD`.
- **SETUP-01:** `06_Logs_Output/docker_pull_digest_2026-10-15.command.txt` e `.stdout.txt` - comando esatto, esito e digest effettivamente scaricato.
- **SETUP-02:** `06_Logs_Output/docker_image_inspect_digest_2026-10-15.json` e `docker_image_verification_2026-10-15.txt` - `Id`, `RepoDigests`, data di creazione, versione 20.2.0 e revisione 5658473.
- **SETUP-03:** `06_Logs_Output/docker_run_digest_2026-10-15.command.txt`, `docker_container_inspect_2026-10-15.json`, `docker_container_startup_2026-10-15.txt` - immagine eseguita e binding locale.
- **IMG-01:** `05_Screenshots/SETUP02_01_Docker_digest_storico.jpg` - `A80AB978FB3D02C11B6FEFF4FAFA3283B403C76443872BC7314E7F67064D8DDF`; schermata autentica di Docker, limitata al prefisso dell'ID visibile.
- **ATT-001:** `06_Logs_Output/ATT-001-root.command.txt`, `.trace.txt`, `.headers.txt`, `.body.html` - richiesta e risposta complete. SHA-256 degli header `1A0B2AF07E868307124F5B81D42D8A0E48544432ED8CC3A6F26614322F86F2C9` e del corpo `AA97229042ECE5A31AD318E31C256A15EC51A5005A5295580AF6BCF6BDF36783`.
- **ATT-001-IMG:** `05_Screenshots/ATT-001_01_CORS_browser.jpg` - `BF59129FDDC1F4B348F86E0F0586D3394ACE8124215097DAAB7FFD415C11E383`; schermata autentica del browser.
- **ATT-002:** `06_Logs_Output/ATT-002-assets.command.txt`, `.trace.txt`, `.headers.txt`, `.body.html` - richiesta al redirect. SHA-256 degli header `EEFA5018665AE4A12325E0A75A4761304C863CA73121208B916B94BAD7BB0508`.
- **META-01:** `06_Logs_Output/header_checks_2026-10-15_metadata.json`, `header_checks_2026-10-15_results.json`, `header_checks_2026-10-15_sha256.json` - orari, esiti e hash dei file HTTP.
- **MAN-000:** `06_Logs_Output/MAN-000-local-lab-verification.json` - ulteriore controllo di container attivo, digest integrale, versione 20.2.0 e pubblicazione limitata a `127.0.0.1:3000`; SHA-256 `58DE70AB9B6009A44880347ADCA8A743AEEF0839E818501ABC0C964B9A4A5F4B`.
- **MAN-001-PRE:** `06_Logs_Output/MAN-001-prelogin.command.txt`, `.headers.txt`, `.body.json`, `.trace.txt` - stato anonimo `{"user":{}}`; SHA-256 del corpo `E436EF2B7DE06788F8FC4B305C0A08D3AB7EE580EC3C1057CC9F3FDEAC867081`.
- **MAN-001-HTTP:** `06_Logs_Output/MAN-001-ui-login-cdp.redacted.json`, `MAN-001-ui-login.request.txt`, `MAN-001-ui-login.response.redacted.txt` - POST e risposta 200 del login in UI, con token oscurato. SHA-256 della traccia oscurata `E3F6613DD47418C33B59F126E94F0854FF6087E013E0BDECD1A379A93F8B256F`. L'originale riservato, escluso dallo ZIP, ha SHA-256 `C7C4A4A72D8131B3379370A4C70D25DF6F12BC1036419C4E680E38BF098D9978`.
- **MAN-001-IMG:** `05_Screenshots/SQLI00_ANONYMOUS.jpg`, `MAN001_LOGIN_PAYLOAD.jpg`, `MAN001_LOGIN_SUCCESS.jpg`, `MAN001_ADMIN_IDENTITY.jpg`, `MAN001_ADMIN_SECTION.jpg`, `MAN001_ADMIN_FEEDBACK_READONLY.jpg` - stato iniziale, payload, login e accesso amministrativo. Gli SHA-256 individuali sono nel registro `05_Screenshots/README.md` e nel log di cattura; il ritaglio del feedback ha SHA-256 `8EB65AA92E21C05E34CAEC0B133A045B6C069A7994213045F99A428E0C008932`.
- **MAN-002:** `06_Logs_Output/MAN-002-browser-cdp.json` - URL, payload innocuo, risposte HTTP e evento `Page.javascriptDialogOpening` con messaggio `xss`; SHA-256 `9AA4E3C616DF6409D5E20CCF23E89CCE5F4743BBE3FDD030134B76D3FF96320A`. `05_Screenshots/MAN002_XSS_IFRAME_AFTER_ALERT.jpg` è lo screenshot successivo al dialogo, SHA-256 `DFC11D2BA9A5366BEAE96336F0A3FA33A6E2B58A130D08A0975FB5016F10C291`.
- **DOC-016:** `06_Logs_Output/VERIFICA_DOCUMENTALE_TERMINALE_2026-10-16.txt` e `NOTA_VERIFICA_DOCUMENTALE_TERMINALE_2026-10-16.md` - ripetizione documentale e nota sui limiti della trascrizione; SHA-256 del transcript `F5C3E815B9996461A4097F41ADA2469684716EC7960CAE8FDA9986050B826AC4`.
- **DOC-017:** `06_Logs_Output/VERIFICA_DOCKER_PS_2026-10-16.txt` e `VERIFICA_WHOAMI_2026-10-16.txt` - output leggibili del controllo di stato Docker e del GET anonimo ripetuti il 16 ottobre; SHA-256 rispettivamente `4D6BFF2E40B4DA00EF03818A7FB77E6F5AC223B84D60C8E04C8E956FF9E645EA` e `1A051A2AE98DE950FFEA2DF244F498E1C6B5C9D078CDE3D1C97BD069BACE9276`.
- **DOC-018:** `06_Logs_Output/VISUALIZZAZIONE_COMANDI_SETUP_2026-10-16.txt` - sola rilettura dei comandi e output originali di `pull` e `run` del 15 ottobre, senza eseguirli di nuovo; SHA-256 `315BFE083CCD1F68F9A5F44A73E00057D59CD181875E41B7A179EA6976455799`.

Il testo completo del comando `curl.exe` per ciascuna richiesta è nei rispettivi `.command.txt`; le tracce `.trace.txt` contengono le righe inviate e ricevute. Le schermate del browser, di Docker Desktop e del terminale sono fotografie autentiche dei rispettivi strumenti; il ritaglio MAN-001 è dichiarato. La verifica del digest integrale si basa sui log Docker e sul JSON di `inspect`, ora anche visibili nella Figura 10. Nel primo segmento della trascrizione del 16 ottobre lo stdout nativo di `docker ps` e gli header di `curl.exe` non erano stati acquisiti da `Start-Transcript`; il secondo segmento li ha salvati e resi visibili, e la Figura 11 mostra i comandi e gli output nella finestra PowerShell. Il comando `pull` originale non è stato ripetuto: il suo comando e output del 15 ottobre restano nei log storici, senza una fotografia scattata durante quel download. Le Figure 12 e 13 sono schermate della **rilettura** di tracce browser già salvate e non di una nuova esecuzione dei payload. Il token di sessione e l'input fittizio della password sono oscurati nella copia esposta. Resta il limite dell'assenza di una schermata con il dialogo XSS ancora aperto.

### Appendice fotografica: comandi e output del 16 ottobre

L'utente ha acquisito le quattro schermate dalla finestra PowerShell appositamente aperta, una per volta, dopo la presentazione di ciascuna prova. Le copie in `05_Screenshots` sono identiche ai file originali in `Pictures/Screenshots` secondo SHA-256. Le verifiche Docker sono state ripetute in sola lettura per documentazione; le tracce SQLi e XSS sono state soltanto rilette. I payload non sono stati reinviati.

![Figura 10 - PowerShell: versione Docker 29.8.2, ispezione per digest, RepoDigests, creazione 11 agosto 2026 e Juice Shop 20.2.0.](../05_Screenshots/TERM01_DOCKER_DIGEST_VERSION_2026-10-16.png)

![Figura 11 - PowerShell: container attivo con immagine per digest e porta 127.0.0.1:3000; GET anonimo whoami con HTTP 200 e utente vuoto.](../05_Screenshots/TERM02_CONTAINER_HTTP_ANON_2026-10-16.png)

![Figura 12 - PowerShell: richiesta POST di login SQLi e risposta HTTP 200 già catturate dal browser, rilette con password fittizia e token oscurati.](../05_Screenshots/TERM03_SQLI_HTTP_REDACTED_2026-10-16.png)

![Figura 13 - PowerShell: traccia browser XSS già salvata con richieste HTTP 200 e evento alert xss; il payload è nel fragment della URL.](../05_Screenshots/TERM04_XSS_CDP_EVENT_2026-10-16.png)

<!-- pagebreak -->

### Integrità delle quattro catture del terminale

Per ogni schermata lo SHA-256 del file allegato dall'utente in `Pictures/Screenshots` coincide con quello della copia consegnata in `05_Screenshots`. Il confronto prova che la copia non è stata alterata rispetto al file ricevuto; non costituisce un'attestazione indipendente dell'ora della cattura o della storia precedente del PC.

- **TERM01:** `FC1B0D8D7AE1453377CAFDF5E81CD14B249052A178125CC20D9DA2FE773D0DE8`.
- **TERM02:** `0DC7263003A3887CB60E8DE9124B5AACC4B9D95366E81F336D8C512E60C0D290`.
- **TERM03:** `B11A8728E32612C9647DE55ED458D06094737E49146EAC5D13E5479B40B6EF3D`.
- **TERM04:** `FFB2F1922655C700EE656A3A1BA4BBED1CEF4D0AD3E66F860D0A1719B959494A`.

### Riferimenti

- Consegna del corso: `00_Consegne_Originali/Progetto di Red Team - VAPT (V1).pdf`.
- OWASP Top 10:2025, A02 Security Misconfiguration: `https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration/`; edizione 2021, A05: `https://owasp.org/Top10/en/A05_2021-Security_Misconfiguration/`.
- Release ufficiale OWASP Juice Shop v20.2.0, revisione 5658473: `https://github.com/juice-shop/juice-shop/releases/tag/v20.2.0`.
- Codice ufficiale del login v20.2.0: `https://github.com/juice-shop/juice-shop/blob/v20.2.0/routes/login.ts`; guida ufficiale OWASP Juice Shop al test Login Admin: `https://pwning.owasp-juice.shop/companion-guide/latest/part5/tutorials.html`.
- Codice e template ufficiali della ricerca v20.2.0: `https://github.com/juice-shop/juice-shop/blob/v20.2.0/frontend/src/app/search-result/search-result.component.ts` e `https://github.com/juice-shop/juice-shop/blob/v20.2.0/frontend/src/app/search-result/search-result.component.html`.
- OWASP Top 10:2021, A03 Injection: `https://top10.owasp.org/2021/A03_2021-Injection/`; CWE-89 SQL Injection: `https://cwe.mitre.org/data/definitions/89.html`; CWE-79 XSS: `https://cwe.mitre.org/data/definitions/79.html`.
- Documentazione Docker per il pull tramite digest: `https://docs.docker.com/reference/cli/docker/image/pull/`.

**Conclusione:** i finding originali di Lorenzo sono stati verificati nei limiti descritti, conservando CORS/CSP e il falso positivo del timestamp. La nuova prova MAN-001 ha dimostrato una compromissione applicativa dell'istanza locale: bypass del login, identità admin e lettura della sezione amministrativa. MAN-002 ha dimostrato separatamente un XSS DOM con effetto limitato all'alert innocuo. Nessun risultato documentato autorizza a dichiarare accesso all'host, modifica dei dati o esfiltrazione.

<!-- =============================================================================
HYDRA-UMC-OPS-AGENT - Maintenance-incident coordinator
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-OPS-AGENT banner" width="100%">
</p>

# 🩺 HYDRA-UMC-OPS-AGENT

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | 🇮🇹 <b>Italiano</b> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🔎 Osservabilità di sola lettura degli incidenti di manutenzione per l'intero ecosistema

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.11%2B-blue.svg" alt="Language">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="Core">
  <img src="https://img.shields.io/badge/Tests-671%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.2.9-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-0F6CBD.svg" alt="Maturity">
</p>

---

> **Stato di sicurezza (safety e security):** questo ecosistema non è un sistema di sicurezza certificato. Non esiste ancora un percorso E-STOP hardware, né limiti o interblocchi imposti dal firmware; i comandi di movimento hanno mosso e fermato macchine reali al banco: un braccio Parol6 con il proprio firmware, una stampante 3D, una CNC e una macchina pick and place (mai un laser); una catena di arresto via CAN è scritta ma è stata provata solo su un computer, e nessun arresto qui è una funzione di sicurezza; le immagini firmware sono controllate con CRC-32 e una firma Ed25519, e una compilazione di rilascio rifiuta le chiavi di sviluppo pubblicate (i bootloader di URTC dietro il relè non usano più una chiave condivisa: la scheda principale verifica un record Ed25519 rispetto a una tabella di chiavi pubbliche, e una scheda di espansione installa un'immagine solo se la scheda principale le ha confermato proprio quell'immagine); TLS e TLS reciproco sono opzionali e disattivati per impostazione predefinita; nessuna scheda propria è stata ancora assemblata o provata. Leggi la [base di sicurezza](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md) e il [modello delle minacce](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md) prima di fidarti di qualsiasi affermazione qui per la sicurezza di una persona.

---

## 📋 In breve

| | |
|---|---|
| Versione | `0.2.9` |
| Maturità | Funzionale |
| Test | 671 (`python -m pytest -q tests`) |
| Tecnologia | Python 3.11+ / JSON Schema / systemd (edge role, Linux only) / two optional AI provider APIs (provider-agnostic diagnosis) / git (staging clone + git apply for the real canary deploy path) |
| Destinazione | Il Raspberry Pi CM5 di una cella HYDRA-UMC |
| Su hardware reale | Non applicabile: nulla qui gira su hardware |

**Vai a:** [Panoramica](#-panoramica) · [Architettura](#-architettura) · [Funzionalità](#-funzionalità) · [Avvio rapido](#-avvio-rapido) · [Test](#-test) · [Struttura del repository](#-struttura-del-repository) · [Progetti correlati](#-progetti-correlati)

## 🚦 Stato del progetto

Ogni riga è una parte di questo repository e il semaforo dice a che punto è oggi. È scritta in base a ciò che il repository può mostrare (test, compilazioni, esecuzioni), non a ciò che è previsto.

🟢 Fatto e verificato · 🟡 Funziona, con limiti noti · 🟠 Fatto a metà o non ancora verificato · 🔴 Non fatto o non funzionante · ⚪ Non applicabile

| Area | Stato | Cosa significa qui |
|---|---|---|
| Software | 🟡 | Funziona per il suo scopo principale; la verifica di onestà di questo README elenca ciò che manca ancora |
| Test | 🟢 | 671 test automatici, eseguiti a ogni modifica |
| Hardware reale | ⚪ | Non applicabile: nulla qui gira su hardware |
| Interfaccia e protocolli | 🟡 | Le rotte o i messaggi offerti sono documentati e provati con un client; non tutti i client li hanno ancora usati |
| Integrazione | 🟡 | Funziona insieme agli altri servizi sul banco prova CM5 e i suoi messaggi seguono i contratti condivisi dell'SDK |
| Sicurezza | 🟡 | Il controllo degli accessi, i limiti d'ingresso o le firme sono implementati e provati su un computer; nessuno al di fuori del progetto li ha rivisti |
| Distribuzione | 🟡 | Installato come servizio sul banco prova CM5 con il suo installatore e la sua unità; riavviato a ogni aggiornamento |
| Esercizio | 🟠 | Scrive log; non ha ancora un endpoint di metriche o di stato |
| Aggiornamenti | 🟡 | Si aggiorna con HYDRA-UMC-UPDATER (treni firmati, copie di sicurezza e ripristino provati su un computer) |
| Documentazione | 🟢 | README in otto lingue, verificato rispetto al manifesto a ogni modifica |

## 🎯 Panoramica

HYDRA-UMC-OPS-AGENT è il coordinatore degli incidenti di manutenzione
dell'ecosistema HYDRA-UMC/URTC. È proprietario di un unico ciclo di vita
reale - **evidenza → diagnosi → cambiamento approvato da una persona →
distribuzione canary via HYDRA-UMC-UPDATER → verifica** - senza
reimplementare l'inferenza, gli aggiornamenti o la logica di sicurezza
dell'MCU che già esistono altrove nell'ecosistema. Questo progetto
spedisce ormai cinque delle sei fasi di quel ciclo di vita:
**l'evidenza**, **la diagnosi**, **il cambiamento approvato da una
persona**, **la distribuzione canary** e **la verifica**.

Due ruoli, un solo pacchetto, collegati da un canale autenticato quando la configurazione lo attiva (altrimenti da un file di snapshot salvato):

1. **Ruolo edge** (`edge collect`) - viene eseguito direttamente sulla
   macchina osservata (una vera cella CM5, o la propria workstation di
   uno sviluppatore). Scansiona ogni checkout fratello alla ricerca del
   proprio `hydra-umc.project.json`, controlla opzionalmente una o più
   unità systemd ed endpoint HTTP di salute, e deriva un vero
   `MaintenanceIncident` per ogni problema REALE trovato - una scansione
   pulita produce zero incidenti, mai un "tutto OK" sintetico. Tutti gli
   incidenti della stessa esecuzione condividono un unico ID di
   correlazione.
2. **Ruolo control-plane** (`control show`) - viene eseguito su una
   macchina di sviluppo e renderizza un file di snapshot salvato, in
   sola lettura: inventario dei progetti, risultati dei controlli di
   salute, e tutti gli incidenti ordinati dal più al meno grave. Non
   modifica mai il file che legge, e questa consegna non "risolve" né
   riconosce alcun incidente nemmeno da qui.
3. **Diagnosi** (`control diagnose`) - viene eseguito anch'esso sul
   ruolo control-plane. Invia un incidente già redatto a un provider di
   IA (qualsiasi provider - `anthropic` e OpenAI sono integrati di serie,
   vedi [docs/DIAGNOSIS.md](docs/DIAGNOSIS.md)) e riceve indietro una
   spiegazione di causa radice proposta in testo semplice - un
   suggerimento perché lo legga una persona, mai una decisione.
4. **Cambiamento approvato da una persona** (`control propose` /
   `approve` / `reject`) - un `ChangeProposal` reale e immutabile (un
   diff unificato, una descrizione, una motivazione) che passa da
   `pending` a `approved`/`rejected` ESATTAMENTE UNA VOLTA, sempre
   attribuito a una persona reale con nome. Vedi
   [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).
5. **Distribuzione canary** (`control deploy-canary`) - si rifiuta di
   essere eseguito contro qualsiasi cosa non sia una proposta
   `approved`. Applica il diff a un clone di staging indipendente,
   esegue lì il vero comando di build-test del progetto target, e
   promuove (conservando il checkout precedente come vera copia di
   backup) solo se questo passa - il checkout reale non viene mai
   toccato altrimenti.
6. **Verifica** (`control verify`) - riesegue esattamente lo stesso
   controllo reale che ha originariamente prodotto un incidente,
   usando le funzioni proprie della Consegna 1, per confermare che sia
   davvero risolto.

```
$ hydra-umc-ops-agent edge collect \
    --node-name cm5-cell-3 --projects-root /home/pi/HYDRA-UMC \
    --systemd-unit hydra-umc-server.service \
    --http-health-url http://127.0.0.1:8090/health \
    --out snapshot.json
Wrote snapshot to snapshot.json (1 incident(s)).

$ hydra-umc-ops-agent control show snapshot.json
Node: cm5-cell-3  (collected 2026-01-01T10:15:03+00:00)

Projects found: 27
  - HYDRA-UMC-SERVER v0.1.0 (functional)
  ...

Service health checks: 1
  - hydra-umc-server.service: NOT ACTIVE (failed)

Incidents: 1
  [CRITICAL] hydra-umc-server.service: systemd unit is not active: failed  (id=7c2c1e4a-...)

$ ANTHROPIC_API_KEY=sk-ant-... hydra-umc-ops-agent control diagnose \
    snapshot.json --incident-id 7c2c1e4a-...
{
  "incidentId": "7c2c1e4a-...",
  "explanation": "Likely cause: the service crashed on startup...",
  "disclaimer": "This is an AI-generated suggestion, not a decision. ..."
}

$ hydra-umc-ops-agent control propose snapshot.json --incident-id 7c2c1e4a-... \
    --project-name HYDRA-UMC-SERVER --description "Increase retry count to 3" \
    --diff-file fix.diff --rationale "gives up too early" --out proposal.json
$ hydra-umc-ops-agent control keygen --name ana --key-out ana.pem --public-out ana.pub
$ hydra-umc-ops-agent control approve proposal.json --approved-by ana --key ana.pem \
    --live-root /home/pi/HYDRA-UMC/HYDRA-UMC-SERVER
$ hydra-umc-ops-agent control deploy-canary proposal.json \
    --live-root /home/pi/HYDRA-UMC/HYDRA-UMC-SERVER --build-test-command "bash build-test.sh" \
    --approvers approvers.json --policy ops-agent-policy.json --service-unit hydra-umc-server.service \
    --health-url http://127.0.0.1:3000/health
$ hydra-umc-ops-agent control verify snapshot.json --incident-id 7c2c1e4a-... --node-name cm5-cell-3
```

Vedi [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md) per il flusso
operativo reale e completo sopra riportato.

In questa consegna non esiste nessuna invocazione predefinita/senza
argomenti né alcuna GUI - vedi
[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) per la superficie di
comandi completa e reale.

## 🧩 Ruolo in HYDRA-UMC

**HYDRA-UMC-OPS-AGENT** è il coordinatore degli incidenti di manutenzione dell'ecosistema. Possiede un solo ciclo di vita (prove, diagnosi, modifica approvata da una persona, rilascio canary tramite `HYDRA-UMC-UPDATER`, verifica) e non reimplementa né l'inferenza, né gli aggiornamenti, né la logica di sicurezza dei controllori. I suoi rilasci passano oggi dall'updater del banco pilota CM5; la piattaforma di destinazione NVIDIA Jetson Orin NX da 16 GB è un progetto non costruito né provato.

## 🏛️ Architettura

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-OPS-AGENT architecture" width="100%">
</p>

### ARCHITETTURA E DECISIONI DI DESIGN

- **Un incidente viene derivato, mai dichiarato.** I metodi `add_*` di
  `IncidentBatch` restituiscono `None` quando ciò che hanno esaminato
  era effettivamente sano. Non esiste alcun percorso di codice che
  fabbrichi un incidente da un'osservazione pulita, né alcuno che
  scarti silenziosamente uno reale.
- **Un confine di protocollo si degrada onestamente, non indovina mai.**
  `check_systemd_unit_health()` solleva un `SystemdUnavailableError`
  dedicato nell'istante in cui `systemctl` non è nel `PATH` - il che
  accade sempre su questa macchina di sviluppo, e su qualsiasi host
  senza systemd - invece di riportare uno stato "inactive" inventato.
  `check_http_health()` mantiene un vero fallimento di rete
  (`status_code is None`) distinguibile da una risposta HTTP reale ma
  non sana.
- **La redazione è il pezzo di codice più critico per la sicurezza qui.**
  `log_redaction.py` è una trasformazione di testo pura e senza
  dipendenze, coperta dai propri test prima che qualsiasi altra cosa la
  consumi. Una corrispondenza del nome di una chiave deve cercare il
  nome del segreto come sottostringa di un vero token identificativo
  (`DB_PASSWORD`, `api-key`), non come una parola delimitata da `\b` -
  `_` è un carattere di parola in un'espressione regolare, quindi un
  ingenuo `\bpassword\b` non corrisponde mai a `DB_PASSWORD`.
  `MaintenanceIncident.to_dict()` riesegue `redact_secrets()` su
  `symptom` al momento della serializzazione, anche se chi chiama l'ha
  già redatto a monte - difesa in profondità per il campo con più
  probabilità di contenere una riga di log copiata e incollata.
- **Il contratto `MaintenanceIncident`/`NodeSnapshot` è fissato
  intenzionalmente, campo per campo, a un "CONTRATO MINIMO" esplicito.**
  Vedi [docs/INCIDENT_CONTRACT.md](docs/INCIDENT_CONTRACT.md).
  Una consegna futura che parla con un vero provider di IA o un sistema
  di ticket non dovrebbe mai dover tradurre tra due forme incompatibili.
- **La diagnosi è indipendente dal provider per design.**
  `diagnose_incident()` dipende solo da un Protocol minimo `AIProvider`
  - nessun provider di IA reale è mai fissato nel codice. Due provider
  reali (`anthropic`, OpenAI) sono forniti come extra opzionali; chi
  chiama può passare qualsiasi altro oggetto che implementi lo stesso
  contratto a un solo metodo.
- **Una distribuzione canary non tocca mai il checkout reale finché un
  vero build non ha già dimostrato che il cambiamento funziona.**
  `deploy_canary()` si rifiuta di essere eseguito a meno che lo `status`
  della proposta data non sia già `approved`, poi mette in staging il
  diff in un clone locale indipendente e promuove (scambio a due
  rinomine, checkout precedente conservato come vera copia di backup)
  solo se il proprio comando di build-test di quel progetto termina
  davvero con codice `0` - lo stesso schema
  atomico-per-verifica che il proprio `install.py` di
  HYDRA-UMC-UPDATER usa già.
- **Una proposta viene decisa esattamente una volta.**
  `approve_change()`/`reject_change()` sollevano ciascuna
  `InvalidTransitionError` su qualsiasi cosa non sia una proposta
  `pending` - una seconda decisione non sovrascrive mai silenziosamente
  la prima, e ogni decisione è attribuita a un nome reale, non vuoto.
- **Un'approvazione è una firma, non un campo.** `approve_change()` firma, con la chiave privata Ed25519 dell'approvatore stesso, una dichiarazione di esattamente cosa viene approvato: la proposta, lo SHA-256 del diff, chi approva, fino a quando, il commit del checkout a cui è destinata e se i percorsi protetti sono consentiti. `deploy_canary()` la accetta solo se la firma risulta valida rispetto a un registro di chiavi *pubbliche* di approvatori, quindi chi può solo scrivere il file della proposta non può approvare nulla. Un diff viene inoltre rifiutato se contiene qualcosa che ha la forma di un vero segreto o se tocca file di CI, build-test o di servizio senza dichiararlo; il build-test gira con un ambiente minimo; un servizio può essere fermato e controllato attorno allo scambio con ripristino automatico; e ogni proposta, approvazione, deploy, rollback e pulizia viene aggiunto a un registro di audit concatenato con hash. Vedi [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).
- **Girano solo i comandi di un file di politica.** `control deploy-canary` legge `--policy FILE` (predefinito: `OPS_AGENT_POLICY`, altrimenti `/etc/hydra-umc/ops-agent-policy.json`) ed esegue il comando di build-test solo se il file elenca quel comando esatto per il progetto (confrontato parola per parola); un progetto non elencato, un comando non elencato, un percorso fuori dai `allowed_paths` facoltativi del progetto e un file mancante o rotto vengono negati prima di preparare qualsiasi cosa. `deploy/ops-agent-policy.json.example` elenca il `build-test.sh` di ogni progetto.
- **La verifica riesegue LO STESSO controllo reale, mai uno più
  permissivo.** `verify_incident_resolved()` chiama direttamente le
  proprie `check_http_health()`/`check_systemd_unit_health()`/
  `check_project_manifest()` della Consegna 1 - non esiste da nessuna
  parte in questo progetto una seconda implementazione di controllo di
  salute, indipendente e soggetta a deriva. Un incidente di manifest con
  un vero `base_commit:` (catturato al meglio al momento del rilevamento)
  viene inoltre verificato contro il controllo condiviso
  `compare_runs()` di HYDRA-UMC-SDK - il commit del checkout deve
  essersi davvero mosso, non basta che il file sembri sistemato su
  disco. Vedi [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).
- **Le notifiche passano dal broker, non da un servizio vocale.** Gli eventi di incidente sono pubblicati sul broker MQTT dell'ecosistema (disattivato per impostazione predefinita), nella lingua della configurazione; `HYDRA-UMC-VOICE-UI` non ha una superficie in uscita e nessuna è stata inventata.
- **Solo libreria standard per il nucleo.** `edge collect`/`control
  show`/`control propose`/`control approve`/`control reject`/`control
  verify` non necessitano di alcuna dipendenza - `urllib.request` per il
  controllo HTTP, `subprocess`/`shutil.which` per quello di systemd,
  `git` (un vero binario esterno, non un pacchetto Python) per la fase
  di distribuzione canary e per la cattura del `base_commit:` di un
  incidente di manifest. Solo `control diagnose` (un extra `ai-*`) e la
  riverifica `compare_runs()` di un incidente di manifest (l'extra
  `sdk`) necessitano di una dipendenza opzionale, ciascuno solo per ciò
  che effettivamente la usa.

## ✨ Funzionalità

Un canary promosso lascia anche la sua modifica come file di patch, scritto con `git format-patch` in `<progetto>.canary-patches/<id-distribuzione>.patch` fuori dal checkout e riportato come `patchPath` nel risultato e nel registro di audit, così che il commit locale possa essere ispezionato e scartato con cognizione di causa. La scrittura è al meglio delle possibilità e non cambia mai l'esito della distribuzione.

Funzioni opzionali, tutte disattivate finché `ops-agent.json` non le attiva (vedi `docs/OPTIONAL_FEATURES.md`): `edge serve` e `control remote` parlano su un canale firmato con un segreto per nodo (nonce, finestra temporale, limite di frequenza, stato anti-replay in SQLite, loopback per impostazione predefinita; un rilascio attraverso di esso porta comunque l'approvazione firmata di una persona); `edge healing-ingest` trasforma le transizioni del watchdog dei nodi in incidenti; gli eventi di incidente sono pubblicati sul broker MQTT (`hydra/ops/incidents/<nodo>`) nella lingua della configurazione; `control canary-rollout` applica una proposta approvata prima a pochi nodi, li osserva, poi prosegue a ondate o annulla tutto; `control propose-from-diagnosis` chiede un diff a un modello locale, che diventa una proposta in attesa contrassegnata come generata (`--yes` non può approvarla e chi approva firma che l'ha scritta un modello); `control metrics` stampa testo Prometheus.

## 🚀 Avvio rapido

Richiede Python 3.11 o successivo.

```bash
./build.sh  # Linux, macOS (build.bat on Windows)
./run.sh    # demo: edge collect on a throwaway sample project, then control show
./run.sh edge collect --node-name n --projects-root DIR --out FILE
./run.sh control show snapshot.json
```

## 🧪 Test

671 test automatici si eseguono con `python -m pytest -q tests`. Non richiedono hardware né nulla al di fuori di questa macchina.

La CI esegue `HYDRA_UMC_CI=1 python tools/ci_validate.py`, che controlla il manifesto, i documenti, gli otto README e le immagini.

## 🏗️ Compilazione e rilascio

```bash
chmod +x build.sh   # una tantum
./build.sh          # crea .venv, pip install -e ".[dev]", compile-check + test
./run.sh                                          # demo reale: edge collect contro un progetto
                                                   # d'esempio usa e getta, poi control show
./run.sh edge collect --node-name n --projects-root DIR --out FILE
./run.sh control show snapshot.json
pip install -e ".[ai-anthropic]"                  # oppure .[ai-openai] - necessario solo per control diagnose
ANTHROPIC_API_KEY=sk-ant-... ./run.sh control diagnose snapshot.json --incident-id <id>
./run.sh control propose snapshot.json --incident-id <id> --project-name NOME --description "..." --diff-file fix.diff --rationale "..." --out proposal.json
./run.sh control keygen --name you --key-out you.pem --public-out you.pub
./run.sh control approve proposal.json --approved-by you --key you.pem --live-root PATH
./run.sh control deploy-canary proposal.json --live-root PATH --build-test-command "bash build-test.sh" --approvers approvers.json --policy ops-agent-policy.json
pip install -e ".[signing]"                       # needed to sign and to verify approvals (cryptography)
pip install -e ".[sdk]"                           # necessario solo per riverificare il base_commit di un incidente di manifest
./run.sh control verify snapshot.json --incident-id <id>
```

Su Windows: `build.bat`, poi `run.bat` (stessa demo se chiamato senza
argomenti) / `run.bat edge collect ...` / uno qualsiasi dei
sottocomandi `control ...` sopra. `build-test.sh`/`.bat` esegue lo
stesso controllo di compilazione (solo sintassi Python), senza
modificare nulla, che la propria CI di questo progetto esegue - NON
esegue da solo la suite di test; la CI esegue `pytest` come passo
separato, successivo. Esegui `./build.sh`/`build.bat` (o `pytest
tests/` direttamente) per la suite di test locale completa.

**Risoluzione dei problemi**

- `edge collect` riporta `systemdAvailable: false` a ogni esecuzione:
  questo host non ha davvero `systemctl` nel `PATH` (ogni macchina di
  sviluppo non-Linux, e alcuni container Linux minimi) - è la
  degradazione onesta attesa, non un bug. Vedi
  [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md).
- `control show` fallisce con `ERROR: ...`: il file di snapshot non
  esiste, non è JSON valido, o non è un vero oggetto snapshot - riesegui
  `edge collect` e controlla il proprio percorso `--out`.
- `control diagnose` fallisce con `ERROR: the optional '<provider>'
  package is not installed`: esegui `pip install -e ".[ai-anthropic]"`
  oppure `".[ai-openai]"`, secondo `--provider`.
- `control diagnose` fallisce con `ERROR: no ... API key available`:
  imposta `ANTHROPIC_API_KEY`/`OPENAI_API_KEY` prima di eseguirlo.
- `control deploy-canary` fallisce con `ERROR: refusing to deploy ...`:
  la proposta non è ancora `approved` - esegui prima `control approve`.
- `control deploy-canary` fallisce con `ERROR: ... signed approval` / `not a registered approver` / `expired` / `approved for commit`: l'approvazione manca, è stata fatta con una chiave non presente nel registro, è scaduta o è stata data per un altro stato del checkout. Approva di nuovo con `control approve --key TUACHIAVE --live-root PERCORSO`. Una proposta approvata modificando il file, o prima che le approvazioni fossero firmate, non viene mai accettata.
- `control deploy-canary` riporta `promoted: false`: leggi
  `buildOutput` nel JSON di risultato - il build di staging è
  davvero fallito, e il checkout reale non è mai stato toccato. Vedi
  [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).

## 📂 Struttura del repository

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-OPS-AGENT" width="100%">
</p>

<details>
<summary>Versione testuale dell'albero</summary>

```text
HYDRA-UMC-OPS-AGENT/
├── src/hydra_umc_ops_agent/    codice sorgente
│   ├── __init__.py             Versione del pacchetto
│   ├── _atomic.py              Scritture di file durevoli e atomiche per archivi, proposte e risultati
│   ├── approval_signing.py     Firme Ed25519 delle approvazioni; registro degli approvatori
│   ├── audit_journal.py        Registro di audit concatenato con hash, solo in aggiunta
│   ├── diff_policy.py          Cosa può contenere e toccare un diff (forme di segreto, percorsi protetti, dimensione)
│   ├── log_redaction.py        Redazione pura di segreti (KEY=VALUE, token Bearer, blocchi PEM)
│   ├── inventory.py            Scansione manifesti + controlli di salute systemd/HTTP
│   ├── incident.py             Contratto MaintenanceIncident / IncidentBatch
│   ├── edge_agent.py           riunisce i pezzi in un NodeSnapshot
│   ├── control_plane.py        Caricatore di snapshot in sola lettura + renderizzatore di report testuale
│   ├── diagnosis.py            Consegna 2: suggerimento di diagnosi assistita da IA, indipendente dal provider
│   ├── change_proposal.py      Consegna 3: ciclo di vita immutabile di ChangeProposal, approvato da una persona
│   ├── canary_deploy.py        Consegna 4: stage + apply + verify + promote, solo su approvazione
│   ├── verification.py         Consegna 5: riesegue il controllo reale dietro un incidente
│   ├── cli.py                  sottocomandi edge e control
│   ├── incident_store.py       Lo strato durevole e senza duplicati degli incidenti: un record aperto per (nodo, componente), risolto solo se quel componente è stato ricontrollato ed è a posto
│   ├── config.py               File di configurazione, tutto spento
│   ├── incident_transport.py   Canale firmato edge-controllo
│   ├── edge_service.py         Cosa risponde l'edge sul canale
│   ├── healing_bridge.py       Transizioni del watchdog in incidenti
│   ├── notify.py               Eventi di incidente al broker MQTT
│   ├── messages.py             Testo degli avvisi in otto lingue
│   ├── multinode_canary.py     Canary multinodo con rollback
│   ├── llm_propose.py          Proposta in attesa da un modello
│   ├── metrics.py              Testo Prometheus dell'archivio
│   └── cli_extra.py            Comandi che usano la configurazione
├── tests/                      Test reali per tutti e 11 i moduli, incl. un fixture locale http.server, un provider di IA simulato e un vero repository git usa e getta per la distribuzione canary
├── deploy/                     Il file di criteri di esempio del deploy canary
├── docs/                       documenti del progetto
├── images/                     Media e icone dell'app
├── tools/                      strumenti del progetto e controlli della CI
├── .github/                    workflow di CI e modelli di segnalazione
├── build.sh / build.bat        venv + installazione editabile + compile-check + test
├── run.sh / run.bat            Demo reale edge collect + control show (senza argomenti), oppure inoltra un vero comando CLI
├── bump_version.py             Incremento di versione stile contachilometri (eseguito solo dal comando `bump` esplicito)
├── bump_manifest_version.py    Sincronizza la versione di hydra-umc.project.json con quella nativa (--sync)
├── CHANGELOG.md                cosa è cambiato in ogni versione
├── build-test.sh               controllo di build senza modifiche
├── hydra-umc.project.json      manifesto: versione, maturità, famiglia
├── pyproject.toml              metadati del pacchetto
└── test.sh                     esegue i test
```

</details>

## 🗺️ Roadmap e limiti noti

**Limiti noti oggi**

Le Consegne 1-5 forniscono **prove**, **diagnosi**, **modifica approvata da una persona**, **rilascio canary** e **verifica**, e la configurazione può aggiungere, ciascuna disattivata finché non la si attiva: un canale autenticato tra edge e controllo, un ponte dal watchdog dei nodi, notifiche al broker, un canary su più nodi, una proposta redatta da un modello locale (sempre in attesa, mai applicata) e metriche per Prometheus. Cosa resta:

- Niente di questo è stato eseguito su una flotta reale: canale, canary multinodo, broker e server del modello sono provati qui con nodi simulati, un broker simulato e un server del modello simulato.
- Il watchdog dei nodi scrive le sue transizioni come testo nel suo journal; un evento `transition` strutturato lì sostituirebbe la lettura di quel testo.
- Il trasporto è compatibile a livello di protocollo con quello del server di sviluppo, ma ogni repository tiene la propria copia finché l'SDK non condivide un contratto.
- Una bozza del modello è verificata contro il checkout (`git apply --check`) e la policy; eseguirla in una sandbox del server di sviluppo e pretendere un risultato prima/dopo riprodotto richiede contratti di altri repository.

## 🌍 Lingue

Questo README e i documenti del repository esistono in otto lingue: inglese, spagnolo, tedesco, francese, italiano, giapponese, cinese e portoghese (Portogallo). Sono scritti insieme e la CI verifica che gli otto file abbiano le stesse sezioni e gli stessi link. Questo repository non ha uno schermo né un catalogo di messaggi propri, quindi non ci sono stringhe di interfaccia da tradurre.

## 🔗 Progetti correlati

Questo progetto fa parte dell'ecosistema robotico HYDRA-UMC dello stesso autore (JuanenRac / Electro Hobby 3D). Vale la pena conoscerlo, poiché una richiesta potrebbe in realtà riguardare uno di questi invece di questo repository.

**Direttamente Correlati**
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — rileva, installa e aggiorna ogni checkout dell'ecosistema. Un deploy canary qui segue lo stesso schema di atomicità per verifica ma è un'implementazione propria, non una chiamata all'updater, quindi i due possono divergere: l'updater rifiuta di avanzare in fast-forward un checkout che porta un commit locale di un canary, e dice quale.
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — un altro fratello "Ecosystem Operations": costruisce un'immagine CM5 nuova e completamente aggiornata, invece di osservarne una già in esecuzione.
- **[HYDRA-UMC-DEV-SERVER](https://github.com/JuanenRac/HYDRA-UMC-DEV-SERVER)** — host di sviluppo riproducibile che compila candidati e coordina la propria coda di attività durevole con il ciclo di vita degli incidenti di questo progetto; non approva mai le proprie attività.
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — un vero watchdog di salute della flotta basato su gRPC, con il proprio retry/backoff e rilevamento di discrepanza d'identità - un argomento correlato ma distinto (salute dei nodi di flotta dal vivo via gRPC) dalla propria raccolta di evidenza tramite manifesto/systemd/HTTP e dal ciclo di vita degli incidenti di questo progetto.

**Fa Anche Parte dell'Ecosistema**

*Hardware e Piattaforma di Base*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — il progetto della scheda madre del braccio robotico: host NVIDIA Jetson Orin NX + STM32H757 dual-core (la CM5 resta il banco pilota), pensato per coordinare fino a 8 bracci utensile via CAN-OTA/SPI-OTA (firmware in fase iniziale; nessuna scheda assemblata per ora).
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — livello prodotto riproducibile su Raspberry Pi OS per il CM5: agente in sola lettura, config/profili validati, provisioning WiFi al primo contatto.
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — il contratto JSON-Schema condiviso e la barriera software di controllo dei job contro cui ogni bridge valida i propri comandi (non è una funzione di sicurezza certificata).

*Backend Centrale e Client*
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — il vero backend headless (REST/WebSocket) con cui parla davvero ogni client di controllo.
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — dashboard di controllo web con visualizzazione 3D multi-robot in tempo reale.
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — centro di comando sciame desktop (PySide6) per più server contemporaneamente.
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — app di controllo nativa per Android con login biometrico e un companion Wear OS abbinato.
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — app di controllo per iOS/iPadOS (SwiftUI) con sincronizzazione WebSocket in tempo reale.
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — interfaccia touch nativa per il touchscreen DSI da 7" a bordo, incorporata direttamente nel CM5.
- **[HYDRA-UMC-EDITOR-URDF](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-URDF)** — creatore/editor grafico desktop di URDF che invia i modelli finiti al catalogo di STUDIO.
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — editor desktop di modelli STL, che trasforma/sostituisce/rimuove/aggiunge veri pezzi nello stesso catalogo di modelli modificato anche da HYDRA-UMC-EDITOR-URDF.
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — barriera di coordinamento per flotte AGV/AMR tramite un publisher MQTT VDA 5050 (testato solo contro una flotta emulata).
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — coordinatore ad alto livello per celle CNC con accesso a stato/byte di controllo GRBL (testato solo contro un emulatore).
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — barriera di coordinamento per droidi con zampe/umanoidi, con un mittente di comandi per Boston Dynamics Spot (testato solo contro un emulatore).
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — coordinatore per celle laser che legge 3 segnali GPIO di chiave/involucro/interblocco (testato solo contro un chip simulato; non può armare né far partire un laser).
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — coordinatore ad alto livello sicuro per il flusso schede del pick-and-place OpenPnP.
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — barriera di coordinamento sicura per stampanti 3D Moonraker/Klipper, con comandi di lavoro reali e controllati.
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — coordinatore con un trasporto ROS 2 rclpy importato in modo lazy (non ancora eseguito contro un'installazione ROS 2).
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — barriera di coordinamento per UAV dotati di fotocamera, con un mittente di comandi MAVLink (testato solo contro un emulatore).

*Piattaforma Strumenti URTC*
- **[URTC](https://github.com/JuanenRac/URTC)** — firmware per la scheda fisica dell'Universal Robot Tool Controller, oltre 25 profili utensile su bus CAN.
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — strumento desktop con GUI per il flashing delle schede URTC, CAN-OTA più SWD/JTAG a chip intero.
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — strumento desktop di diagnostica CAN-bus dal vivo per schede URTC, un pannello per profilo utensile.
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — alternativa basata su browser a URTC-TESTER tramite la Web Serial API, senza installazione locale.
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — gateway davanti al bus CAN di URTC: elenco di identificatori consentiti, limite di frequenza e chiave di sessione; software provato su computer, non ancora su un bus reale.

*Nodo IA Visione (Hailo-8)*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — hub di integrazione per la pipeline di visione Hailo-8, con un vero controllo di prontezza hardware per fase.
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — registro reale di modelli compilati con verifica di caricamento sicuro per architettura Hailo/checksum.
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — generatore reale di pipeline GStreamer + config MediaMTX, con una vera barriera di integrazione HailoRT.
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — legge di correzione Position-Based Visual Servoing con autorizzazione condizionata allo stato di zona; ancora nessuna stima di posa da telecamera.
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — logica v0 di violazione zona, freschezza di calibrazione e richiesta E-STOP che legge le posizioni degli oggetti da un file; nessun rilevatore la alimenta e nessun E-STOP fisico è ancora collegato.

*Nodo IA Cognitivo (Hailo-10)*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — hub di integrazione per la pipeline cognitiva Hailo-10 (orchestrazione LLM/VLA/voce).
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — vera codifica/decodifica di token d'azione e generazione di traiettoria per un modello Vision-Language-Action.
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — vero front-end vocale (VAD + parser di intenti) con un relay verso Watch limitato e soggetto a conferma - non ha una superficie di notifica in uscita, quindi questo progetto pubblica i suoi eventi di incidente sul broker dell'ecosistema.
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — vera scomposizione dei task basata su regole e recupero semantico degli errori sui codici errore MCU.
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — vera ricerca documentale TF-IDF (solo libreria standard) sui documenti Markdown di questo ecosistema.
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — tecnico di manutenzione IA locale e con cancelli di policy per l'ecosistema stesso - osserva, diagnostica e propone correzioni; i due livelli di rischio più alti non sono deliberatamente ancora implementati.

*Orchestrazione e Sciame*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — hub di integrazione con un vero contratto di health-report gRPC/Protobuf e una macchina a stati di missione.
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — vera coda di lavori basata su priorità con deduplicazione, su una vera API HTTP.
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — vero pianificatore di percorsi 3D basato su RRT, con vera validazione delle collisioni ostacolo/spazio di lavoro.
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — vera sincronizzazione di stato CRDT LWW-Element-Map, con property test per la convergenza multi-cella.

*Gemello Digitale e Simulazione*
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — hub di integrazione per il motore di gemello digitale, con un vero contratto di sincronizzazione per compatibilità di versione.
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — router hardware-in-the-loop con un interblocco software di collisione tra simulazione e hardware reale (testato senza hardware reale).
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — vera cinematica diretta e validazione dei limiti articolari su un vero sottoinsieme URDF.
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — vero generatore procedurale di scene 2D con esportazione di annotazioni YOLO/COCO.

*Dati e Analisi*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — vero archivio di serie temporali basato su sqlite3, con una vera API HTTP di ingestione/query.
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — vero rilevatore di anomalie FFT + baseline statistica, con monitoraggio della deriva.
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — vero calcolo OEE/disponibilità sullo storico di DATALAKE, con esportazione CSV riproducibile.
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — vera pipeline di ingestione CAN/WebSocket verso DATALAKE, con deduplicazione per sequenza.

*Gateway Industriale*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — hub di integrazione che inoltra ai protocolli industriali, con un vero livello di allowlist dei comandi/backpressure.
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — vero spazio di indirizzi OPC-UA, verificato con una vera sessione client del protocollo binario.
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — vero broker MQTT con autenticazione opzionale per client e ACL sui topic.
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — veri endpoint XML `/probe` e `/current` di MTConnect, con output in modalità degradata.

*Strumenti Complementari*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — pannelli Smart Summaries e Anomaly Highlighting su DATALAKE/ANOMALY-DETECTOR, con un fallback statistico onesto.
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — CLI di flotta con un vero e stabile contratto di exit-code, un client live reale della stessa API di HYDRA-UMC-SERVER.
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — app companion WearOS con schemi di avviso aptico e un relay vocale verso il telefono abbinato (non ancora eseguita su un orologio fisico).
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — catalogo di capacità di adattatori esterni, solo GET per progettazione.
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — firmware per un rack di montaggio schede con decodifica reale dell'ID utensile e logica di preriscaldamento Smart Idle.
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — firmware più un vero companion di visione Python per una testa utensile di ispezione termica/RGB.

## 📚 Documentazione

Dove leggere di più:

* **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — ogni sottocomando, i suoi flag, e il contratto dei codici di uscita.
* **[docs/INCIDENT_CONTRACT.md](docs/INCIDENT_CONTRACT.md)** — la vera forma JSON di `MaintenanceIncident`/`NodeSnapshot`.
* **[docs/DIAGNOSIS.md](docs/DIAGNOSIS.md)** — il contratto reale, i provider, le credenziali e il confine di sicurezza propri della Consegna 2.
* **[docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md)** — il contratto reale, la sequenza completa stage/apply/verify/promote, e un vero flusso operativo per le Consegne 3-5.
* **[docs/OPTIONAL_FEATURES.md](docs/OPTIONAL_FEATURES.md)** — ogni funzione opzionale (canale autenticato, ponte del watchdog dei nodi, notifiche al broker, canary multinodo, proposta redatta da un modello, metriche), il suo interruttore e i suoi limiti.
* [Base di sicurezza dell'ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [Modello delle minacce dell'ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [Registro delle modifiche di questo repository](CHANGELOG.md)
* [Licenza di questo repository](LICENSE.md)

## 🤝 Contribuire e comunità

* Prima di una pull request esegui `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py` (oppure `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`): deve stampare `CI_VALIDATION=PASS`. Non eseguire `build.sh` né `build.bat` per questa verifica; compilare non è verificare.
* I otto README sono scritti da un'unica fonte in HYDRA-UMC-DOCS; non modificarli a mano. Cambia la fonte e riscrivili con `tools/make_readmes.py`.
* Non affermare in un README ciò che non è stato eseguito: scrivi «simulato» o «non provato su hardware» quando è la verità.
* Vedi [CONTRIBUTING.md](CONTRIBUTING.md), il [codice di condotta](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) e [SUPPORT.md](SUPPORT.md).

## 👤 AUTORE

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENZA

GPL-3.0-or-later - [LICENSE](LICENSE).

<!-- =============================================================================
HYDRA-UMC-OPS-AGENT - Maintenance-incident coordinator
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-OPS-AGENT banner" width="100%">
</p>

# 🩺 HYDRA-UMC-OPS-AGENT

<p align="center"><a href="README.md">🇺🇸 English</a> | 🇪🇸 <b>Español</b> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🔎 Observabilidad de incidencias de mantenimiento, de solo lectura, para todo el ecosistema

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.11%2B-blue.svg" alt="Language">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="Core">
  <img src="https://img.shields.io/badge/Tests-671%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.2.9-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-0F6CBD.svg" alt="Maturity">
</p>

---

> **Estado de seguridad física y de ciberseguridad:** este ecosistema no es un sistema de seguridad certificado. Todavía no existe una ruta de E-STOP por hardware, ni límites ni enclavamientos aplicados por el firmware; los comandos de movimiento han movido y parado máquinas reales en banco: un brazo Parol6 con su propio firmware, una impresora 3D, una CNC y una máquina de pick and place (nunca un láser); hay una cadena de parada por CAN escrita, pero solo se ha probado en un ordenador, y ninguna parada de aquí es una función de seguridad; las imágenes de firmware se comprueban con CRC-32 y una firma Ed25519, y una compilación de versión rechaza las claves de desarrollo publicadas (los cargadores de URTC detrás del relé ya no usan una clave compartida: la placa principal verifica un registro Ed25519 contra una tabla de claves públicas, y una placa de expansión instala una imagen solo cuando la placa principal le ha confirmado esa imagen exacta); TLS y TLS mutuo son opcionales y están desactivados por defecto; aún no se ha poblado ni probado ninguna placa propia. Lee la [línea base de seguridad](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md) y el [modelo de amenazas](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md) antes de fiarte de cualquier afirmación de aquí para la seguridad de una persona.

---

## 📋 De un vistazo

| | |
|---|---|
| Versión | `0.2.9` |
| Madurez | Funcional |
| Tests | 671 (`python -m pytest -q tests`) |
| Tecnología | Python 3.11+ / JSON Schema / systemd (edge role, Linux only) / two optional AI provider APIs (provider-agnostic diagnosis) / git (staging clone + git apply for the real canary deploy path) |
| Destino | La Raspberry Pi CM5 de una celda HYDRA-UMC |
| En hardware real | No aplica: nada de esto se ejecuta en hardware |

**Ir a:** [Resumen](#-resumen) · [Arquitectura](#-arquitectura) · [Funciones](#-funciones) · [Inicio rápido](#-inicio-rápido) · [Pruebas](#-pruebas) · [Estructura del repositorio](#-estructura-del-repositorio) · [Proyectos relacionados](#-proyectos-relacionados)

## 🚦 Estado del proyecto

Cada línea es una parte de este repositorio y la luz dice hasta dónde llega hoy. Se escribe con lo que el repositorio puede demostrar (pruebas, compilaciones, ejecuciones), no con lo previsto.

🟢 Hecho y verificado · 🟡 Funciona, con límites conocidos · 🟠 Hecho a medias o sin verificar · 🔴 Sin hacer o sin funcionar · ⚪ No aplica

| Área | Estado | Qué significa aquí |
|---|---|---|
| Software | 🟡 | Funciona para su propósito principal; la comprobación de honestidad de este README lista lo que aún falta |
| Pruebas | 🟢 | 671 pruebas automáticas, ejecutadas en cada cambio |
| Hardware real | ⚪ | No aplica: nada de esto se ejecuta en hardware |
| Interfaz y protocolos | 🟡 | Las rutas o los mensajes que ofrece están documentados y probados con un cliente; aún no los han usado todos los clientes |
| Integración | 🟡 | Funciona junto con los demás servicios en el banco de pruebas de la CM5 y sus mensajes siguen los contratos compartidos del SDK |
| Seguridad | 🟡 | El control de acceso, los límites de entrada o las firmas están implementados y probados en un ordenador; nadie ajeno al proyecto los ha revisado |
| Despliegue | 🟡 | Instalado como servicio en el banco de pruebas de la CM5 con su instalador y su unidad; se reinicia en cada actualización |
| Operación | 🟠 | Escribe registros; todavía no tiene punto de métricas ni de salud |
| Actualizaciones | 🟡 | Se actualiza con HYDRA-UMC-UPDATER (trenes firmados, copias de seguridad y reversión probadas en un ordenador) |
| Documentación | 🟢 | README en ocho idiomas, comprobado contra el manifiesto en cada cambio |

## 🎯 Resumen

HYDRA-UMC-OPS-AGENT es el coordinador de incidencias de mantenimiento
del ecosistema HYDRA-UMC/URTC. Es dueño de un único ciclo de vida real -
**evidencia → diagnóstico → cambio aprobado por una persona → despliegue
canario vía HYDRA-UMC-UPDATER → verificación** - sin reimplementar la
inferencia, las actualizaciones ni la lógica de seguridad del MCU que ya
existen en otras partes del ecosistema. Este proyecto ya envía cinco de
las seis etapas de ese ciclo de vida: **la evidencia**, **el
diagnóstico**, **el cambio aprobado por una persona**, **el despliegue
canario** y **la verificación**.

Dos roles, un solo paquete, unidos por un canal autenticado cuando la configuración lo activa (si no, por un archivo de snapshot guardado):

1. **Rol edge** (`edge collect`) - se ejecuta directamente en la máquina
   observada (una célula CM5 real, o la propia estación de trabajo de
   un desarrollador). Escanea cada checkout hermano en busca de su
   propio `hydra-umc.project.json`, opcionalmente comprueba una o más
   unidades systemd y endpoints HTTP de salud, y deriva una
   `MaintenanceIncident` real por cada problema REAL que encuentra - un
   escaneo limpio produce cero incidencias, nunca una "todo OK"
   sintética. Todas las incidencias de la misma ejecución comparten un
   único ID de correlación.
2. **Rol control-plane** (`control show`) - se ejecuta en una máquina de
   desarrollo y renderiza un archivo de snapshot guardado, de solo
   lectura: inventario de proyectos, resultados de comprobaciones de
   salud, y todas las incidencias ordenadas de más a menos graves. Nunca
   modifica el archivo que lee, y esta entrega tampoco "resuelve" ni
   reconoce ninguna incidencia desde aquí.
3. **Diagnóstico** (`control diagnose`) - también se ejecuta en el rol
   control-plane. Envía una incidencia ya redactada a un proveedor de
   IA (cualquier proveedor - `anthropic` y OpenAI vienen integrados de
   serie, ver [docs/DIAGNOSIS.md](docs/DIAGNOSIS.md)) y obtiene de
   vuelta una explicación de causa raíz propuesta en texto plano - una
   sugerencia para que la lea una persona, nunca una decisión.
4. **Cambio aprobado por una persona** (`control propose` / `approve` /
   `reject`) - un `ChangeProposal` real e inmutable (un diff unificado,
   una descripción, una justificación) que transita de `pending` a
   `approved`/`rejected` EXACTAMENTE UNA VEZ, siempre atribuido a una
   persona real con nombre. Ver
   [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).
5. **Despliegue canario** (`control deploy-canary`) - se niega a
   ejecutarse contra nada que no sea una propuesta `approved`. Aplica el
   diff a un clon de staging independiente, ejecuta el propio comando
   real de build-test del proyecto objetivo ahí, y solo promueve
   (guardando el checkout anterior como copia de seguridad real) si eso
   pasa - el checkout real nunca se toca en ningún otro caso.
6. **Verificación** (`control verify`) - vuelve a ejecutar la
   comprobación real exacta que originalmente produjo una incidencia,
   usando las propias funciones de la Entrega 1, para confirmar que
   está de verdad resuelta.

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

Ver [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md) para el flujo
completo y real de operador de arriba.

En esta entrega no existe ninguna invocación por defecto/sin argumentos
ni GUI - ver [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) para la
superficie de comandos completa y real.

## 🧩 Papel en HYDRA-UMC

**HYDRA-UMC-OPS-AGENT** es el coordinador de incidencias de mantenimiento del ecosistema. Es dueño de un solo ciclo de vida (pruebas, diagnóstico, cambio aprobado por una persona, despliegue canario con `HYDRA-UMC-UPDATER`, verificación) y no reimplementa ni la inferencia, ni las actualizaciones, ni la lógica de seguridad de los controladores. Sus despliegues pasan hoy por el actualizador del banco piloto con la CM5; la plataforma objetivo NVIDIA Jetson Orin NX de 16 GB es un diseño que no se ha construido ni probado.

## 🏛️ Arquitectura

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-OPS-AGENT architecture" width="100%">
</p>

### ARQUITECTURA Y DECISIONES DE DISEÑO

- **Una incidencia se deriva, nunca se declara.** Los métodos `add_*` de
  `IncidentBatch` devuelven `None` cuando lo examinado resultó estar
  sano. No hay ningún camino de código que fabrique una incidencia a
  partir de una observación limpia, ni ninguno que descarte
  silenciosamente una real.
- **Un límite de protocolo se degrada con honestidad, nunca adivina.**
  `check_systemd_unit_health()` lanza un `SystemdUnavailableError`
  propio en el instante en que `systemctl` no está en `PATH` - lo cual
  ocurre siempre en esta máquina de desarrollo, y en cualquier host sin
  systemd - en vez de reportar un estado "inactive" inventado.
  `check_http_health()` mantiene un fallo de red real (`status_code is
  None`) distinguible de una respuesta HTTP real pero no saludable.
- **La redacción es la pieza de código más crítica para la seguridad
  aquí.** `log_redaction.py` es una transformación de texto pura y sin
  dependencias, cubierta por sus propios tests antes de que nada más la
  consuma. Una coincidencia de nombre de clave tiene que buscar el
  nombre del secreto como subcadena dentro de un token identificador
  real (`DB_PASSWORD`, `api-key`), no como una palabra delimitada por
  `\b` - `_` es un carácter de palabra en una expresión regular, así que
  un `\bpassword\b` ingenuo nunca coincide con `DB_PASSWORD`.
  `MaintenanceIncident.to_dict()` vuelve a ejecutar `redact_secrets()`
  sobre `symptom` en el momento de la serialización, aunque quien la
  llama ya la haya redactado antes - defensa en profundidad para el
  campo con más probabilidad de llevar una línea de log copiada y
  pegada.
- **El contrato `MaintenanceIncident`/`NodeSnapshot` está fijado a
  propósito, campo a campo, a un "CONTRATO MINIMO" explícito.**
  Ver [docs/INCIDENT_CONTRACT.md](docs/INCIDENT_CONTRACT.md). Una
  entrega futura que hable con un proveedor de IA real o un sistema de
  tickets nunca debería tener que traducir entre dos formas
  incompatibles.
- **El diagnóstico es independiente del proveedor por diseño.**
  `diagnose_incident()` depende solo de un Protocol mínimo `AIProvider`
  - nunca se fija en código un proveedor de IA concreto. `anthropic` y
  OpenAI vienen como extras opcionales reales; cualquier llamador puede
  pasar otro objeto que implemente ese mismo contrato de un solo método.
- **Un despliegue canario nunca toca el checkout real hasta que un build
  real ya demostró que el cambio funciona.** `deploy_canary()` se niega
  a ejecutarse a menos que la propuesta dada tenga `status` `approved`,
  luego pone en staging el diff en un clon local independiente y solo
  promueve (intercambio de dos renombrados, checkout anterior guardado
  como copia real) si el propio comando de build-test de ese proyecto
  de verdad termina con código `0` - el mismo patrón
  atómico-por-verificación que ya usa el propio `install.py` de
  HYDRA-UMC-UPDATER.
- **Una propuesta se decide exactamente una vez.**
  `approve_change()`/`reject_change()` lanzan `InvalidTransitionError`
  ante cualquier cosa que no sea una propuesta `pending` - una segunda
  decisión nunca sobrescribe silenciosamente la primera, y cada decisión
  se atribuye a un nombre real, no vacío.
- **Una aprobación es una firma, no un campo.** `approve_change()` firma, con la clave privada Ed25519 del propio aprobador, una declaración de exactamente qué se aprueba: la propuesta, el SHA-256 del diff, quién aprueba, hasta cuándo, el commit del checkout al que va dirigida y si se permiten rutas protegidas. `deploy_canary()` solo la acepta si la firma verifica contra un registro de claves *públicas* de aprobadores, así que quien solo pueda escribir el fichero de la propuesta no puede aprobar nada. Además se rechaza un diff que contenga algo con forma de secreto real o que toque ficheros de CI, build-test o servicios sin decirlo; el build-test se ejecuta con un entorno mínimo; un servicio puede pararse y comprobarse alrededor del intercambio con reversión automática; y cada propuesta, aprobación, despliegue, reversión y poda se añade a un diario de auditoría encadenado por hash. Ver [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).
- **Solo se ejecutan los comandos de un fichero de política.** `control deploy-canary` lee `--policy FICHERO` (por defecto `OPS_AGENT_POLICY`, si no `/etc/hydra-umc/ops-agent-policy.json`) y solo ejecuta el comando de build-test si el fichero lista ese comando exacto para el proyecto (comparado palabra por palabra); un proyecto no listado, un comando no listado, una ruta fuera de los `allowed_paths` opcionales del proyecto y un fichero ausente o roto se deniegan antes de preparar nada. `deploy/ops-agent-policy.json.example` lista el `build-test.sh` de cada proyecto.
- **La verificación vuelve a ejecutar la MISMA comprobación real, nunca
  una más laxa.** `verify_incident_resolved()` llama directamente a las
  propias `check_http_health()`/`check_systemd_unit_health()`/
  `check_project_manifest()` de la Entrega 1 - no existe una segunda
  implementación de comprobación de salud, independiente y propensa a
  desviarse, en ningún lugar de este proyecto. Un incidente de manifiesto
  con un `base_commit:` real (capturado de forma best-effort al
  detectarlo) se comprueba además contra el control compartido
  `compare_runs()` de HYDRA-UMC-SDK - el commit del checkout debe haberse
  movido de verdad, no basta con que el archivo parezca arreglado en
  disco. Ver [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).
- **Las notificaciones pasan por el broker, no por un servicio de voz.** Los eventos de incidencia se publican en el broker MQTT del ecosistema (desactivado por defecto), en el idioma de la configuración; `HYDRA-UMC-VOICE-UI` no tiene superficie de salida y no se inventó ninguna.
- **Solo librería estándar para el núcleo.** `edge collect`/`control
  show`/`control propose`/`control approve`/`control reject`/`control
  verify` no necesitan ninguna dependencia - `urllib.request` para la
  comprobación HTTP, `subprocess`/`shutil.which` para la de systemd,
  `git` (un binario externo real, no un paquete Python) para la etapa de
  despliegue canario y para la captura del `base_commit:` de un
  incidente de manifiesto. Solo `control diagnose` (un extra `ai-*`) y la
  recomprobación `compare_runs()` de un incidente de manifiesto (el extra
  `sdk`) necesitan una dependencia opcional, cada una solo para lo que
  realmente la usa.

## ✨ Funciones

Un canario promovido deja además su cambio como fichero de parche, escrito con `git format-patch` en `<proyecto>.canary-patches/<id-de-despliegue>.patch` fuera del checkout e informado como `patchPath` en el resultado y en el registro de auditoría, de modo que el commit local se pueda inspeccionar y descartar con conocimiento. Escribirlo es de mejor esfuerzo y nunca cambia el resultado del despliegue.

Funciones opcionales, todas desactivadas hasta que `ops-agent.json` las active (ver `docs/OPTIONAL_FEATURES.md`): `edge serve` y `control remote` hablan por un canal firmado con un secreto por nodo (nonce, ventana de tiempo, límite de tasa, estado anti-repetición en SQLite, bucle local por defecto; un despliegue por él sigue llevando la aprobación firmada de una persona); `edge healing-ingest` convierte las transiciones del vigilante de nodos en incidencias; los eventos de incidencia se publican en el broker MQTT (`hydra/ops/incidents/<nodo>`) en el idioma de la configuración; `control canary-rollout` aplica una propuesta aprobada primero a unos pocos nodos, los vigila y sigue por oleadas o lo deshace todo; `control propose-from-diagnosis` pide un diff a un modelo local, que queda como propuesta pendiente marcada como generada (`--yes` no puede aprobarla y el aprobador firma que la escribió un modelo); `control metrics` imprime texto de Prometheus.

## 🚀 Inicio rápido

Requiere Python 3.11 o superior.

```bash
./build.sh  # Linux, macOS (build.bat on Windows)
./run.sh    # demo: edge collect on a throwaway sample project, then control show
./run.sh edge collect --node-name n --projects-root DIR --out FILE
./run.sh control show snapshot.json
```

## 🧪 Pruebas

671 pruebas automáticas se ejecutan con `python -m pytest -q tests`. No necesitan hardware ni nada fuera de esta máquina.

El CI ejecuta `HYDRA_UMC_CI=1 python tools/ci_validate.py`, que comprueba el manifiesto, los documentos, los ocho README y las imágenes.

## 🏗️ Compilación y publicación

```bash
chmod +x build.sh   # una sola vez
./build.sh          # crea .venv, pip install -e ".[dev]", compile-check + tests
./run.sh                                          # demo real: edge collect contra un proyecto
                                                   # de ejemplo desechable, luego control show
./run.sh edge collect --node-name n --projects-root DIR --out FILE
./run.sh control show snapshot.json
pip install -e ".[ai-anthropic]"                  # o .[ai-openai] - solo necesario para control diagnose
ANTHROPIC_API_KEY=sk-ant-... ./run.sh control diagnose snapshot.json --incident-id <id>
./run.sh control propose snapshot.json --incident-id <id> --project-name NOMBRE --description "..." --diff-file fix.diff --rationale "..." --out proposal.json
./run.sh control keygen --name you --key-out you.pem --public-out you.pub
./run.sh control approve proposal.json --approved-by you --key you.pem --live-root PATH
./run.sh control deploy-canary proposal.json --live-root PATH --build-test-command "bash build-test.sh" --approvers approvers.json --policy ops-agent-policy.json
pip install -e ".[signing]"                       # needed to sign and to verify approvals (cryptography)
pip install -e ".[sdk]"                           # solo necesario para recomprobar el base_commit de un incidente de manifiesto
./run.sh control verify snapshot.json --incident-id <id>
```

En Windows: `build.bat`, y luego `run.bat` (misma demo si se llama sin
argumentos) / `run.bat edge collect ...` / cualquiera de los
subcomandos `control ...` de arriba. `build-test.sh`/`.bat` realiza la
misma comprobación de compilación (solo sintaxis Python), sin mutar
nada, que la propia CI de este proyecto realiza - NO ejecuta la
suite de tests por sí solo; la CI ejecuta `pytest` como un paso
separado, posterior. Ejecuta `./build.sh`/`build.bat` (o `pytest
tests/` directamente) para la suite de tests completa en local.

**Solución de problemas**

- `edge collect` reporta `systemdAvailable: false` en cada ejecución:
  este host de verdad no tiene `systemctl` en `PATH` (toda máquina de
  desarrollo que no sea Linux, y algunos contenedores Linux mínimos) -
  es la degradación honesta esperada, no un fallo. Ver
  [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md).
- `control show` falla con `ERROR: ...`: el archivo de snapshot no
  existe, no es JSON válido, o no es un objeto de snapshot real -
  vuelve a ejecutar `edge collect` y revisa su propia ruta `--out`.
- `control diagnose` falla con `ERROR: the optional '<provider>' package
  is not installed`: ejecuta `pip install -e ".[ai-anthropic]"` o
  `".[ai-openai]"`, según `--provider`.
- `control diagnose` falla con `ERROR: no ... API key available`: define
  `ANTHROPIC_API_KEY`/`OPENAI_API_KEY` antes de ejecutarlo.
- `control deploy-canary` falla con `ERROR: refusing to deploy ...`: la
  propuesta todavía no está `approved` - ejecuta primero `control
  approve`.
- `control deploy-canary` falla con `ERROR: ... signed approval` / `not a registered approver` / `expired` / `approved for commit`: falta la aprobación, se hizo con una clave que no está en el registro, ha caducado o se dio para otro estado del checkout. Vuelve a aprobar con `control approve --key TUCLAVE --live-root RUTA`. Una propuesta aprobada editando el fichero, o antes de que las aprobaciones se firmaran, nunca se acepta.
- `control deploy-canary` reporta `promoted: false`: lee `buildOutput`
  en el JSON de resultado - el build de staging falló de verdad, y el
  checkout real nunca se tocó. Ver
  [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).

## 📂 Estructura del repositorio

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-OPS-AGENT" width="100%">
</p>

<details>
<summary>Versión en texto del árbol</summary>

```text
HYDRA-UMC-OPS-AGENT/
├── src/hydra_umc_ops_agent/    código fuente
│   ├── __init__.py             Versión del paquete
│   ├── _atomic.py              Escrituras de archivo duraderas y todo-o-nada para almacenes, propuestas y resultados
│   ├── approval_signing.py     Firmas Ed25519 de las aprobaciones; registro de aprobadores
│   ├── audit_journal.py        Diario de auditoría encadenado por hash, solo de adición
│   ├── diff_policy.py          Qué puede contener y tocar un diff (formas de secreto, rutas protegidas, tamaño)
│   ├── log_redaction.py        Redacción pura de secretos (KEY=VALUE, tokens Bearer, bloques PEM)
│   ├── inventory.py            Escaneo de manifiestos + comprobaciones de salud systemd/HTTP
│   ├── incident.py             Contrato MaintenanceIncident / IncidentBatch
│   ├── edge_agent.py           reúne las piezas en un NodeSnapshot
│   ├── control_plane.py        Cargador de snapshot de solo lectura + renderizador de informe de texto
│   ├── diagnosis.py            Entrega 2: sugerencia de diagnóstico asistida por IA, independiente del proveedor
│   ├── change_proposal.py      Entrega 3: ciclo de vida inmutable de ChangeProposal, aprobado por una persona
│   ├── canary_deploy.py        Entrega 4: stage + apply + verify + promote, solo con aprobación
│   ├── verification.py         Entrega 5: vuelve a ejecutar la comprobación real detrás de una incidencia
│   ├── cli.py                  subórdenes edge y control
│   ├── incident_store.py       La capa duradera y sin duplicados de incidentes: un registro abierto por (nodo, componente), resuelto solo si ese componente se volvió a comprobar y está limpio
│   ├── config.py               Archivo de configuración, todo apagado
│   ├── incident_transport.py   Canal firmado edge-control
│   ├── edge_service.py         Lo que responde el edge por el canal
│   ├── healing_bridge.py       Transiciones del vigilante a incidencias
│   ├── notify.py               Eventos de incidencia al broker MQTT
│   ├── messages.py             Texto de avisos en ocho idiomas
│   ├── multinode_canary.py     Canario multinodo con reversión
│   ├── llm_propose.py          Propuesta pendiente de un modelo
│   ├── metrics.py              Texto Prometheus del almacén
│   └── cli_extra.py            Comandos que usan la configuración
├── tests/                      Tests reales para los 11 módulos, incl. un fixture local http.server, un proveedor de IA simulado y un repo git real y desechable para el despliegue canario
├── deploy/                     El fichero de política de ejemplo del despliegue canario
├── docs/                       documentos del proyecto
├── images/                     Medios e iconos de la app
├── tools/                      herramientas del proyecto y comprobaciones del CI
├── .github/                    flujo de CI y plantillas de incidencias
├── build.sh / build.bat        venv + instalación editable + compile-check + tests
├── run.sh / run.bat            Demo real de edge collect + control show (sin argumentos), o reenvía un comando CLI real
├── bump_version.py             Incremento de versión tipo cuentakilómetros (solo lo ejecuta el comando `bump` explícito)
├── bump_manifest_version.py    Sincroniza la versión de hydra-umc.project.json con la nativa (--sync)
├── CHANGELOG.md                qué cambió en cada versión
├── build-test.sh               comprobación de compilación sin cambios
├── hydra-umc.project.json      manifiesto: versión, madurez, familia
├── pyproject.toml              metadatos del paquete
└── test.sh                     ejecuta las pruebas
```

</details>

## 🗺️ Hoja de ruta y límites conocidos

**Límites conocidos hoy**

Las Entregas 1-5 envían **evidencia**, **diagnóstico**, **cambio aprobado por una persona**, **despliegue canario** y **verificación**, y la configuración puede añadir, cada una desactivada hasta que se active: un canal autenticado entre edge y control, un puente desde el vigilante de nodos, notificaciones al broker, un canario en varios nodos, una propuesta redactada por un modelo local (siempre pendiente, nunca aplicada) y métricas para Prometheus. Lo que queda:

- Nada de esto ha funcionado en una flota real: el canal, el canario multinodo, el broker y el servidor de modelo se prueban aquí con nodos simulados, un broker simulado y un servidor de modelo simulado.
- El vigilante de nodos escribe sus transiciones como texto en su diario; un evento `transition` estructurado allí sustituiría la lectura de ese texto.
- El transporte es compatible a nivel de protocolo con el del servidor de desarrollo, pero cada repositorio guarda su propia copia hasta que el SDK comparta un contrato.
- Un borrador del modelo se comprueba contra el checkout (`git apply --check`) y la política; ejecutarlo en un sandbox del servidor de desarrollo y exigir un resultado antes/después reproducido requiere contratos de otros repositorios.

## 🌍 Idiomas

Este README y los documentos del repositorio existen en ocho idiomas: inglés, español, alemán, francés, italiano, japonés, chino y portugués (Portugal). Se escriben a la vez y el CI comprueba que los ocho ficheros tengan las mismas secciones y los mismos enlaces. Este repositorio no tiene pantalla ni catálogo de mensajes propios, así que no hay cadenas de interfaz que traducir.

## 🔗 Proyectos relacionados

Este proyecto forma parte del ecosistema robótico HYDRA-UMC del mismo autor (JuanenRac / Electro Hobby 3D). Vale la pena conocerlo, ya que una petición podría en realidad tratarse de uno de estos en vez de este repositorio.

**Directamente Relacionados**
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — detecta, instala y actualiza cada checkout del ecosistema. Un despliegue canario aquí sigue el mismo patrón de atomicidad por verificación pero es una implementación propia, no una llamada al actualizador, así que ambos pueden discrepar: el actualizador se niega a avanzar con fast-forward un checkout que lleva un commit local de un canario, e indica cuál.
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — otro hermano de "Ecosystem Operations": construye una imagen de CM5 nueva y totalmente actualizada, en vez de observar una que ya está en marcha.
- **[HYDRA-UMC-DEV-SERVER](https://github.com/JuanenRac/HYDRA-UMC-DEV-SERVER)** — host de desarrollo reproducible que compila candidatos y coordina su cola de tareas duradera con el propio ciclo de vida de incidencias de este proyecto; nunca aprueba sus propias tareas.
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — un vigilante de salud de flota real basado en gRPC, con su propio retry/backoff y detección de discrepancia de identidad - un tema relacionado pero distinto (salud de nodos de flota en vivo vía gRPC) de la propia recopilación de evidencia por manifiesto/systemd/HTTP y del ciclo de vida de incidencias de este proyecto.

**También Forma Parte del Ecosistema**

*Hardware Central y Plataforma*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — el diseño de la placa madre del brazo robótico: host NVIDIA Jetson Orin NX + STM32H757 de doble núcleo (la CM5 queda como banco piloto), pensado para coordinar hasta 8 brazos herramienta por CAN-OTA/SPI-OTA (firmware en fase temprana; todavía no hay ninguna placa poblada).
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — capa de producto Raspberry Pi OS reproducible para la CM5: agente de solo lectura, configuración/perfiles validados, aprovisionamiento WiFi de primer contacto.
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — el contrato JSON-Schema compartido y la barrera de software de puerta de trabajos contra la que cada bridge valida sus comandos (no es una función de seguridad certificada).

*Backend y Clientes Centrales*
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — el backend real sin interfaz (REST/WebSocket) con el que de verdad habla cada cliente de control.
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — panel de control web con visualización 3D multi-robot en tiempo real.
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — centro de mando de escritorio (PySide6) para varios servidores a la vez.
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — app de control Android nativa con inicio de sesión biométrico y un compañero Wear OS emparejado.
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — app de control iOS/iPadOS (SwiftUI) con sincronización WebSocket en tiempo real.
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — interfaz táctil nativa para la pantalla DSI de 7" integrada, embebida en la propia CM5.
- **[HYDRA-UMC-EDITOR-URDF](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-URDF)** — creador/editor gráfico de escritorio de URDF que envía los modelos terminados al propio catálogo de STUDIO.
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — editor de escritorio de modelos STL, que transforma/reemplaza/quita/añade piezas reales en el mismo catálogo de modelos que también edita HYDRA-UMC-EDITOR-URDF.
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — barrera de coordinación para flotas AGV/AMR mediante un publicador MQTT VDA 5050 (probado solo contra una flota emulada).
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — coordinador de alto nivel para celdas CNC con acceso a estado/bytes de control GRBL (probado solo contra un emulador).
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — barrera de coordinación para droides con patas/humanoides, con un emisor de comandos para Boston Dynamics Spot (probado solo contra un emulador).
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — coordinador de celdas láser que lee 3 señales GPIO de llave/carcasa/enclavamiento (probado solo contra un chip simulado; no puede armar ni disparar un láser).
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — coordinador seguro de alto nivel del flujo de placas para pick-and-place OpenPnP.
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — límite de coordinación seguro para impresoras 3D Moonraker/Klipper, con comandos de trabajo realmente controlados.
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — coordinador con un transporte ROS 2 rclpy importado de forma perezosa (todavía no ejecutado contra una instalación de ROS 2).
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — barrera de coordinación para UAV equipados con cámara, con un emisor de comandos MAVLink (probado solo contra un emulador).

*Plataforma de Herramientas URTC*
- **[URTC](https://github.com/JuanenRac/URTC)** — firmware para la PCB física del Universal Robot Tool Controller, 25+ perfiles de herramienta sobre bus CAN.
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — herramienta de escritorio con GUI para flashear placas URTC, CAN-OTA más SWD/JTAG de chip completo.
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — herramienta de escritorio de diagnóstico CAN-bus en vivo para placas URTC, un panel por perfil de herramienta.
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — alternativa basada en navegador a URTC-TESTER vía la Web Serial API, sin instalación local.
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — pasarela delante del bus CAN de URTC: lista de identificadores permitidos, límite de tasa y clave de sesión; software probado en ordenador, aún no en un bus real.

*Nodo de Visión IA (Hailo-8)*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — hub de integración para el pipeline de visión Hailo-8, con una comprobación real de disponibilidad de hardware por etapa.
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — registro real de modelos compilados con verificación segura de arquitectura/checksum Hailo.
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — pipeline GStreamer real + generador de configuración MediaMTX con un límite de integración HailoRT real.
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — ley de corrección Position-Based Visual Servoing con autorización condicionada al estado de zona; todavía sin estimación de pose por cámara.
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — lógica v0 de invasión de zona, vigencia de calibración y solicitud de E-STOP que toma las posiciones de los objetos de un fichero; ningún detector la alimenta y todavía no hay un E-STOP físico conectado.

*Nodo Cognitivo IA (Hailo-10)*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — hub de integración para el pipeline cognitivo Hailo-10 (orquestación LLM/VLA/voz).
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — codificación/decodificación real de tokens de acción y generación de trayectoria para un modelo Vision-Language-Action.
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — front-end de voz real (VAD + analizador de intención) con un relé al Watch acotado y sujeto a confirmación - no tiene superficie de notificación de salida, así que este proyecto publica sus eventos de incidencia en el broker del ecosistema.
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — descomposición de tareas real basada en reglas y recuperación semántica de errores sobre códigos de error del MCU.
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — búsqueda documental real TF-IDF, solo librería estándar, sobre los propios documentos Markdown de este ecosistema.
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — técnico de mantenimiento con IA local y con puertas de política para el propio ecosistema - observa, diagnostica y propone arreglos; los dos niveles de riesgo más altos están deliberadamente sin implementar todavía.

*Orquestación y Enjambre*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — hub de integración con un contrato real de informe de salud gRPC/Protobuf y una máquina de estados de misión.
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — cola de trabajos real basada en prioridad con deduplicación, sobre una API HTTP real.
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — planificador de rutas 3D real basado en RRT con validación real de colisión de obstáculos/espacio de trabajo.
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — sincronización de estado CRDT LWW-Element-Map real, con pruebas de propiedades para convergencia multi-célula.

*Gemelo Digital y Simulación*
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — hub de integración para el motor de gemelo digital, con un contrato real de sincronización de compatibilidad de versiones.
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — enrutador hardware-in-the-loop con un enclavamiento de software por colisión entre simulación y hardware real (probado sin hardware real).
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — cinemática directa real y validación de límites de articulación sobre un subconjunto URDF real.
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — generador procedural real de escenas 2D con exportación de anotaciones YOLO/COCO.

*Datos y Analítica*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — almacén real de series temporales respaldado por sqlite3, con una API HTTP real de ingesta/consulta.
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — detector de anomalías real por FFT + línea base estadística, con monitorización de deriva.
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — cálculo real de OEE/disponibilidad sobre el histórico de DATALAKE, con exportación CSV reproducible.
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — pipeline real de ingesta CAN/WebSocket hacia DATALAKE, con deduplicación por secuencia.

*Pasarela Industrial*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — hub de integración que retransmite a protocolos industriales, con una capa real de lista blanca de comandos/contrapresión.
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — espacio de direcciones OPC-UA real, verificado con una sesión de cliente de protocolo binario real.
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — broker MQTT real con autenticación opcional por cliente y ACL de topics.
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — endpoints XML reales `/probe` y `/current` de MTConnect, con salida en modo degradado.

*Herramientas Complementarias*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — paneles de Resúmenes Inteligentes y Resaltado de Anomalías sobre DATALAKE/ANOMALY-DETECTOR, con un respaldo estadístico honesto.
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — CLI de flota con un contrato de códigos de salida real y estable, un cliente en vivo genuino de la propia API de HYDRA-UMC-SERVER.
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — app compañera de WearOS con patrones de alerta háptica y un relé de voz al teléfono emparejado (todavía no ejecutada en un reloj físico).
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — catálogo de capacidades de adaptadores externos, GET-only por diseño.
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — firmware para un rack de montaje de placas con decodificación real de ID de herramienta y lógica de precalentamiento Smart Idle.
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — firmware más un compañero de visión Python real para un cabezal de inspección térmica/RGB.

## 📚 Documentación

Dónde leer más:

* **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — cada subcomando, sus flags, y el contrato de códigos de salida.
* **[docs/INCIDENT_CONTRACT.md](docs/INCIDENT_CONTRACT.md)** — la forma JSON real de `MaintenanceIncident`/`NodeSnapshot`.
* **[docs/DIAGNOSIS.md](docs/DIAGNOSIS.md)** — el contrato real, proveedores, credenciales y límite de seguridad propios de la Entrega 2.
* **[docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md)** — el contrato real, la secuencia completa de stage/apply/verify/promote, y un flujo real de operador de las Entregas 3-5.
* **[docs/OPTIONAL_FEATURES.md](docs/OPTIONAL_FEATURES.md)** — cada función opcional (canal autenticado, puente del vigilante de nodos, notificaciones al broker, canario multinodo, propuesta redactada por un modelo, métricas), su interruptor y sus límites.
* [Base de seguridad del ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [Modelo de amenazas del ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [Historial de cambios de este repositorio](CHANGELOG.md)
* [Licencia de este repositorio](LICENSE.md)

## 🤝 Contribuir y comunidad

* Antes de un pull request ejecuta `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py` (o `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`): debe imprimir `CI_VALIDATION=PASS`. No ejecutes `build.sh` ni `build.bat` para esta comprobación; compilar no es comprobar.
* Los ocho README se escriben desde una sola fuente en HYDRA-UMC-DOCS; no los edites a mano. Cambia la fuente y vuelve a escribirlos con `tools/make_readmes.py`.
* No afirmes en un README lo que no se ha ejecutado: di «simulado» o «sin probar en hardware» cuando esa sea la verdad.
* Mira [CONTRIBUTING.md](CONTRIBUTING.md), el [código de conducta](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) y [SUPPORT.md](SUPPORT.md).

## 👤 AUTOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENCIA

GPL-3.0-or-later - [LICENSE](LICENSE).

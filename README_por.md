<!-- =============================================================================
HYDRA-UMC-OPS-AGENT - Maintenance-incident coordinator
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-OPS-AGENT banner" width="100%">
</p>

# 🩺 HYDRA-UMC-OPS-AGENT

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | 🇵🇹 <b>Português</b></p>

### 🔎 Observabilidade só de leitura de incidentes de manutenção para todo o ecossistema

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.11%2B-blue.svg" alt="Language">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="Core">
  <img src="https://img.shields.io/badge/Tests-671%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.2.9-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-0F6CBD.svg" alt="Maturity">
</p>

---

**Verificação de honestidade - o que realmente funciona hoje:** as cinco entregas já lançadas - evidências (`inventory.py`, `edge_agent.py`, `incident.py`), diagnóstico (`diagnosis.py`), alteração aprovada por uma pessoa (`change_proposal.py`), implementação canário (`canary_deploy.py`) e verificação (`verification.py`), mais a fronteira de redação (`log_redaction.py`) e a CLI (`cli.py`) - são reais e estão testadas de ponta a ponta (671 testes mais 42 subtestes a passar em todos os 24 ficheiros de testes). A fase de implementação canário é exercitada de verdade contra um repositório git local real e descartável, não contra um mock. O diagnóstico só é testado contra um `AIProvider` simulado - o ``anthropic`Provider`/`OpenAIProvider` são implementações reais do mesmo protocolo, mas nenhum foi exercitado contra uma chamada real à API da `anthropic` ou da OpenAI nesta suite de testes (não há chave disponível neste ambiente). Os papéis de periferia e de plano de controlo comunicam através de um ficheiro de instantâneo guardado ou, quando a configuração o ativa, através do canal autenticado. O canal, a ponte do vigilante de nós, as notificações para o broker, o canário multinó, as propostas redigidas por um modelo e as métricas são testados com nós simulados, um broker simulado e um servidor de modelo simulado; nenhum correu numa frota real. Veja o `CHANGELOG.md` para saber exatamente o que foi entregue até agora.

---

> **Estado de segurança (safety e security):** este ecossistema não é um sistema de segurança certificado. Ainda não existe um caminho de E-STOP por hardware, nem limites ou interlocks impostos pelo firmware; os comandos de movimento moveram e pararam máquinas reais em bancada: um braço Parol6 com o seu próprio firmware, uma impressora 3D, uma CNC e uma máquina pick and place (nunca um laser); existe uma cadeia de paragem por CAN escrita, mas só foi testada num computador, e nenhuma paragem aqui é uma função de segurança; as imagens de firmware são verificadas com CRC-32 e uma assinatura Ed25519, e uma compilação de versão recusa as chaves de desenvolvimento publicadas (os bootloaders do URTC atrás do relé já não usam uma chave partilhada: a placa principal verifica um registo Ed25519 contra uma tabela de chaves públicas, e uma placa de expansão só instala uma imagem quando a placa principal lhe confirmou essa imagem exata); TLS e TLS mútuo são opcionais e estão desativados por defeito; nenhuma placa própria foi ainda montada ou testada. Leia a [base de segurança](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md) e o [modelo de ameaças](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md) antes de confiar em qualquer afirmação aqui para a segurança de uma pessoa.

---

## 📋 Num relance

| | |
|---|---|
| Versão | `0.2.9` |
| Maturidade | Funcional |
| Testes | 671 (`python -m pytest -q tests`) |
| Tecnologia | Python 3.11+ / JSON Schema / systemd (edge role, Linux only) / two optional AI provider APIs (provider-agnostic diagnosis) / git (staging clone + git apply for the real canary deploy path) |
| Destino | O Raspberry Pi CM5 de uma célula HYDRA-UMC |
| Em hardware real | Não aplicável: nada aqui corre em hardware |

**Ir para:** [Visão geral](#-visão-geral) · [Arquitetura](#-arquitetura) · [Funcionalidades](#-funcionalidades) · [Início rápido](#-início-rápido) · [Testes](#-testes) · [Estrutura do repositório](#-estrutura-do-repositório) · [Projetos relacionados](#-projetos-relacionados)

## 🚦 Estado do projeto

Cada linha é uma parte deste repositório e a luz diz até onde chega hoje. É escrita com o que o repositório consegue demonstrar (testes, compilações, execuções), não com o que está previsto.

🟢 Feito e verificado · 🟡 Funciona, com limites conhecidos · 🟠 Feito a meio ou ainda por verificar · 🔴 Por fazer ou a não funcionar · ⚪ Não aplicável

| Área | Estado | O que significa aqui |
|---|---|---|
| Software | 🟡 | Funciona para o seu propósito principal; a verificação de honestidade deste README lista o que ainda falta |
| Testes | 🟢 | 671 testes automáticos, executados a cada alteração |
| Hardware real | ⚪ | Não aplicável: nada aqui corre em hardware |
| Interface e protocolos | 🟡 | As rotas ou mensagens que oferece estão documentadas e testadas com um cliente; ainda nem todos os clientes as usaram |
| Integração | 🟡 | Funciona em conjunto com os outros serviços na bancada de testes da CM5 e as suas mensagens seguem os contratos partilhados do SDK |
| Segurança | 🟡 | O controlo de acesso, os limites de entrada ou as assinaturas estão implementados e testados num computador; ninguém fora do projeto os reviu |
| Implantação | 🟡 | Instalado como serviço na bancada de testes da CM5 com o seu instalador e a sua unidade; reiniciado em cada atualização |
| Operação | 🟠 | Escreve registos; ainda não tem ponto de métricas nem de saúde |
| Atualizações | 🟡 | Atualiza-se através do HYDRA-UMC-UPDATER (comboios assinados, cópias de segurança e reversão testados num computador) |
| Documentação | 🟢 | README em oito idiomas, verificado contra o manifesto a cada alteração |

## 🎯 Visão geral

O HYDRA-UMC-OPS-AGENT é o coordenador de incidentes de manutenção do ecossistema
HYDRA-UMC/URTC. É dono de um ciclo de vida real - **evidências →
diagnóstico → alteração aprovada por uma pessoa → implementação canário via
HYDRA-UMC-UPDATER → verificação** - sem reimplementar inferência,
atualizações nem lógica de segurança do MCU que já existem noutros pontos do
ecossistema. Este projeto traz agora cinco das seis etapas desse ciclo de vida:
**evidências**, **diagnóstico**, **alteração aprovada por uma pessoa**,
**implementação canário** e **verificação**.

Dois papéis, um só pacote, ligados por um canal autenticado quando a configuração o ativa (caso contrário, por um ficheiro de instantâneo guardado):

1. **Papel de periferia (edge)** (`edge collect`) - corre diretamente na
   máquina observada (um controlador de célula CM5 real, ou a própria estação
   de trabalho de quem desenvolve). Percorre cada checkout irmão à procura do
   seu `hydra-umc.project.json`, verifica opcionalmente uma ou mais unidades
   systemd e pontos de saúde HTTP, e deriva um `MaintenanceIncident` real por
   cada problema REAL que encontra - uma varredura limpa produz zero
   incidentes, nunca um «tudo bem» sintético. Todos os incidentes da mesma
   execução partilham um único ID de correlação.
2. **Papel de plano de controlo** (`control show`) - corre num anfitrião de
   desenvolvimento e apresenta, só de leitura, um ficheiro de instantâneo
   guardado: inventário de projetos, resultados das verificações de saúde e
   todos os incidentes ordenados com o mais grave primeiro. Nunca altera o
   ficheiro que lê, e esta entrega também nunca «resolve» nem reconhece um
   incidente a partir daqui.
3. **Diagnóstico** (`control diagnose`) - corre também no papel de plano de
   controlo. Envia um incidente já redigido a um fornecedor de IA (qualquer
   fornecedor - a `anthropic` e a OpenAI vêm de origem, veja
   [docs/DIAGNOSIS.md](docs/DIAGNOSIS.md)) e recebe de volta uma explicação em
   texto simples da causa-raiz proposta - uma sugestão para uma pessoa ler,
   nunca uma decisão.
4. **Alteração aprovada por uma pessoa** (`control propose` / `approve` /
   `reject`) - uma `ChangeProposal` real e imutável (um diff unificado, uma
   descrição, uma justificação) que passa de `pending` a `approved`/`rejected`
   EXATAMENTE UMA VEZ, sempre atribuída a uma pessoa real com nome. Veja
   [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).
5. **Implementação canário** (`control deploy-canary`) - recusa-se a correr
   contra qualquer coisa que não seja uma proposta `approved`. Aplica o diff a
   um clone de preparação independente, corre aí o comando real de
   compilação-e-teste do próprio projeto de destino e só promove (guardando o
   checkout anterior como cópia de segurança real) se isso passar - de outro
   modo o checkout em produção nunca é tocado.
6. **Verificação** (`control verify`) - volta a executar a mesma verificação
   real que originou um incidente, usando as próprias funções da Entrega 1,
   para confirmar que está genuinamente resolvido.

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

Veja [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md) para o fluxo
completo e real do operador acima.

Não há invocação por omissão nem interface gráfica nesta entrega - veja
[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) para a superfície real e
completa de comandos.

## 🧩 Papel no HYDRA-UMC

O **HYDRA-UMC-OPS-AGENT** é o coordenador de incidentes de manutenção do ecossistema. É dono de um único ciclo de vida (provas, diagnóstico, alteração aprovada por uma pessoa, implantação canário pelo `HYDRA-UMC-UPDATER`, verificação) e não reimplementa nem a inferência, nem as atualizações, nem a lógica de segurança dos controladores. As suas implantações passam hoje pelo atualizador do banco piloto com a CM5; a plataforma objetivo NVIDIA Jetson Orin NX de 16 GB é um desenho que não foi construído nem testado.

## 🏛️ Arquitetura

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-OPS-AGENT architecture" width="100%">
</p>

### ARQUITETURA E DECISÕES DE DESENHO

- **Um incidente é derivado, nunca declarado.** Os métodos `IncidentBatch.add_*`
  devolvem `None` quando aquilo que examinaram estava de facto saudável. Não
  existe nenhum caminho de código que fabrique um incidente a partir de uma
  observação limpa, nem nenhum que descarte em silêncio um incidente real.
- **Uma fronteira de protocolo degrada com honestidade, nunca adivinha.**
  O `check_systemd_unit_health()` levanta um `SystemdUnavailableError` distinto
  no instante em que o `systemctl` não está no `PATH` - o que acontece sempre
  nesta máquina de desenvolvimento e em qualquer anfitrião sem systemd - em
  vez de reportar um estado «inativo» inventado. O `check_http_health()`
  mantém uma falha de rede real (`status_code is None`) distinguível de uma
  resposta HTTP real mas não saudável.
- **A redação é a peça de código mais crítica para a segurança aqui.**
  O `log_redaction.py` é uma transformação de texto pura, sem dependências,
  coberta por si própria antes de qualquer outra coisa a consumir. Uma
  correspondência de nome de chave tem de procurar o nome do segredo como
  substring de um token identificador real (`DB_PASSWORD`, `api-key`), não como
  palavra delimitada por `\b` - o `_` é um carácter de palavra em regex, pelo
  que um `\bpassword\b` ingénuo nunca corresponde a `DB_PASSWORD`. O
  `MaintenanceIncident.to_dict()` volta a correr o `redact_secrets()` sobre o
  `symptom` no momento da serialização, embora cada chamador já o tenha
  redigido a montante - defesa em profundidade para o campo com mais
  probabilidade de transportar uma linha de registo copiada e colada.
- **O contrato `MaintenanceIncident`/`NodeSnapshot` está fixado de propósito,
  campo a campo, num «CONTRATO MINIMO» explícito.** Veja
  [docs/INCIDENT_CONTRACT.md](docs/INCIDENT_CONTRACT.md). Uma entrega posterior
  que fale com um fornecedor de IA real ou com um sistema de tickets nunca
  deveria precisar de traduzir entre duas formas incompatíveis.
- **O diagnóstico é agnóstico quanto ao fornecedor por desenho.** O
  `diagnose_incident()` depende apenas de um Protocol `AIProvider` mínimo -
  nunca se fixa no núcleo da lógica um fornecedor de IA real e nomeado. Dois
  fornecedores reais (`anthropic`, OpenAI) vêm como extras opcionais; quem
  chama pode passar qualquer outro objeto que implemente o mesmo contrato de
  um só método.
- **Uma implementação canário nunca toca no checkout em produção até uma
  compilação real já ter provado que a alteração funciona.** O
  `deploy_canary()` recusa-se a correr de todo a menos que o `status` da
  própria proposta seja `approved`; depois prepara o diff num clone local
  independente e só promove (troca por dois renomeamentos, checkout anterior
  guardado como cópia de segurança real) se o comando de compilação-e-teste
  desse projeto sair de facto com `0` - o mesmo padrão atómico-por-verificação
  que o `install.py` do próprio HYDRA-UMC-UPDATER já usa.
- **Uma proposta é decidida exatamente uma vez.** O `approve_change()`/
  `reject_change()` levantam cada um um `InvalidTransitionError` perante tudo
  o que não seja uma proposta `pending` - uma segunda decisão nunca substitui
  em silêncio a primeira, e cada decisão é atribuída a um nome real e não
  vazio.
- **Uma aprovação é uma assinatura, não um campo.** O `approve_change()` assina, com a chave privada Ed25519 do próprio aprovador, uma declaração do que exatamente é aprovado: a proposta, o SHA-256 do diff, quem aprova, até quando, o commit da cópia a que se destina e se os caminhos protegidos são permitidos. O `deploy_canary()` só a aceita se a assinatura for válida face a um registo de chaves *públicas* de aprovadores, pelo que quem apenas consegue escrever o ficheiro da proposta não pode aprovar nada. Um diff é também recusado se contiver algo com a forma de um segredo real ou tocar em ficheiros de CI, build-test ou de serviço sem o dizer; o build-test corre com um ambiente mínimo; um serviço pode ser parado e verificado em redor da troca, com reversão automática; e cada proposta, aprovação, implantação, reversão e limpeza é acrescentada a um diário de auditoria encadeado por hash. Consulte [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).
- **Só correm os comandos de um ficheiro de política.** `control deploy-canary` lê `--policy FICHEIRO` (por omissão `OPS_AGENT_POLICY`, senão `/etc/hydra-umc/ops-agent-policy.json`) e só executa o comando de build-test se o ficheiro listar esse comando exato para o projeto (comparado palavra a palavra); um projeto não listado, um comando não listado, um caminho fora dos `allowed_paths` opcionais do projeto e um ficheiro em falta ou danificado são negados antes de preparar o que quer que seja. `deploy/ops-agent-policy.json.example` lista o `build-test.sh` de cada projeto.
- **A verificação volta a correr a MESMA verificação real, nunca uma mais
  laxa.** O `verify_incident_resolved()` chama diretamente o
  `check_http_health()`/`check_systemd_unit_health()`/
  `check_project_manifest()` da própria Entrega 1 - não existe em lado nenhum
  deste projeto uma segunda implementação de verificações de saúde que derive
  por conta própria. Um incidente de manifesto com um `base_commit:` real
  (melhor esforço, capturado na deteção) é além disso confrontado com o
  controlo de «sucesso aparente» `compare_runs()` partilhado do HYDRA-UMC-SDK -
  o commit do próprio checkout tem de ter avançado de facto, não apenas o
  ficheiro parecer corrigido em disco. Veja
  [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).
- **As notificações passam pelo broker, não por um serviço de voz.** Os eventos de incidente são publicados no broker MQTT do ecossistema (desativado por omissão), no idioma definido na configuração; o `HYDRA-UMC-VOICE-UI` não tem superfície de saída e não se inventou nenhuma.
- **Só a biblioteca padrão no núcleo.** O `edge collect`/`control show`/
  `control propose`/`control approve`/`control reject`/`control verify` não
  precisam de nenhuma dependência - `urllib.request` para a verificação HTTP,
  `subprocess`/`shutil.which` para a verificação do systemd, `git` (um binário
  externo real, não um pacote Python) para a fase de implementação canário e
  para a captura do `base_commit:` de um incidente de manifesto. Só o
  `control diagnose` (um extra `ai-*`) e a reverificação com `compare_runs()`
  de um incidente de manifesto (o extra `sdk`) precisam de uma dependência
  opcional, cada uma só para o que realmente a usa.

## ✨ Funcionalidades

Um canário promovido deixa também a sua alteração como ficheiro de patch, escrito com `git format-patch` em `<projeto>.canary-patches/<id-de-implementação>.patch` fora do checkout e comunicado como `patchPath` no resultado e no registo de auditoria, para que o commit local possa ser inspecionado e descartado com conhecimento. A escrita é feita em esforço razoável e nunca altera o resultado da implementação.

Funcionalidades opcionais, todas desativadas até o `ops-agent.json` as ativar (ver `docs/OPTIONAL_FEATURES.md`): `edge serve` e `control remote` falam por um canal assinado com um segredo por nó (nonce, janela de tempo, limite de ritmo, estado anti-repetição em SQLite, só loopback por omissão; uma implementação por ele continua a levar a aprovação assinada de uma pessoa); `edge healing-ingest` transforma as transições do vigilante de nós em incidentes; os eventos de incidente são publicados no broker MQTT (`hydra/ops/incidents/<nó>`) no idioma da configuração; `control canary-rollout` aplica uma proposta aprovada primeiro a poucos nós, vigia-os e depois segue por vagas ou desfaz tudo; `control propose-from-diagnosis` pede um diff a um modelo local, que fica como proposta pendente marcada como gerada (`--yes` não a pode aprovar e quem aprova assina que foi um modelo a escrevê-la); `control metrics` imprime texto Prometheus.

## 🚀 Início rápido

Requer Python 3.11 ou superior.

```bash
./build.sh  # Linux, macOS (build.bat on Windows)
./run.sh    # demo: edge collect on a throwaway sample project, then control show
./run.sh edge collect --node-name n --projects-root DIR --out FILE
./run.sh control show snapshot.json
```

## 🧪 Testes

671 testes automáticos correm com `python -m pytest -q tests`. Não precisam de hardware nem de nada fora desta máquina.

A CI executa `HYDRA_UMC_CI=1 python tools/ci_validate.py`, que verifica o manifesto, os documentos, os oito README e as imagens.

## 🏗️ Compilação e publicação

```bash
chmod +x build.sh   # uma só vez
./build.sh          # cria o .venv, pip install -e ".[dev]", verificação de compilação + testes
./run.sh                                          # demonstração real: edge collect contra um projeto
                                                   # de exemplo descartável, depois control show
./run.sh edge collect --node-name n --projects-root DIR --out FILE
./run.sh control show snapshot.json
pip install -e ".[ai-anthropic]"                  # ou .[ai-openai] - só necessário para control diagnose
ANTHROPIC_API_KEY=sk-ant-... ./run.sh control diagnose snapshot.json --incident-id <id>
./run.sh control propose snapshot.json --incident-id <id> --project-name NAME --description "..." --diff-file fix.diff --rationale "..." --out proposal.json
./run.sh control keygen --name you --key-out you.pem --public-out you.pub
./run.sh control approve proposal.json --approved-by you --key you.pem --live-root PATH
./run.sh control deploy-canary proposal.json --live-root PATH --build-test-command "bash build-test.sh" --approvers approvers.json --policy ops-agent-policy.json
pip install -e ".[signing]"                       # needed to sign and to verify approvals (cryptography)
pip install -e ".[sdk]"                           # só necessário para reverificar o base_commit de um incidente de manifesto
./run.sh control verify snapshot.json --incident-id <id>
```

No Windows: `build.bat` e depois `run.bat` (a mesma demonstração quando chamado
sem argumentos) / `run.bat edge collect ...` / qualquer dos subcomandos
`control ...` acima. O `build-test.sh`/`.bat` faz a mesma verificação
não alteradora de sintaxe Python que o fluxo de CI deste projeto faz, sem
tocar na versão do projeto nem no CHANGELOG - NÃO executa a suite de testes em
si; o CI corre o `pytest` como um passo próprio, separado e posterior. Execute
`./build.sh`/`build.bat` (ou `pytest tests/` diretamente) para a suite de
testes local completa.

**Resolução de problemas**

- O `edge collect` reporta `systemdAvailable: false` em todas as execuções:
  este anfitrião genuinamente não tem `systemctl` no `PATH` (toda a máquina de
  desenvolvimento que não seja Linux, e alguns contentores Linux mínimos) - é a
  degradação honesta pretendida, não um erro. Veja
  [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md).
- O `control show` falha com `ERROR: ...`: o ficheiro de instantâneo não
  existe, não é JSON válido ou não é um objeto de instantâneo real - volte a
  executar o `edge collect` e confirme o caminho do seu `--out`.
- O `control diagnose` falha com `ERROR: the optional '<provider>' package is
  not installed`: execute primeiro `pip install -e ".[ai-anthropic]"` ou
  `".[ai-openai]"`, de acordo com o `--provider`.
- O `control diagnose` falha com `ERROR: no ... API key available`: defina
  `ANTHROPIC_API_KEY`/`OPENAI_API_KEY` antes de o executar.
- O `control deploy-canary` falha com `ERROR: refusing to deploy ...`: a
  proposta ainda não está `approved` - execute primeiro `control approve`.
- O `control deploy-canary` falha com `ERROR: ... signed approval` / `not a registered approver` / `expired` / `approved for commit`: a aprovação falta, foi feita com uma chave que não está no registo, expirou ou foi dada para outro estado da cópia. Aprove de novo com `control approve --key SUACHAVE --live-root CAMINHO`. Uma proposta aprovada editando o ficheiro, ou antes de as aprovações serem assinadas, nunca é aceite.
- O `control deploy-canary` reporta `promoted: false`: leia o `buildOutput` no
  JSON do resultado - a compilação de preparação falhou de facto, e o
  checkout em produção nunca foi tocado. Veja
  [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md).

## 📂 Estrutura do repositório

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-OPS-AGENT" width="100%">
</p>

<details>
<summary>Versão em texto da árvore</summary>

```text
HYDRA-UMC-OPS-AGENT/
├── src/hydra_umc_ops_agent/    código-fonte
│   ├── __init__.py             Versão do pacote
│   ├── _atomic.py              Escritas de ficheiro duráveis e do tipo tudo-ou-nada para armazéns, propostas e resultados
│   ├── approval_signing.py     Assinaturas Ed25519 das aprovações; registo de aprovadores
│   ├── audit_journal.py        Diário de auditoria encadeado por hash, só de acréscimo
│   ├── diff_policy.py          O que um diff pode conter e tocar (formas de segredo, caminhos protegidos, tamanho)
│   ├── log_redaction.py        Redação pura de segredos (KEY=VALUE, tokens Bearer, blocos PEM)
│   ├── inventory.py            Varredura de manifestos + verificações de saúde systemd/HTTP
│   ├── incident.py             Contrato MaintenanceIncident / IncidentBatch
│   ├── edge_agent.py           reúne as peças num NodeSnapshot
│   ├── control_plane.py        Carregador de instantâneos só de leitura + renderizador de relatório em texto
│   ├── diagnosis.py            Entrega 2: sugestão de diagnóstico assistida por IA, agnóstica quanto ao fornecedor
│   ├── change_proposal.py      Entrega 3: ciclo de vida imutável de ChangeProposal, aprovado por uma pessoa
│   ├── canary_deploy.py        Entrega 4: preparar + aplicar + verificar + promover, só aprovado
│   ├── verification.py         Entrega 5: volta a executar a verificação real por trás de um incidente
│   ├── cli.py                  subcomandos edge e control
│   ├── incident_store.py       A camada durável e sem duplicados de incidentes: um registo aberto por (nó, componente), resolvido só quando esse componente foi reverificado e está limpo
│   ├── config.py               Ficheiro de configuração, tudo desligado
│   ├── incident_transport.py   Canal assinado periferia-controlo
│   ├── edge_service.py         O que a periferia responde no canal
│   ├── healing_bridge.py       Transições do vigilante em incidentes
│   ├── notify.py               Eventos de incidente para o broker MQTT
│   ├── messages.py             Texto de avisos em oito idiomas
│   ├── multinode_canary.py     Canário multinó com reversão
│   ├── llm_propose.py          Proposta pendente de um modelo
│   ├── metrics.py              Texto Prometheus do armazém
│   └── cli_extra.py            Comandos que usam a configuração
├── tests/                      Testes reais para os 11 módulos, incl. um fixture local http.server, um fornecedor de IA simulado e um repositório git real e descartável para a implementação canário
├── deploy/                     O ficheiro de política de exemplo da implementação canário
├── docs/                       documentos do projeto
├── images/                     Multimédia e ícones da aplicação
├── tools/                      ferramentas do projeto e verificações da CI
├── .github/                    fluxo de CI e modelos de problemas
├── build.sh / build.bat        venv + instalação editável + verificação de compilação + testes
├── run.sh / run.bat            Demonstração real de edge collect + control show (sem argumentos), ou reencaminha um comando real da CLI
├── bump_version.py             Subida de versão ao estilo conta-quilómetros (executada só pelo comando `bump` explícito)
├── bump_manifest_version.py    Sincroniza a versão do hydra-umc.project.json com a nativa (--sync)
├── CHANGELOG.md                o que mudou em cada versão
├── build-test.sh               verificação de compilação sem alterações
├── hydra-umc.project.json      manifesto: versão, maturidade, família
├── pyproject.toml              metadados do pacote
└── test.sh                     executa os testes
```

</details>

## 🗺️ Roteiro e limites conhecidos

**Limites conhecidos hoje**

As Entregas 1-5 trazem **provas**, **diagnóstico**, **alteração aprovada por uma pessoa**, **implementação canário** e **verificação**, e a configuração pode acrescentar, cada uma desativada até ser ativada: um canal autenticado entre periferia e controlo, uma ponte a partir do vigilante de nós, notificações para o broker, um canário em vários nós, uma proposta redigida por um modelo local (sempre pendente, nunca aplicada) e métricas para o Prometheus. O que falta:

- Nada disto correu numa frota real: o canal, o canário multinó, o broker e o servidor de modelo são testados aqui com nós simulados, um broker simulado e um servidor de modelo simulado.
- O vigilante de nós escreve as suas transições como texto no seu diário; um evento `transition` estruturado aí substituiria a leitura desse texto.
- O transporte é compatível ao nível do protocolo com o do servidor de desenvolvimento, mas cada repositório guarda a sua própria cópia até o SDK partilhar um contrato.
- Um rascunho do modelo é verificado contra o checkout (`git apply --check`) e a política; executá-lo numa sandbox do servidor de desenvolvimento e exigir um resultado antes/depois reproduzido precisa de contratos de outros repositórios.

## 🌍 Idiomas

Este README e os documentos do repositório existem em oito idiomas: inglês, espanhol, alemão, francês, italiano, japonês, chinês e português (Portugal). São escritos em conjunto e a CI verifica que os oito ficheiros têm as mesmas secções e as mesmas ligações. Este repositório não tem ecrã nem catálogo de mensagens próprios, por isso não há textos de interface para traduzir.

## 🔗 Projetos relacionados

Este projeto faz parte do ecossistema de robótica HYDRA-UMC do mesmo autor (JuanenRac / Electro Hobby 3D). Vale a pena conhecê-los, porque um pedido pode ser, na verdade, sobre um destes e não sobre este repositório.

**Diretamente relacionados**
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — deteta, instala e atualiza cada cópia do ecossistema. Uma implantação canário aqui segue o mesmo padrão de atomicidade por verificação mas é uma implementação própria, não uma chamada ao atualizador, pelo que os dois podem divergir: o atualizador recusa avançar em fast-forward uma cópia que leva um commit local de um canário, e indica qual.
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — outro irmão de «Operações do ecossistema»: constrói uma imagem nova e totalmente atual do CM5 em vez de observar uma que já está a correr.
- **[HYDRA-UMC-DEV-SERVER](https://github.com/JuanenRac/HYDRA-UMC-DEV-SERVER)** — anfitrião de desenvolvimento reproduzível que constrói candidatos e coordena a sua fila de tarefas durável com o ciclo de vida de incidentes deste projeto; nunca aprova as suas próprias tarefas.
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — um vigilante real de saúde da frota por gRPC, com repetição/recuo próprios e deteção de identidade incoerente - uma preocupação relacionada mas distinta (saúde em direto dos nós da frota por gRPC) da recolha de evidências por manifesto/systemd/HTTP e do ciclo de vida de incidentes deste projeto.

**Também fazem parte do ecossistema**

*Hardware e plataforma centrais*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — o desenho da placa-mãe do braço robótico: anfitrião NVIDIA Jetson Orin NX + STM32H757 de dois núcleos (a CM5 fica como banco piloto), pensado para orquestrar até 8 braços de ferramenta por CAN-OTA/SPI-OTA (firmware numa fase inicial; ainda sem placa montada).
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — camada de produto reproduzível do Raspberry Pi OS para o CM5: agente só de leitura, configuração/perfis validados, aprovisionamento Wi-Fi de primeiro contacto.
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — o contrato JSON-Schema partilhado e a fronteira de software de controlo de trabalhos contra a qual cada bridge valida os seus comandos (não é uma função de segurança certificada).

*Backend central e clientes*
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — o back-end headless real (REST/WebSocket) com que todos os clientes de controlo realmente comunicam.
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — painel web de controlo com visualização 3D em tempo real de vários robôs.
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — centro de comando de enxame para desktop (PySide6) para vários servidores ao mesmo tempo.
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — aplicação Android nativa de controlo, com início de sessão biométrico e um companheiro Wear OS emparelhado.
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — aplicação de controlo para iOS/iPadOS (SwiftUI) com sincronização WebSocket em tempo real.
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — interface tátil nativa para o ecrã tátil DSI de 7" integrado, executada no próprio CM5.
- **[HYDRA-UMC-EDITOR-URDF](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-URDF)** — criador/editor gráfico de URDF para desktop que envia os modelos concluídos para o catálogo do STUDIO.
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — editor de modelos STL para desktop que transforma/substitui/remove/adiciona peças reais no mesmo catálogo de modelos que o HYDRA-UMC-EDITOR-URDF também edita.
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — fronteira de coordenação para frotas AGV/AMR através de um publicador MQTT VDA 5050 (testado apenas contra uma frota emulada).
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — coordenador de células CNC de alto nível com acesso ao estado GRBL e aos bytes de controlo (testado apenas contra um emulador).
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — fronteira de coordenação para droides com patas/humanoides, com um emissor de comandos para o Boston Dynamics Spot (testado apenas contra um emulador).
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — coordenador de células laser que lê 3 sinais GPIO (chave, caixa e interlock) (testado apenas contra um chip simulado; não pode armar nem disparar um laser).
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — coordenador seguro de fluxo de placa de alto nível para pick-and-place com OpenPnP.
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — fronteira de coordenação segura para impressoras 3D Moonraker/Klipper, com comandos de trabalho reais protegidos por portas.
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — coordenador com um transporte ROS 2 baseado em rclpy importado sob demanda (ainda não executado contra uma instalação ROS 2).
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — fronteira de coordenação para UAV com câmara, com um emissor de comandos MAVLink (testado apenas contra um emulador).

*Plataforma de ferramentas URTC*
- **[URTC](https://github.com/JuanenRac/URTC)** — firmware da placa física Universal Robot Tool Controller, mais de 25 perfis de ferramenta por barramento CAN.
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — ferramenta gráfica de gravação para desktop das placas URTC, por CAN-OTA e também SWD/JTAG de chip completo.
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — ferramenta de diagnóstico CAN em tempo real para desktop das placas URTC, com um painel por perfil de ferramenta.
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — alternativa no navegador ao URTC-TESTER através da Web Serial API, sem instalação local.
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — gateway à frente do barramento CAN do URTC: lista de identificadores permitidos, limite de taxa e chave de sessão; software testado num computador, ainda não num barramento real.

*Nó de IA de visão (Hailo-8)*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — centro de integração do pipeline de visão Hailo-8, com uma verificação real de prontidão de hardware por fase.
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — registo real de modelos compilados com verificação segura de carga por arquitetura Hailo e soma de verificação.
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — pipeline GStreamer real e gerador de configuração MediaMTX com uma fronteira de integração HailoRT real.
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — lei de correção de servovisão baseada em posição com autorização condicionada ao estado da zona; ainda sem estimativa de pose por câmara.
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — lógica v0 de violação de zonas, atualidade da calibração e pedido de E-STOP que lê as posições dos objetos de um ficheiro; nenhum detetor a alimenta e ainda não há E-STOP físico ligado.

*Nó de IA cognitiva (Hailo-10)*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — centro de integração do pipeline cognitivo do Hailo-10 (orquestração de LLM/VLA/voz).
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — codificação/descodificação real de tokens de ação e geração de trajetórias para um modelo Visão-Linguagem-Ação.
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — front-end de voz real (VAD + analisador de intenções) com um relé para o Watch limitado e sujeito a confirmação - não tem superfície de notificação de saída, por isso este projeto publica os seus eventos de incidente no broker do ecossistema.
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — decomposição real de tarefas baseada em regras e recuperação semântica de erros sobre os códigos de erro do MCU.
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — pesquisa real de documentos TF-IDF só com a biblioteca padrão sobre a documentação Markdown deste ecossistema.
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — técnico de manutenção de IA local, protegido por políticas, para o próprio ecossistema: observa, diagnostica e propõe correções; os dois níveis de maior risco não estão implementados de propósito.

*Orquestração e enxame*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — centro de integração com um contrato real de relatório de saúde gRPC/Protobuf e uma máquina de estados de missões.
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — fila real de trabalhos por prioridade com deduplicação, sobre uma API HTTP real.
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — planeador real de trajetórias 3D baseado em RRT com validação real de colisões com obstáculos e espaço de trabalho.
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — sincronização real de estado CRDT LWW-Element-Map, testada por propriedades para a convergência de várias células.

*Gémeo digital e simulação*
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — centro de integração do motor de gémeo digital, com um contrato real de sincronização de compatibilidade de versões.
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — encaminhador hardware-in-the-loop com um interlock de software de colisão entre a simulação e o hardware real (testado sem hardware real).
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — cinemática direta real e validação de limites de juntas sobre um subconjunto real de URDF.
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — gerador procedural real de cenas 2D com exportação de anotações YOLO/COCO.

*Dados e análise*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — armazém real de séries temporais sobre sqlite3 com uma API HTTP real de ingestão/consulta.
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — detetor real de anomalias por FFT e linha de base estatística, com monitorização de deriva.
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — cálculo real de OEE/disponibilidade sobre o histórico do DATALAKE, com exportação CSV reprodutível.
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — pipeline real de ingestão CAN/WebSocket para o DATALAKE, com deduplicação por sequência.

*Gateway industrial*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — centro de integração que retransmite para protocolos industriais, com uma camada real de lista de comandos permitidos e contrapressão.
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — espaço de endereços OPC-UA real, verificado com uma sessão de cliente real do protocolo binário.
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — broker MQTT real com autenticação opcional por cliente e ACL de tópicos.
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — endpoints XML MTConnect `/probe` e `/current` reais com saída em modo degradado.

*Ferramentas complementares*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — painéis de Resumos Inteligentes e Realce de Anomalias sobre o DATALAKE/ANOMALY-DETECTOR, com um recurso estatístico honesto.
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — CLI da frota com um contrato de códigos de saída real e estável, um cliente vivo genuíno da API do HYDRA-UMC-SERVER.
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — aplicação companheira WearOS com padrões de alerta tátil e um relé de voz para o telemóvel emparelhado (ainda não executada num relógio físico).
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — catálogo de capacidades de adaptadores externos, só GET por desenho.
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — firmware de um rack de montagem de placas com descodificação real do ID da ferramenta e lógica de pré-aquecimento Smart Idle.
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — firmware mais um companheiro de visão em Python real para uma cabeça de ferramenta de inspeção térmica/RGB.

## 📚 Documentação

Onde ler mais:

* **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — cada subcomando, as suas opções e o contrato de códigos de saída.
* **[docs/INCIDENT_CONTRACT.md](docs/INCIDENT_CONTRACT.md)** — a forma JSON real de `MaintenanceIncident`/`NodeSnapshot`.
* **[docs/DIAGNOSIS.md](docs/DIAGNOSIS.md)** — o contrato real da Entrega 2, fornecedores, credenciais e fronteira de segurança.
* **[docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md)** — o contrato real das Entregas 3-5, a sequência completa preparar/aplicar/verificar/promover e um exemplo de fluxo real do operador.
* **[docs/OPTIONAL_FEATURES.md](docs/OPTIONAL_FEATURES.md)** — cada funcionalidade opcional (canal autenticado, ponte do vigilante de nós, notificações para o broker, canário multinó, proposta redigida por um modelo, métricas), o seu interruptor e os seus limites.
* [Base de segurança do ecossistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [Modelo de ameaças do ecossistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [Registo de alterações deste repositório](CHANGELOG.md)
* [Licença deste repositório](LICENSE.md)

## 🤝 Contribuir e comunidade

* Antes de um pull request execute `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py` (ou `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`): tem de imprimir `CI_VALIDATION=PASS`. Não execute `build.sh` nem `build.bat` para esta verificação; compilar não é verificar.
* Os oito README são escritos a partir de uma única fonte em HYDRA-UMC-DOCS; não os edite à mão. Altere a fonte e escreva-os de novo com `tools/make_readmes.py`.
* Não afirme num README o que não foi executado: diga «simulado» ou «não testado em hardware» quando for a verdade.
* Consulte [CONTRIBUTING.md](CONTRIBUTING.md), o [código de conduta](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) e [SUPPORT.md](SUPPORT.md).

## 👤 AUTOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENÇA

GPL-3.0-or-later - [LICENSE](LICENSE).

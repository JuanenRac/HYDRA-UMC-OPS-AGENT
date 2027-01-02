<!-- =============================================================================
HYDRA-UMC-OPS-AGENT - Maintenance-incident coordinator
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-OPS-AGENT banner" width="100%">
</p>

# 🩺 HYDRA-UMC-OPS-AGENT

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | 🇯🇵 <b>日本語</b> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🔎 エコシステム全体を対象とした、読み取り専用の保守インシデント可観測性

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.11%2B-blue.svg" alt="Language">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="Core">
  <img src="https://img.shields.io/badge/Tests-671%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.2.9-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-0F6CBD.svg" alt="Maturity">
</p>

---

> **安全性とセキュリティの現状:** このエコシステムは認証された安全システムではありません。ハードウェアの E-STOP 経路、ファームウェアが強制する制限やインターロックはまだありません。動作コマンドはベンチ上で実機を動かし、停止させました。対象は独自ファームウェアの Parol6 アーム、3D プリンター、CNC、ピックアンドプレース機です(レーザーは未実施)。CAN による停止チェーンは実装済みですが、コンピューター上でしか試験していません。ここでの停止はいずれも安全機能ではありません。ファームウェアイメージは CRC-32 と Ed25519 署名で検査し、リリースビルドは公開済みの開発用鍵を拒否します(リレーの先の URTC のブートローダーは共有鍵を使わなくなりました。メイン基板が公開鍵の表に対して Ed25519 のレコードを検証し、拡張ボードはメイン基板がそのイメージ自体を確認した場合にだけイメージをインストールします)。TLS と相互 TLS は任意で、既定では無効です。独自基板はまだ実装も試験もされていません。ここに書かれた内容を人の安全のために頼る前に、[セキュリティベースライン](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)と[脅威モデル](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)をお読みください。

---

## 📋 ひと目で

| | |
|---|---|
| バージョン | `0.2.9` |
| 成熟度 | 機能する |
| テスト | 671 (`python -m pytest -q tests`) |
| 技術 | Python 3.11+ / JSON Schema / systemd (edge role, Linux only) / two optional AI provider APIs (provider-agnostic diagnosis) / git (staging clone + git apply for the real canary deploy path) |
| 対象 | HYDRA-UMC セルの Raspberry Pi CM5 |
| 実機での確認 | 対象外：ここにあるものはハードウェア上では動きません |

**移動：** [概要](#-概要) · [アーキテクチャ](#-アーキテクチャ) · [機能](#-機能) · [クイックスタート](#-クイックスタート) · [テスト](#-テスト) · [リポジトリの構成](#-リポジトリの構成) · [関連プロジェクト](#-関連プロジェクト)

## 🚦 プロジェクトの状況

各行はこのリポジトリの一部分で、信号は今日どこまで進んでいるかを示します。計画ではなく、リポジトリが示せるもの（テスト、ビルド、実行）に基づいて書かれています。

🟢 完了・検証済み · 🟡 動作する（既知の制限あり） · 🟠 一部のみ、または未検証 · 🔴 未実装または動作しない · ⚪ 対象外

| 領域 | 状態 | ここでの意味 |
|---|---|---|
| ソフトウェア | 🟡 | 主な目的では動作します。足りない点はこの README の正直さの確認に書かれています |
| テスト | 🟢 | 自動テスト 671 件。変更のたびに実行されます |
| 実機 | ⚪ | 対象外：ここにあるものはハードウェア上では動きません |
| インターフェースとプロトコル | 🟡 | 提供するルートやメッセージは文書化され、クライアントで試験済みです。すべてのクライアントがまだ使ったわけではありません |
| 連携 | 🟡 | CM5 のテストベンチで他のサービスと一緒に動作し、メッセージは SDK の共通契約に従います |
| セキュリティ | 🟡 | アクセス制御、入力の制限、署名のいずれかは実装されコンピューター上で試験済みですが、プロジェクト外の誰もレビューしていません |
| デプロイ | 🟡 | CM5 のテストベンチにインストーラーとユニット付きのサービスとして導入され、更新のたびに再起動されます |
| 運用 | 🟠 | ログは出力しますが、メトリクスや健全性のエンドポイントはまだありません |
| アップデート | 🟡 | HYDRA-UMC-UPDATER で更新します（署名付きトレイン、バックアップ、ロールバックはコンピューター上で試験済み） |
| ドキュメント | 🟢 | 8 言語の README。変更のたびにマニフェストと照合されます |

## 🎯 概要

HYDRA-UMC-OPS-AGENT は、HYDRA-UMC/URTC エコシステムの保守インシデント
コーディネーターです。唯一の実際のライフサイクル——**証拠 → 診断 →
人による承認済みの変更 → HYDRA-UMC-UPDATER 経由のカナリアデプロイ →
検証**——を担い、エコシステムの他の場所に既に存在する推論・更新・MCU
安全ロジックを再実装することはありません。本プロジェクトは今や、そ
のライフサイクルの 6 段階のうち 5 段階を届けています: **証拠**、
**診断**、**人による承認済みの変更**、**カナリアデプロイ**、そして
**検証**です。

2 つの役割、1 つのパッケージ。設定で有効にすると認証済みチャネルで結ばれます(無効なら保存したスナップショットファイル):

1. **エッジ役割** (`edge collect`) - 観測対象のマシン(実際の CM5 セル、
   または開発者自身のワークステーション)上で直接実行されます。兄弟
   関係にある各チェックアウトを、それぞれ自身の
   `hydra-umc.project.json` を求めてスキャンし、任意で 1 つ以上の
   systemd ユニットと HTTP ヘルスエンドポイントをチェックし、見つかっ
   た実際の問題ごとに本物の `MaintenanceIncident` を導出します——きれ
   いなスキャンはゼロ件のインシデントを生み、合成された「全て OK」を
   生むことは決してありません。同じ実行から生まれたすべてのインシデ
   ントは 1 つの相関 ID を共有します。
2. **コントロールプレーン役割** (`control show`) - 開発ホスト上で実行
   され、保存されたスナップショットファイルを読み取り専用でレンダリ
   ングします: プロジェクト一覧、ヘルスチェック結果、そして最も深刻な
   ものから順に並べられたすべてのインシデント。読み取るファイルを決
   して変更せず、この納品ではここからインシデントを「解決」したり確
   認したりすることもありません。
3. **診断** (`control diagnose`) - こちらもコントロールプレーン役割
   で実行されます。既に秘匿化済みのインシデントを AI プロバイダー
   (任意のプロバイダー——`anthropic` と OpenAI が標準で組み込まれてい
   ます、[docs/DIAGNOSIS.md](docs/DIAGNOSIS.md) を参照)に送信し、提
   案された根本原因の説明をプレーンテキストで受け取ります——人が読む
   ための提案であり、決して決定ではありません。
4. **人による承認済みの変更** (`control propose` / `approve` /
   `reject`) - 本物で不変の `ChangeProposal`(統一 diff、説明、根拠)
   が `pending` から `approved`/`rejected` へと**正確に一度だけ**遷移
   し、常に実名の実在する人物に帰属します。
   [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md) を参照してく
   ださい。
5. **カナリアデプロイ** (`control deploy-canary`) - `approved` 状態の
   提案以外に対しては実行を拒否します。diff を独立したステージングク
   ローンに適用し、そこでターゲットプロジェクト自身の本物の
   build-test コマンドを実行し、それが成功した場合にのみ(以前のチェ
   ックアウトを本物のバックアップとして保持しながら)昇格します——それ
   以外の場合、実際のチェックアウトが触られることは決してありません。
6. **検証** (`control verify`) - 納品 1 自身の関数を使って、そのイン
   シデントを最初に発生させた正確に同じ実際のチェックを再実行し、そ
   れが本当に解決されたことを確認します。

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

上記の完全かつ本物のオペレーターフローについては
[docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md) を参照してくださ
い。この納品にはデフォルト/無引数の呼び出しも GUI も存在しません——
完全かつ本物のコマンド面については
[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) を参照してください。

## 🧩 HYDRA-UMC での役割

**HYDRA-UMC-OPS-AGENT** はエコシステムの保守インシデントのコーディネーターです。証拠、診断、人が承認した変更、`HYDRA-UMC-UPDATER` によるカナリアデプロイ、検証という 1 つのライフサイクルを担い、推論、更新、コントローラーの安全ロジックは再実装しません。現在、デプロイは CM5 試験用ベンチのアップデーター経由で行われます。目標プラットフォームの NVIDIA Jetson Orin NX 16 GB は設計であり、製作も試験もされていません。

## 🏛️ アーキテクチャ

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-OPS-AGENT architecture" width="100%">
</p>

### アーキテクチャと設計上の決定

- **インシデントは導出されるものであり、宣言されるものではありません。**
  `IncidentBatch` の `add_*` メソッドは、調べた対象が実際に健全だった
  場合に `None` を返します。きれいな観測からインシデントを捏造する
  コードパスはなく、本物のインシデントを黙って捨てるコードパスもあり
  ません。
- **プロトコル境界は正直に劣化し、決して推測しません。**
  `check_systemd_unit_health()` は、`systemctl` が `PATH` に無い瞬間
  に専用の `SystemdUnavailableError` を送出します——これはこの開発マ
  シンでは毎回、また systemd を持たないあらゆるホストでも起こります
  ——捏造した「inactive」ステータスを報告する代わりに。
  `check_http_health()` は、本物のネットワーク障害(`status_code is
  None`)を、本物だが健全でない HTTP 応答と区別可能なままにします。
- **redaction(秘匿化)は、ここで最もセキュリティ上重要なコードです。**
  `log_redaction.py` は純粋で依存関係のないテキスト変換であり、他の
  何かがそれを利用する前に、それ自身のテストでカバーされています。
  キー名の一致は、秘密の名前を本物の識別子トークン(`DB_PASSWORD`、
  `api-key`)の部分文字列として探す必要があり、`\b` で区切られた単語
  として探してはいけません——正規表現では `_` は単語文字なので、素朴
  な `\bpassword\b` は `DB_PASSWORD` に決して一致しません。
  `MaintenanceIncident.to_dict()` は、呼び出し元が既に上流で秘匿化し
  ていたとしても、シリアライズ時に `symptom` に対して再度
  `redact_secrets()` を実行します——コピー&ペーストされたログ行を運ぶ
  可能性が最も高いフィールドに対する多層防御です。
- **`MaintenanceIncident`/`NodeSnapshot` 契約は、明示的な「CONTRATO
  MINIMO(最小契約)」に意図的にフィールド単位で固定されています。**
  [docs/INCIDENT_CONTRACT.md](docs/INCIDENT_CONTRACT.md) を参照してく
  ださい。本物の AI プロバイダーやチケットシステムと話す将来の納品は、
  2 つの非互換な形の間で変換する必要が決してあってはなりません。
- **診断はプロバイダーに依存しない設計です。** `diagnose_incident()`
  は最小限の `AIProvider` プロトコルのみに依存しており、特定の AI ベ
  ンダーがコアロジックにハードコードされることは決してありません。2
  つの実際のプロバイダー(`anthropic`、OpenAI)がオプションの extra とし
  て同梱されており、呼び出し元は同じ 1 メソッド契約を実装する任意の
  他のオブジェクトを渡すこともできます。
- **カナリアデプロイは、本物のビルドが変更が機能することを既に証明す
  るまで、本番のチェックアウトに一切触れません。** `deploy_canary()`
  は、与えられた提案自身の `status` が `approved` でない限り実行を拒
  否し、その後 diff を独立したローカルクローンにステージングし、その
  プロジェクト自身のビルドテストコマンドが本当にコード `0` で終了し
  た場合にのみ昇格します(2 回のリネームによるスワップ、以前のチェッ
  クアウトは本物のバックアップとして保持)——これは HYDRA-UMC-UPDATER
  自身の `install.py` が既に使用しているのと同じ「検証を経てからの原
  子的」パターンです。
- **提案は正確に一度だけ決定されます。** `approve_change()`/
  `reject_change()` は、`pending` 以外の状態に対して呼び出されると必
  ず `InvalidTransitionError` を送出します——2 度目の決定が最初の決定
  を黙って上書きすることは決してなく、すべての決定は本物の空でない名
  前に帰属します。
- **承認はフィールドではなく署名です。** `approve_change()` は、承認者自身の Ed25519 秘密鍵で、何を承認するかを正確に述べた内容（提案、diff の SHA-256、承認者、有効期限、対象チェックアウトのコミット、保護パスを許可するかどうか）に署名します。`deploy_canary()` は、承認者の*公開鍵*の登録簿に対して署名が検証できる場合にのみ受け付けるため、提案ファイルに書き込めるだけの人は何も承認できません。さらに、本物の秘密情報の形をしたものを含む diff や、宣言なしに CI・build-test・サービスのファイルに触れる diff は拒否され、build-test は最小限の環境で実行され、切り替えの前後でサービスを停止・ヘルスチェックして自動ロールバックでき、すべての提案・承認・デプロイ・ロールバック・整理はハッシュで連鎖した監査ジャーナルに追記されます。[docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md) を参照してください。
- **ポリシーファイルにあるコマンドだけが実行されます。** `control deploy-canary` は `--policy FILE`(既定は `OPS_AGENT_POLICY`、なければ `/etc/hydra-umc/ops-agent-policy.json`)を読み、そのプロジェクトについてファイルに載っている全く同じコマンド(単語ごとに比較)のときだけビルドテストコマンドを実行します。載っていないプロジェクト、載っていないコマンド、プロジェクトの任意の `allowed_paths` の外のパス、ファイルが無い・壊れている場合は、何も準備する前に拒否されます。`deploy/ops-agent-policy.json.example` に各プロジェクトの `build-test.sh` が載っています。
- **検証は同じ本物のチェックを再実行します。決して緩いチェックではあ
  りません。** `verify_incident_resolved()` は、納品 1 自身の
  `check_http_health()`/`check_systemd_unit_health()`/
  `check_project_manifest()` を直接呼び出します——このプロジェクトの
  どこにも、独立してドリフトしうる第二のヘルスチェック実装は存在しま
  せん。本物の `base_commit:`(検知時にベストエフォートで取得)を持つ
  マニフェストのインシデントは、さらに HYDRA-UMC-SDK が共有する
  `compare_runs()`「見せかけの成功」チェックに照らして検証
  されます——チェックアウト自身のコミットが本当に動いていなければな
  らず、ディスク上でファイルが直っているように見えるだけでは不十分で
  す。[docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md) を参照して
  ください。
- **通知は音声サービスではなくブローカー経由です。** インシデントのイベントはエコシステムの MQTT ブローカーに、設定で指定した言語で公開されます(既定では無効)。`HYDRA-UMC-VOICE-UI` にはアウトバウンドの機能がなく、そのために何かを発明することはしていません。
- **コアには標準ライブラリのみを使用します。** `edge collect`/
  `control show`/`control propose`/`control approve`/`control
  reject`/`control verify` は、依存関係を一切必要としません——HTTP
  チェックには `urllib.request`、systemd チェックには
  `subprocess`/`shutil.which`、カナリアデプロイの段階とマニフェストの
  インシデントの `base_commit:` 取得には `git` (Python パッケージでは
  なく、本物の外部バイナリ)を使用します。オプションの依存関係を必要
  とするのは `control diagnose`(`ai-*` extra)とマニフェストのインシ
  デントの `compare_runs()` 再検証(`sdk` extra)だけで、それぞれ実際
  に使う機能の分のみです。

## ✨ 機能

昇格したカナリアは、その変更をパッチファイルとしても残します。`git format-patch` でチェックアウトの外の `<プロジェクト>.canary-patches/<デプロイID>.patch` に書き出され、結果と監査記録に `patchPath` として報告されるため、ローカルのコミットを確認し、承知のうえで破棄できます。書き出しはベストエフォートで、デプロイの結果は変わりません。

任意機能はすべて、`ops-agent.json` で有効にするまで無効です(`docs/OPTIONAL_FEATURES.md` を参照): `edge serve` と `control remote` はノードごとの秘密で署名されたチャネルで通信します(ノンス、時間窓、レート制限、SQLite に保持するリプレイ状態、既定はループバックのみ。経由したデプロイにも人の署名付き承認が必要です)。`edge healing-ingest` はノード監視の遷移をインシデントにします。インシデントのイベントは設定の言語で MQTT ブローカー(`hydra/ops/incidents/<ノード>`)に公開されます。`control canary-rollout` は承認済みの提案をまず少数のノードに適用して監視し、その後は段階的に進めるか、すべて元に戻します。`control propose-from-diagnosis` はローカルモデルに diff を依頼し、生成物として印を付けた保留中の提案にします(`--yes` では承認できず、承認者はモデルが書いたことに署名します)。`control metrics` は Prometheus 形式のテキストを出力します。

## 🚀 クイックスタート

Python 3.11 以上が必要です。

```bash
./build.sh  # Linux, macOS (build.bat on Windows)
./run.sh    # demo: edge collect on a throwaway sample project, then control show
./run.sh edge collect --node-name n --projects-root DIR --out FILE
./run.sh control show snapshot.json
```

## 🧪 テスト

`python -m pytest -q tests` で自動テスト 671 件を実行します。 ハードウェアも、このマシンの外にあるものも必要ありません。

CI は `HYDRA_UMC_CI=1 python tools/ci_validate.py` を実行し、マニフェスト、文書、8 つの README、図を検査します。

## 🏗️ ビルドとリリース

```bash
chmod +x build.sh   # 初回のみ
./build.sh          # .venv を作成、pip install -e ".[dev]"、コンパイルチェック + テスト
./run.sh                                          # 本物のデモ: 使い捨てのサンプルプロジェクトに対して
                                                   # edge collect を実行し、その後 control show
./run.sh edge collect --node-name n --projects-root DIR --out FILE
./run.sh control show snapshot.json
pip install -e ".[ai-anthropic]"                  # または .[ai-openai] - control diagnose にのみ必要
ANTHROPIC_API_KEY=sk-ant-... ./run.sh control diagnose snapshot.json --incident-id <id>
./run.sh control propose snapshot.json --incident-id <id> --project-name NAME --description "..." --diff-file fix.diff --rationale "..." --out proposal.json
./run.sh control keygen --name you --key-out you.pem --public-out you.pub
./run.sh control approve proposal.json --approved-by you --key you.pem --live-root PATH
./run.sh control deploy-canary proposal.json --live-root PATH --build-test-command "bash build-test.sh" --approvers approvers.json --policy ops-agent-policy.json
pip install -e ".[signing]"                       # needed to sign and to verify approvals (cryptography)
pip install -e ".[sdk]"                           # マニフェストのインシデントの base_commit を再検証する場合のみ必要
./run.sh control verify snapshot.json --incident-id <id>
```

Windows では: 先に `build.bat`、その後 `run.bat`(引数なしの場合は同じ
デモ) / `run.bat edge collect ...` / 上記の `control ...` サブコマン
ドのいずれか。`build-test.sh`/`.bat` は、このプロジェクト自身の CI
が実行するのと同じコンパイルチェック(Python の構文のみ)を、プロジ
ェクトのバージョンや CHANGELOG に触れずに実行します——ただしそれ自
体はテストスイートを実行しません。CI は `pytest` を別の、より後の
ステップとして実行します。完全なローカルテストスイートには
`./build.sh`/`build.bat`(または直接 `pytest tests/`)を実行してくだ
さい。

**トラブルシューティング**

- `edge collect` が毎回の実行で `systemdAvailable: false` を報告する:
  このホストには本当に `PATH` に `systemctl` がありません(非 Linux の
  開発マシンすべて、および一部の最小限の Linux コンテナ)——これは想
  定どおりの正直な劣化であり、バグではありません。
  [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) を参照してください。
- `control show` が `ERROR: ...` で失敗する: スナップショットファイル
  が存在しないか、有効な JSON でないか、本物のスナップショットオブジ
  ェクトではありません——`edge collect` を再実行し、その `--out` パス
  を確認してください。
- `control diagnose` が `ERROR: the optional '<provider>' package is
  not installed` で失敗する: `--provider` に合わせて先に
  `pip install -e ".[ai-anthropic]"` または `".[ai-openai]"` を実行し
  てください。
- `control diagnose` が `ERROR: no ... API key available` で失敗す
  る: 実行前に `ANTHROPIC_API_KEY`/`OPENAI_API_KEY` を設定してくださ
  い。
- `control deploy-canary` が `ERROR: refusing to deploy ...` で失敗す
  る: その提案がまだ `approved` になっていません——先に
  `control approve` を実行してください。
- `control deploy-canary` が `ERROR: ... signed approval` / `not a registered approver` / `expired` / `approved for commit` で失敗する：承認が無い、登録簿に無い鍵で行われた、期限切れ、またはチェックアウトの別の状態に対して与えられたものです。`control approve --key あなたの鍵 --live-root パス` で承認し直してください。ファイルを編集して承認した提案や、承認に署名が付く前の提案は受け付けられません。
- `control deploy-canary` が `promoted: false` を報告する: 結果 JSON
  内の `buildOutput` を読んでください——ステージングビルドが本当に失
  敗しており、本番のチェックアウトには一切触れられていません。
  [docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md) を参照してく
  ださい。

## 📂 リポジトリの構成

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-OPS-AGENT" width="100%">
</p>

<details>
<summary>ツリーのテキスト版</summary>

```text
HYDRA-UMC-OPS-AGENT/
├── src/hydra_umc_ops_agent/    ソースコード
│   ├── __init__.py             パッケージバージョン
│   ├── _atomic.py              ストア・提案・結果のための永続的かつアトミックなファイル書き込み
│   ├── approval_signing.py     承認の Ed25519 署名; 承認者の登録簿
│   ├── audit_journal.py        ハッシュで連鎖する追記専用の監査ジャーナル
│   ├── diff_policy.py          diff が含められるもの・触れられるもの(秘密情報の形、保護パス、サイズ)
│   ├── log_redaction.py        純粋な秘密の秘匿化(KEY=VALUE、Bearer トークン、PEM ブロック)
│   ├── inventory.py            マニフェストスキャン + systemd/HTTP ヘルスチェック
│   ├── incident.py             MaintenanceIncident / IncidentBatch 契約
│   ├── edge_agent.py           各部品を 1 つの NodeSnapshot にまとめる
│   ├── control_plane.py        読み取り専用スナップショットローダー + テキストレポートレンダラー
│   ├── diagnosis.py            納品 2: プロバイダーに依存しない AI 支援診断の提案
│   ├── change_proposal.py      納品 3: 不変で人による承認済みの ChangeProposal ライフサイクル
│   ├── canary_deploy.py        納品 4: ステージング + 適用 + 検証 + 昇格、承認済みのみ
│   ├── verification.py         納品 5: インシデントの背後にある本物のチェックを再実行
│   ├── cli.py                  edge と control のサブコマンド
│   ├── incident_store.py       永続的で重複を排除したインシデント層: (ノード, コンポーネント) ごとに未解決レコードを1件、再確認して正常だった場合のみ解決
│   ├── config.py               設定ファイル(機能はすべて無効が既定)
│   ├── incident_transport.py   署名付きのエッジ-制御チャネル
│   ├── edge_service.py         チャネルでエッジが応答する操作
│   ├── healing_bridge.py       ノード監視の遷移をインシデントへ
│   ├── notify.py               インシデントを MQTT ブローカーへ
│   ├── messages.py             通知文(8 言語)
│   ├── multinode_canary.py     ロールバック付き複数ノードカナリア
│   ├── llm_propose.py          モデルが作る保留中の提案
│   ├── metrics.py              ストアの Prometheus テキスト
│   └── cli_extra.py            設定を使うコマンド
├── tests/                      11 モジュールすべてに対する本物のテスト、ローカル http.server フィクスチャ、模擬 AI プロバイダー、カナリアデプロイ用の本物の使い捨て git リポジトリを含む
├── deploy/                     カナリアデプロイのポリシーファイルの例
├── docs/                       プロジェクトの文書
├── images/                     メディアとアプリアイコン
├── tools/                      プロジェクトのツールと CI の検査
├── .github/                    CI ワークフローと Issue テンプレート
├── build.sh / build.bat        venv + 編集可能インストール + コンパイルチェック + テスト
├── run.sh / run.bat            本物の edge collect + control show デモ(引数なしの場合)、または本物の CLI コマンドを転送
├── bump_version.py             明示的なバージョン更新
├── bump_manifest_version.py    hydra-umc.project.json のバージョンをネイティブのものと同期(--sync)
├── CHANGELOG.md                各バージョンの変更点
├── build-test.sh               変更を伴わないビルド確認
├── hydra-umc.project.json      マニフェスト：バージョン、成熟度、ファミリー
├── pyproject.toml              パッケージのメタデータ
└── test.sh                     テストを実行
```

</details>

## 🗺️ ロードマップと既知の制限

**現時点の既知の制限**

納品 1-5 は**証拠**、**診断**、**人による承認済みの変更**、**カナリアデプロイ**、**検証**を届けます。設定で次のものを追加できますが、有効にするまではいずれも無効です: エッジとコントロール間の認証済みチャネル、ノード監視からのブリッジ、ブローカーへの通知、複数ノードにまたがるカナリア、ローカルモデルが作成する提案(常に保留で、適用されることはありません)、Prometheus 向けのメトリクス。残っているもの:

- これらは実際の台数では動かしていません。チャネル、複数ノードのカナリア、ブローカー、モデルサーバーは、模擬ノード、模擬ブローカー、模擬モデルサーバーでここでテストしています。
- ノード監視は遷移をテキストとしてジャーナルに書きます。構造化された `transition` イベントがあれば、そのテキストを読む必要がなくなります。
- 転送は開発サーバーのものとワイヤ互換ですが、SDK が契約を共有するまで各リポジトリが自分のコピーを持ちます。
- モデルの下書きはチェックアウト(`git apply --check`)とポリシーに対して検証されます。開発サーバーのサンドボックスで実行し、再現した前後の結果を求めるには、他のリポジトリの契約が必要です。

## 🌍 言語

この README とリポジトリの文書は、英語・スペイン語・ドイツ語・フランス語・イタリア語・日本語・中国語・ポルトガル語（ポルトガル）の 8 言語で提供されています。8 つのファイルは同時に書かれ、同じ節と同じリンクを持つことを CI が確認します。 このリポジトリには独自の画面もメッセージカタログもないため、翻訳すべきインターフェース文字列はありません。

## 🔗 関連プロジェクト

本プロジェクトは、同じ作者(JuanenRac / Electro Hobby 3D)による HYDRA-UMC ロボティクスエコシステムの一部です。リクエストが実はこの中のどれかについてのものである可能性があるため、知っておく価値があります。

**直接関連**
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — エコシステムの各チェックアウトを検出・インストール・更新します。ここのカナリアデプロイは同じ「検証による原子性」のパターンに従いますが、更新ツールを呼び出すのではなく独自の実装なので、両者は食い違うことがあります。更新ツールは、カナリアのローカルコミットを持つチェックアウトの早送り更新を拒否し、そのコミットを示します。
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — もう一つの「Ecosystem Operations」の兄弟プロジェクト: 既に稼働中のものを観測するのではなく、新しく完全に最新の CM5 イメージを構築する。
- **[HYDRA-UMC-DEV-SERVER](https://github.com/JuanenRac/HYDRA-UMC-DEV-SERVER)** — 再現可能な開発ホスト。候補をビルドし、その永続タスクキューを本プロジェクト自身のインシデントライフサイクルと協調させる。自分自身のタスクを承認することは決してない。
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — 独自のリトライ/バックオフとアイデンティティ不一致検出を備えた、実際の gRPC ベースのフリートヘルスウォッチドッグ——本プロジェクト自身のマニフェスト/systemd/HTTP による証拠収集とインシデントライフサイクルとは関連するが別個の課題(gRPC 経由のフリートノードのライブ健全性)。

**エコシステムの他のプロジェクト**

*コアハードウェア&プラットフォーム*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — ロボットアームのマザーボードの設計——NVIDIA Jetson Orin NX ホスト + デュアルコア STM32H757(CM5 はパイロット試験台として残る)、CAN-OTA/SPI-OTA 経由で最大 8 本のツールアームを統括することを目指す(ファームウェアは初期段階で、実装済みの基板はまだない)。
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — CM5 向けの再現可能な Raspberry Pi OS プロダクト層——読み取り専用エージェント、検証済み設定/プロファイル、WiFi 初回接続プロビジョニング。
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — すべてのブリッジが自身のコマンドを検証する共有 JSON-Schema 契約とソフトウェアのジョブゲート境界(認証済みの安全機能ではない)。

*コアバックエンド&クライアント*
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — すべての制御クライアントが実際に通信する、本物のヘッドレスバックエンド(REST/WebSocket)。
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — リアルタイムのマルチロボット 3D 可視化を備えたウェブ制御ダッシュボード。
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — 複数のサーバーを同時に扱えるデスクトップ(PySide6)スウォームコマンドセンター。
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — 生体認証ログインとペアリングされた Wear OS コンパニオンを備えたネイティブ Android 制御アプリ。
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — リアルタイム WebSocket 同期を備えた iOS/iPadOS 制御アプリ(SwiftUI)。
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — 本体搭載の 7 インチ DSI タッチスクリーン向けネイティブタッチ UI、CM5 自体に組み込み。
- **[HYDRA-UMC-EDITOR-URDF](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-URDF)** — 完成したモデルを STUDIO 自身のカタログへ送信するデスクトップ用グラフィカル URDF 作成/編集ツール。
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — HYDRA-UMC-EDITOR-URDF も編集する同じモデルカタログ内で、実在するパーツを変換/置換/削除/追加するデスクトップ STL モデルエディタ。
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — VDA 5050 MQTT パブリッシャーによる AGV/AMR フリートの調整境界(エミュレートしたフリートに対してのみテスト済み)。
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — GRBL ステータス/制御バイトへのアクセスを持つ、CNC セルの高レベルコーディネーター(エミュレーターに対してのみテスト済み)。
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — Boston Dynamics Spot コマンド送信機能を持つ、脚型/ヒューマノイドドロイドの調整境界(エミュレーターに対してのみテスト済み)。
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — キー/筐体/インターロックの GPIO 信号 3 系統を読み取るレーザーセルのコーディネーター(模擬チップに対してのみテスト済み。レーザーの武装や発射はできない)。
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — OpenPnP ピックアンドプレースの基板フローを安全に統括する高レベルコーディネーター。
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — 実際にゲート制御されたジョブコマンドを持つ、Moonraker/Klipper 3D プリンター向けの安全な調整境界。
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — 遅延インポートの rclpy ROS 2 トランスポートを持つコーディネーター(ROS 2 環境ではまだ実行していない)。
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — MAVLink コマンド送信機能を持つ、カメラ搭載 UAV の調整境界(エミュレーターに対してのみテスト済み)。

*URTC ツールプラットフォーム*
- **[URTC](https://github.com/JuanenRac/URTC)** — 物理的な Universal Robot Tool Controller 基板向けファームウェア、CAN バス経由の 25 以上のツールプロファイル。
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — URTC 基板用のデスクトップ GUI 書き込みツール、CAN-OTA およびフルチップ SWD/JTAG。
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — URTC 基板向けのデスクトップ CAN バスライブ診断ツール、ツールプロファイルごとに 1 パネル。
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — Web Serial API を使ったブラウザベースの URTC-TESTER の代替、ローカルインストール不要。
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — URTC の CAN バスの前に置くゲートウェイ：許可する識別子のリスト、レート制限、セッション鍵。コンピューター上でテスト済みで、実際のバスではまだ試していません。

*ビジョン AI ノード(Hailo-8)*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — Hailo-8 ビジョンパイプラインの統合ハブ、段階ごとの実際のハードウェア準備状況チェック付き。
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — Hailo アーキテクチャ/チェックサムによる安全読み込み検証を備えた、実際のコンパイル済みモデルレジストリ。
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — 実際の HailoRT 統合境界を持つ、実際の GStreamer パイプライン + MediaMTX 設定生成器。
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — ゾーン状態を条件に承認する Position-Based Visual Servoing 補正則。カメラによる姿勢推定はまだない。
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — ファイルから物体位置を受け取る、ゾーン侵入・キャリブレーション鮮度・E-STOP 要求の v0 ロジック。検出器は接続されておらず、物理 E-STOP もまだ配線されていない。

*コグニティブ AI ノード(Hailo-10)*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — Hailo-10 コグニティブパイプライン(LLM/VLA/音声オーケストレーション)の統合ハブ。
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — Vision-Language-Action モデル向けの、実際のアクショントークンのエンコード/デコードと軌道生成。
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — 確認ゲート付きの限定的な Watch リレーを備えた、実際の音声フロントエンド(VAD + 意図解析)——アウトバウンド通知の機能がないため、本プロジェクトはインシデントのイベントを代わりにエコシステムのブローカーへ公開します。
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — MCU エラーコードに対する、実際のルールベースのタスク分解と意味的エラー復旧。
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — このエコシステム自身の Markdown ドキュメントに対する、標準ライブラリのみの実際の TF-IDF 文書検索。
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — エコシステム自身のための、ローカルでポリシーゲート付きのAIメンテナンス技術者 — 観察、診断し、修正を提案する;最上位の2つのリスクレベルは意図的にまだ実装されていない。

*オーケストレーション&スウォーム*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — 実際の gRPC/Protobuf ヘルスレポート契約とミッションステートマシンを持つ統合ハブ。
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — 実際の HTTP API 上に構築された、優先度ベースの実際のジョブキュー(重複排除付き)。
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — 実際の障害物/ワークスペース衝突検証を備えた、実際の RRT ベースの 3D 経路プランナー。
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — 複数セルの収束についてプロパティテストされた、実際の CRDT LWW-Element-Map 状態同期。

*デジタルツイン&シミュレーション*
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — 実際のバージョン互換性同期契約を持つ、デジタルツインエンジンの統合ハブ。
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — シミュレーションと実機の間にソフトウェアの衝突インターロックを備えたハードウェア・イン・ザ・ループのルーター(実機なしでテスト済み)。
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — 実際の URDF サブセットに対する、実際の順運動学と関節限界検証。
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — YOLO/COCO アノテーションのエクスポート機能を持つ、実際のプロシージャル 2D シーンジェネレーター。

*データ&分析*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — 実際の取り込み/クエリ HTTP API を備えた、実際の sqlite3 ベースの時系列ストア。
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — ドリフト監視を備えた、実際の FFT + 統計ベースラインによる異常検知器。
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — DATALAKE の履歴に対する実際の OEE/稼働率計算、再現可能な CSV エクスポート付き。
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — シーケンス重複排除機能を備えた、DATALAKE への実際の CAN/WebSocket 取り込みパイプライン。

*産業用ゲートウェイ*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — 実際のコマンド許可リスト/バックプレッシャー層を持つ、産業用プロトコルへ中継する統合ハブ。
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — 実際のバイナリプロトコルクライアントセッションで検証された、実際の OPC-UA アドレス空間。
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — クライアント単位のオプション認証とトピック ACL を備えた、実際の MQTT ブローカー。
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — 縮退モード出力を備えた、実際の MTConnect `/probe` および `/current` XML エンドポイント。

*補完ツール*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — 誠実な統計フォールバックを備えた、DATALAKE/ANOMALY-DETECTOR 上のスマートサマリーと異常ハイライトパネル。
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — 実際の安定した終了コード契約を持つフリート CLI、HYDRA-UMC-SERVER 自身の API の本物のライブクライアント。
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — 触覚アラートのパターンとペアリング済みスマートフォンへの音声リレーを備えた WearOS コンパニオンアプリ(物理的なウォッチではまだ実行していない)。
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — 設計上 GET のみの外部アダプタ機能カタログ。
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — 実際の工具 ID デコードと Smart Idle 予熱ロジックを備えた、基板搭載ラック用ファームウェア。
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — サーマル/RGB 検査ツールヘッド向けの、ファームウェアと実際の Python ビジョンコンパニオン。

## 📚 ドキュメント

さらに読むには：

* **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — すべてのサブコマンド、そのフラグ、終了コード契約。
* **[docs/INCIDENT_CONTRACT.md](docs/INCIDENT_CONTRACT.md)** — `MaintenanceIncident`/`NodeSnapshot` の本物の JSON 形。
* **[docs/DIAGNOSIS.md](docs/DIAGNOSIS.md)** — 納品 2 自身の本物の契約、プロバイダー、認証情報、安全境界。
* **[docs/CHANGE_LIFECYCLE.md](docs/CHANGE_LIFECYCLE.md)** — 納品 3-5 自身の本物の契約、ステージング/適用/検証/昇格の完全な流れ、そして本物のオペレーターフローの例。
* **[docs/OPTIONAL_FEATURES.md](docs/OPTIONAL_FEATURES.md)** — すべての任意機能(認証済みチャネル、ノード監視ブリッジ、ブローカー通知、複数ノードカナリア、モデルが作る提案、メトリクス)とそのスイッチおよび上限。
* [エコシステムのセキュリティ基準](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [エコシステムの脅威モデル](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [このリポジトリの変更履歴](CHANGELOG.md)
* [このリポジトリのライセンス](LICENSE.md)

## 🤝 コントリビュートとコミュニティ

* プルリクエストの前に `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py`（または `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`）を実行してください。`CI_VALIDATION=PASS` と表示される必要があります。この確認に `build.sh` や `build.bat` は使わないでください。ビルドは検査ではありません。
* 8 つの README は HYDRA-UMC-DOCS の 1 つのソースから書かれます。手で編集しないでください。ソースを変更し、`tools/make_readmes.py` で書き直します。
* 実行していないことを README に書かないでください。事実であれば「シミュレーションのみ」「実機では未確認」と書きます。
* [CONTRIBUTING.md](CONTRIBUTING.md)、[行動規範](CODE_OF_CONDUCT.md)、[SECURITY.md](SECURITY.md)、[SUPPORT.md](SUPPORT.md) を参照してください。

## 👤 作者

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 ライセンス

GPL-3.0-or-later - [LICENSE](LICENSE).

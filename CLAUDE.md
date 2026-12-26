# sample-app の開発

Flask を使った備品管理 API の開発と保守。

## 準備

リポジトリをクローンしたら、以下を実行してください。

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## 開発の流れ

### テストの実行

```bash
.venv/bin/python -m pytest tests -v
```

すべてのテストが合格することを確認してから PR を出してください。

### acceptance テストについて

`tests/acceptance/` のテストは、人が認めた「こう操作したら、こうなる」の例です。CI が動かし、名前と合否を表にします。

- 機能を追加または変更するときは、テストを作る前に例を表で示して承認をもらいます。その後でテストを作成します。
- 承認された例は、テストが合格するように変更してはいけません。変更が必要だと思うときは、理由を説明して確認をとります。
- テスト名は「操作 → 結果」の形にします。名前だけを読んで意図が分かるように書いてください。

### PR を出す前のチェック

1. すべてのテストを実行し、合格することを確認します。
2. 差分を読み直し、依頼にない変更が含まれていないかを確認します。
3. `skill try-to-break` を使って、別の AI に問題がないか探させます。見つかった問題はテストに直して修正します。

## ファイル構成

- `app.py` - Flask アプリケーション本体
- `requirements.txt` - Python 依存関係
- `tests/` - テストスイート
  - `conftest.py` - pytest の設定とフィクスチャ
  - `acceptance/` - acceptance テスト（ユーザーの視点からのテスト）
- `AGENTS.md` - AI の開発ルール

## CI

`.github/workflows/` にある GitHub Actions のワークフローが PR をチェックします。すべてのチェックが成功してから merge してください。

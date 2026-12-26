# AGENTS.md

このリポジトリで AI が行う作業と確かめ方を説明します。

## 作業の範囲

- **コード変更**: app/ フォルダー内の Flask アプリケーション機能の開発・修正
- **テスト追加**: tests/ フォルダーへの新しいテストケース追加
- **ドキュメント**: README や API ドキュメントの更新

## 確かめ方

各 PR の前に、以下の検査を必ず実行します。

### テスト実行
```bash
.venv/bin/python -m pytest tests/ -v
```

すべてのテストが通ることを確認します。

### テストカバレッジ
```bash
.venv/bin/python -m pytest tests/ --cov=app --cov-report=term-missing
```

カバレッジが 95% 以上を維持することを目標とします。

### JUnit XML 出力（CI 用）
```bash
.venv/bin/python -m pytest tests/ -v --junitxml=test-results.xml
```

## 期待する動き（テストケース例）

| ケース | 操作 | 期待する結果 |
|---|---|---|
| 1 | 備品一覧を GET /api/equipment で取得 | 200 OK で JSON 配列が返る |
| 2 | 利用可能な備品のみを GET /api/equipment/available で取得 | 200 OK で、利用可能な備品だけが返る |
| 3 | 貸し出す（有効な日付） | POST /api/equipment/{id}/borrow で 201 Created、`is_available` が `false` |
| 4 | 貸し出す（過去の日付） | POST で 400 Bad Request、エラーメッセージが返る |
| 5 | 貸し出す（既に貸し出し中） | POST で 400 Bad Request、既に貸し出し中とのエラーが返る |
| 6 | 返却する（貸し出し中の備品） | POST /api/equipment/{id}/return で 200 OK、`is_available` が `true` |
| 7 | 返却する（貸し出してない備品） | POST で 400 Bad Request、貸し出していないとのエラーが返る |
| 8 | 存在しない備品にアクセス | GET/POST で 404 Not Found |
| 9 | 無効な JSON をリクエスト | POST で 400 Bad Request |

## テスト環境

- Python 3.12
- pytest 7.4.0
- pytest-cov 4.1.0
- Flask 3.0.0

テストは `mise install` 後、`.venv` 環境で実行されます。

## 注意事項

- `.github/workflows/` 内の CI ワークフロー定義は、GitHub が直接編集を許可しないため、手動で設定されます。
- アプリのコード変更はテストが通ることを確認してから commit します。

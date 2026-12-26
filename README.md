# sample-app

## 備品貸し出し管理 API

Flask を使用した備品の貸し出し・返却を管理する REST API です。

### セットアップ

Python 3.12 環境と依存関係をインストール：

```bash
mise install
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### 実行

```bash
.venv/bin/python main.py
```

API は `http://localhost:5000` で起動します。

### テスト

```bash
.venv/bin/python -m pytest tests/ -v
```

26個のテストケースをカバーしています。

### API エンドポイント

#### 備品一覧
- **GET** `/api/equipment` - すべての備品を取得
- **GET** `/api/equipment/available` - 利用可能な備品のみ取得
- **GET** `/api/equipment/borrowed` - 貸し出し中の備品のみ取得
- **GET** `/api/equipment/overdue` - 返却期限を過ぎた備品のみ取得
- **GET** `/api/equipment/<id>` - 指定した備品の詳細を取得

#### 貸し出し・返却
- **POST** `/api/equipment/<id>/borrow` - 備品を貸し出す
- **POST** `/api/equipment/<id>/return` - 備品を返却する
- **POST** `/api/equipment/<id>/extend-due-date` - 備品の返却期限を延長する

### 貸し出しリクエスト

```json
{
  "borrowed_by": "借りる人の名前",
  "due_date": "2026-12-31"
}
```

**バリデーション：**
- `borrowed_by`: 文字列で空白以外の文字が必須
- `due_date`: 文字列で `YYYY-MM-DD` 形式、かつ今日以降の日付が必須
- リクエスト本文は JSON オブジェクト形式で必須

**エラーレスポンス例：**
```json
{
  "error": "返却期限は今日以降の日付を指定してください"
}
```

### 返却期限延長リクエスト

```json
{
  "new_due_date": "2026-12-31"
}
```

**バリデーション：**
- `new_due_date`: 文字列で `YYYY-MM-DD` 形式、かつ今日以降の日付が必須
- 貸し出し中の備品のみ対象
- リクエスト本文は JSON オブジェクト形式で必須

**成功レスポンス例（200 OK）：**
```json
{
  "message": "返却期限を延長しました",
  "equipment": {
    "id": "eq1",
    "name": "プロジェクタ",
    "description": "HD対応プロジェクタ",
    "borrowed_by": "田中太郎",
    "due_date": "2026-12-31",
    "is_available": false,
    "is_overdue": false
  },
  "previous_due_date": "2026-12-25"
}
```

**エラーレスポンス例：**
```json
{
  "error": "この備品は貸し出されていません"
}
```

### 注記

#### 記録が再起動で消える

このアプリケーションは、記録をメモリ内に保存しています。サーバーを再起動すると、すべての貸し出し記録が消去されます。本番環境ではデータベース（PostgreSQL、MongoDB など）を使用して永続化を実装してください。

### 開発

プロジェクト構成：
- `app/` - Flask アプリケーション
  - `__init__.py` - アプリケーション初期化
  - `models.py` - データモデル
  - `routes.py` - API ルート定義
- `tests/` - テストスイート
- `main.py` - エントリーポイント
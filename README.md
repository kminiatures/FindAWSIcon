# AWS Icon Finder

AWS サービスアイコンをインクリメンタルサーチで素早く見つけられる静的 Web アプリです。

![スクリーンショット](https://via.placeholder.com/800x400/0f1117/ff9900?text=AWS+Icon+Finder)

## 特徴

- **インクリメンタルサーチ** — 入力と同時にリアルタイムで絞り込み（Fuse.js によるファジー検索）
- **国際化対応（EN / JA）** — 英語・日本語 UI の切替、日本語キーワードでも検索可能
  - 例: `データベース` → RDS / DynamoDB、`サーバーレス` → Lambda / Fargate
- **種別フィルター** — Service / Resource / Group / Category を切替
- **カテゴリフィルター** — Analytics、Compute、Security など全カテゴリに対応
- **コピー & ダウンロード** — 名前・パスをコピー、SVG を直接ダウンロード
- **キーボードショートカット** — `/` で検索フォーカス、`Esc` でリセット

## アイコン内訳

| 種別 | 件数 |
|------|-----:|
| Service (Architecture Service Icons 64px) | 309 |
| Resource (Resource Icons 48px) | 430 |
| Group (Architecture Group Icons 32px) | 13 |
| Category (Category Icons 64px) | 25 |
| **合計** | **777** |

## 使い方

### 1. アイコン素材の配置

AWS の公式アイコンパッケージをダウンロードし、以下のパスに展開してください。

```
assets/
└── aws/
    └── Asset-Package_07312025/
        ├── Architecture-Service-Icons_07312025/
        ├── Architecture-Group-Icons_07312025/
        ├── Category-Icons_07312025/
        └── Resource-Icons_07312025/
```

### 2. マニフェストの生成

```bash
python3 generate-manifest.py
```

`icons-data.js` が生成されます（アイコン素材を更新した際は再実行してください）。

### 3. ローカルサーバーの起動

```bash
python3 -m http.server 8765
```

ブラウザで http://localhost:8765 を開きます。

> **Note:** `file://` プロトコルでは画像の読み込みに制限があるため、ローカルサーバー経由での利用を推奨します。

## ファイル構成

```
foundAWSIcon/
├── index.html              # メイン UI
├── app.js                  # 検索ロジック・i18n
├── icons-data.js           # 自動生成マニフェスト（手動編集不要）
├── generate-manifest.py    # マニフェスト生成スクリプト
└── assets/
    └── aws/
        └── Asset-Package_07312025/
            └── ...
```

## 技術スタック

| 用途 | ライブラリ / 技術 |
|------|-------------------|
| ファジー検索 | [Fuse.js 7.0](https://fusejs.io/) (CDN, ~24 KB) |
| UI フレームワーク | なし（Vanilla JS） |
| ビルドツール | なし |
| スタイル | Plain CSS (CSS Variables, Grid) |

## 日本語検索キーワードの追加・編集

`generate-manifest.py` 内の `SERVICE_JA` / `CATEGORY_JA` 辞書を編集し、`python3 generate-manifest.py` を再実行してください。

```python
SERVICE_JA = {
    "Amazon-EC2": ["仮想マシン", "仮想サーバー", "インスタンス"],
    "AWS-Lambda": ["サーバーレス", "関数", "FaaS"],
    # ... 追加はここに
}
```

## ライセンス

アイコン素材の著作権は AWS (Amazon Web Services) に帰属します。
利用の際は [AWS のブランドガイドライン](https://aws.amazon.com/trademark-guidelines/) に従ってください。

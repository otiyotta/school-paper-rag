# AWS CDK ファイルアップロードサイト

AWS CDK（Python）を使用した、S3への直接ファイルアップロード機能を持つシンプルな静的ウェブサイトです。

## 特徴

- 🚀 サーバーレスアーキテクチャ
- 📦 ブラウザから直接S3にファイルをアップロード
- 🔒 セキュアな署名付きURL（5分間有効）
- 🎨 モダンでレスポンシブなUI
- ☁️ CloudFrontによる高速配信
- 💰 低コストで運用可能

## アーキテクチャ

```
ユーザー
  ↓ (1) ウェブサイトアクセス
CloudFront
  ↓
S3 (ウェブサイト)
  
ユーザー
  ↓ (2) 署名付きURL要求
API Gateway
  ↓
Lambda (署名付きURL生成)
  ↓ (3) 署名付きURL返却
ユーザー
  ↓ (4) ファイル直接アップロード
S3 (アップロード先)
```

## プロジェクト構成

```
file-upload-website/
├── app.py                              # CDKアプリエントリーポイント
├── file_upload_website/
│   ├── __init__.py
│   └── file_upload_website_stack.py    # メインスタック定義
├── lambda/
│   └── generate_presigned_url/
│       ├── index.py                    # Lambda関数コード
│       └── requirements.txt
├── website/
│   ├── index.html                      # メインHTMLページ
│   ├── styles.css                      # スタイルシート
│   ├── app.js                          # フロントエンドロジック
│   └── config.js                       # API設定（デプロイ時に自動生成）
├── cdk.json                            # CDK設定
├── requirements.txt                    # Python依存関係
├── DEPLOY.md                           # デプロイ手順
└── README.md                           # このファイル
```

## 技術スタック

### インフラストラクチャ
- **AWS CDK**: インフラストラクチャのコード管理
- **Amazon S3**: ファイルストレージとウェブサイトホスティング
- **Amazon CloudFront**: コンテンツ配信ネットワーク
- **AWS Lambda**: 署名付きURL生成
- **Amazon API Gateway**: RESTful API

### フロントエンド
- **HTML5/CSS3**: マークアップとスタイリング
- **Vanilla JavaScript**: インタラクティブ機能
- **Fetch API**: API通信

### 開発言語
- **Python 3.13**: CDKスタック定義とLambda関数
- **JavaScript**: フロントエンド

## セットアップ

### 前提条件

- Python 3.12以上
- Node.js 20以上
- AWS CLI設定済み
- AWS CDK CLI (`npm install -g aws-cdk`)

### インストール

1. リポジトリのクローン（または作成）

```bash
cd /Users/shuji.oya/working/file-upload-website
```

2. Python仮想環境の有効化

```bash
source .venv/bin/activate
```

3. 依存関係は既にインストール済みです

## デプロイ

詳細なデプロイ手順は [DEPLOY.md](DEPLOY.md) を参照してください。

簡単な手順：

```bash
# AWS認証情報の設定
aws configure

# CDKブートストラップ（初回のみ）
cdk bootstrap

# デプロイ
cdk deploy
```

## 使い方

1. デプロイ後に表示されるCloudFront URLにアクセス
2. 「クリックしてファイルを選択」ボタンをクリック、またはファイルをドラッグ&ドロップ
3. 「アップロード」ボタンをクリック
4. アップロード完了を確認

## 開発

### ローカルでのテスト

```bash
# CloudFormationテンプレートの合成
cdk synth

# スタックの差分確認
cdk diff
```

### コードの変更

1. `file_upload_website/file_upload_website_stack.py` - インフラストラクチャの変更
2. `lambda/generate_presigned_url/index.py` - Lambda関数のロジック変更
3. `website/` - フロントエンドの変更

変更後は `cdk deploy` で再デプロイしてください。

## セキュリティ

- ✅ S3バケットはパブリックアクセスブロック有効
- ✅ CloudFront経由のみウェブサイトアクセス可能
- ✅ 署名付きURLは5分間のみ有効
- ✅ CORS設定により安全なクロスオリジンリクエスト
- ✅ HTTPS強制

## コスト

このアーキテクチャは非常にコスト効率が良いです：

- **S3**: ストレージとリクエストに応じた従量課金
- **CloudFront**: 無料枠あり、その後従量課金
- **Lambda**: 月100万リクエストまで無料
- **API Gateway**: 月100万リクエストまで無料

少量の使用であれば、ほぼ無料で運用可能です。

## ライセンス

このプロジェクトは自由に使用できます。

## サポート

問題が発生した場合は、DEPLOY.mdのトラブルシューティングセクションを参照してください。

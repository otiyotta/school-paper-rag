# デプロイ手順

## 前提条件

AWS CLIの認証情報を設定してください。

```bash
aws configure
```

以下の情報を入力してください：
- AWS Access Key ID
- AWS Secret Access Key
- Default region name (例: ap-northeast-1)
- Default output format (json)

## デプロイ手順

### 1. 仮想環境を有効化

```bash
cd /Users/shuji.oya/working/file-upload-website
source .venv/bin/activate
```

### 2. CDKブートストラップ（初回のみ）

```bash
cdk bootstrap
```

### 3. CDKスタックをデプロイ

```bash
cdk deploy
```

デプロイが完了すると、以下の情報が出力されます：

- **CloudFrontURL**: ウェブサイトにアクセスするためのURL
- **ApiEndpoint**: API GatewayのエンドポイントURL
- **UploadBucketName**: ファイルがアップロードされるS3バケット名
- **WebsiteBucketName**: ウェブサイトファイルが格納されるS3バケット名

### 4. ウェブサイトにアクセス

CloudFrontURLを開いてファイルアップロード機能をテストしてください。

## アーキテクチャ

```
ユーザー
  ↓
CloudFront (HTTPS)
  ↓
S3 (ウェブサイト)
  |
  → index.html, styles.css, app.js, config.js
  
ユーザー → API Gateway → Lambda (署名付きURL生成) → ユーザー
ユーザー → S3 (直接アップロード)
```

## リソースの削除

スタックを削除する場合：

```bash
cdk destroy
```

## トラブルシューティング

### AWS認証エラー

```bash
aws sts get-caller-identity
```

でAWS認証情報が正しく設定されているか確認してください。

### デプロイエラー

1. CDKブートストラップが完了しているか確認
2. AWS IAM権限が十分か確認
3. リージョンが正しく設定されているか確認

## セキュリティ

- S3バケットはパブリックアクセスがブロックされています
- CloudFront経由のみウェブサイトにアクセス可能
- 署名付きURLは5分間のみ有効
- CORS設定により、指定されたオリジンからのみアクセス可能


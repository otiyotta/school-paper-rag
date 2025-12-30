import json
import boto3
import os
from botocore.exceptions import ClientError
from botocore.config import Config

# リージョン固有のエンドポイントを使用するようS3クライアントを設定
s3_client = boto3.client(
    's3',
    region_name='ap-northeast-1',
    config=Config(signature_version='s3v4', s3={'addressing_style': 'virtual'})
)

def handler(event, context):
    """
    S3署名付きURLを生成するLambda関数
    """
    try:
        # バケット名を環境変数から取得
        bucket_name = os.environ.get('UPLOAD_BUCKET_NAME')
        if not bucket_name:
            return {
                'statusCode': 500,
                'headers': {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'GET,OPTIONS'
                },
                'body': json.dumps({'error': 'Bucket name not configured'})
            }
        
        # クエリパラメータからファイル名を取得
        query_params = event.get('queryStringParameters', {})
        if not query_params:
            query_params = {}
        
        file_name = query_params.get('fileName', 'uploaded-file')
        content_type = query_params.get('contentType', 'application/octet-stream')
        
        # ファイル名のサニタイズ（シンプルな実装）
        # 実際の運用では、より厳格な検証が必要
        import re
        file_name = re.sub(r'[^a-zA-Z0-9._-]', '_', file_name)
        
        # 署名付きURLを生成（5分間有効）
        # Content-Typeを署名に含めることで、アップロード時のヘッダーと一致させる
        presigned_url = s3_client.generate_presigned_url(
            'put_object',
            Params={
                'Bucket': bucket_name,
                'Key': file_name,
                'ContentType': content_type
            },
            ExpiresIn=300  # 5分間有効
        )
        
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'GET,OPTIONS',
                'Content-Type': 'application/json'
            },
            'body': json.dumps({
                'uploadUrl': presigned_url,
                'fileName': file_name
            })
        }
        
    except ClientError as e:
        print(f"Error generating presigned URL: {e}")
        return {
            'statusCode': 500,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'GET,OPTIONS'
            },
            'body': json.dumps({'error': 'Failed to generate upload URL'})
        }
    except Exception as e:
        print(f"Unexpected error: {e}")
        return {
            'statusCode': 500,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'GET,OPTIONS'
            },
            'body': json.dumps({'error': 'Internal server error'})
        }


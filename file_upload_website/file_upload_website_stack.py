from aws_cdk import (
    Stack,
    RemovalPolicy,
    CfnOutput,
    Duration,
    aws_s3 as s3,
    aws_lambda as _lambda,
    aws_apigateway as apigateway,
    aws_cloudfront as cloudfront,
    aws_cloudfront_origins as origins,
    aws_s3_deployment as s3deploy,
    aws_iam as iam,
)
from constructs import Construct
import os

class FileUploadWebsiteStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # ===== 1. アップロード先S3バケットの作成 =====
        upload_bucket = s3.Bucket(
            self, "UploadBucket",
            bucket_name=None,  # 自動生成される一意の名前
            cors=[
                s3.CorsRule(
                    allowed_methods=[
                        s3.HttpMethods.GET,
                        s3.HttpMethods.PUT,
                        s3.HttpMethods.POST,
                    ],
                    allowed_origins=["*"],
                    allowed_headers=["*"],
                    max_age=3000,
                )
            ],
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            removal_policy=RemovalPolicy.DESTROY,  # 開発用: 本番環境ではRETAINを推奨
            auto_delete_objects=True,  # 開発用: バケット削除時にオブジェクトも削除
        )

        # ===== 2. Lambda関数の作成（署名付きURL生成） =====
        presigned_url_lambda = _lambda.Function(
            self, "PresignedUrlFunction",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=_lambda.Code.from_asset(
                os.path.join(os.path.dirname(__file__), "..", "lambda", "generate_presigned_url")
            ),
            environment={
                "UPLOAD_BUCKET_NAME": upload_bucket.bucket_name,
            },
            timeout=Duration.seconds(30),
        )

        # Lambda関数にS3バケットへの書き込み権限を付与
        upload_bucket.grant_put(presigned_url_lambda)

        # ===== 3. API Gatewayの作成 =====
        api = apigateway.RestApi(
            self, "FileUploadApi",
            rest_api_name="File Upload API",
            description="API for generating presigned URLs for file uploads",
            default_cors_preflight_options=apigateway.CorsOptions(
                allow_origins=apigateway.Cors.ALL_ORIGINS,
                allow_methods=apigateway.Cors.ALL_METHODS,
                allow_headers=["Content-Type", "Authorization"],
            ),
        )

        # Lambda統合の作成
        lambda_integration = apigateway.LambdaIntegration(presigned_url_lambda)

        # /upload-url エンドポイントの作成
        upload_url_resource = api.root.add_resource("upload-url")
        upload_url_resource.add_method("GET", lambda_integration)

        # ===== 4. ウェブサイト用S3バケットの作成 =====
        website_bucket = s3.Bucket(
            self, "WebsiteBucket",
            bucket_name=None,  # 自動生成される一意の名前
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            removal_policy=RemovalPolicy.DESTROY,  # 開発用
            auto_delete_objects=True,  # 開発用
        )

        # ===== 5. CloudFront Distribution の作成 =====
        # CloudFront Distribution
        distribution = cloudfront.Distribution(
            self, "WebsiteDistribution",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3BucketOrigin.with_origin_access_control(website_bucket),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                allowed_methods=cloudfront.AllowedMethods.ALLOW_GET_HEAD,
                cached_methods=cloudfront.CachedMethods.CACHE_GET_HEAD,
            ),
            default_root_object="index.html",
            error_responses=[
                cloudfront.ErrorResponse(
                    http_status=403,
                    response_http_status=200,
                    response_page_path="/index.html",
                    ttl=Duration.minutes(0),
                ),
                cloudfront.ErrorResponse(
                    http_status=404,
                    response_http_status=200,
                    response_page_path="/index.html",
                    ttl=Duration.minutes(0),
                ),
            ],
        )

        # ===== 6. config.jsを作成してAPI設定を埋め込む =====
        # config.jsの内容を作成（JavaScriptファイルとして）
        config_js_content = f"window.API_CONFIG = {{ apiEndpoint: '{api.url}upload-url' }};"
        
        # ウェブサイトファイルのデプロイ
        deployment = s3deploy.BucketDeployment(
            self, "DeployWebsite",
            sources=[
                s3deploy.Source.asset(
                    os.path.join(os.path.dirname(__file__), "..", "website")
                ),
                s3deploy.Source.data("config.js", config_js_content),
            ],
            destination_bucket=website_bucket,
            distribution=distribution,
            distribution_paths=["/*"],
        )

        # ===== 7. 出力 =====
        CfnOutput(
            self, "CloudFrontURL",
            value=f"https://{distribution.distribution_domain_name}",
            description="CloudFront Distribution URL (ウェブサイトURL)",
        )

        CfnOutput(
            self, "ApiEndpoint",
            value=api.url,
            description="API Gateway エンドポイント",
        )

        CfnOutput(
            self, "UploadBucketName",
            value=upload_bucket.bucket_name,
            description="アップロード先S3バケット名",
        )

        CfnOutput(
            self, "WebsiteBucketName",
            value=website_bucket.bucket_name,
            description="ウェブサイト用S3バケット名",
        )

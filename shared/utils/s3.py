import boto3
from shared.config.settings import get_settings

settings = get_settings()

s3_client = boto3.client(
    "s3",
    aws_access_key_id=settings.aws_access_key_id,
    aws_secret_access_key=settings.aws_secret_access_key,
    region_name=settings.aws_region,
)


async def upload_to_s3(file_bytes: bytes, key: str, content_type: str = "application/octet-stream") -> str:
    s3_client.put_object(Bucket=settings.s3_bucket, Key=key, Body=file_bytes, ContentType=content_type)
    return f"s3://{settings.s3_bucket}/{key}"


async def get_s3_url(key: str, expires: int = 3600) -> str:
    return s3_client.generate_presigned_url(
        "get_object", Params={"Bucket": settings.s3_bucket, "Key": key}, ExpiresIn=expires
    )

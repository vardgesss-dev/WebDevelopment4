import aioboto3
from botocore.exceptions import BotoCoreError, ClientError, EndpointConnectionError
from fastapi import HTTPException

from core.config import settings


class MinioStorage:
    def __init__(
        self,
        endpoint_url: str,
        public_url: str,
        access_key: str,
        secret_key: str,
        bucket: str,
        region: str,
    ):
        self.endpoint_url = endpoint_url
        self.public_url = public_url.rstrip("/")
        self.access_key = access_key
        self.secret_key = secret_key
        self.bucket = bucket
        self.region = region
        self.session = aioboto3.Session()

    async def upload(self, content: bytes, key: str, content_type: str) -> str:
        try:
            async with self.session.client(
                "s3",
                endpoint_url=self.endpoint_url,
                aws_access_key_id=self.access_key,
                aws_secret_access_key=self.secret_key,
                region_name=self.region,
            ) as client:
                await client.put_object(
                    Bucket=self.bucket,
                    Key=key,
                    Body=content,
                    ContentType=content_type,
                )
        except (ClientError, BotoCoreError, EndpointConnectionError) as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Failed to upload file to MinIO: {exc}",
            ) from exc

        return self.build_url(key)

    async def check_health(self) -> bool:
        try:
            async with self.session.client(
                "s3",
                endpoint_url=self.endpoint_url,
                aws_access_key_id=self.access_key,
                aws_secret_access_key=self.secret_key,
                region_name=self.region,
            ) as client:
                await client.head_bucket(Bucket=self.bucket)
            return True
        except (ClientError, BotoCoreError, EndpointConnectionError):
            return False

    def build_url(self, key: str) -> str:
        return f"{self.public_url}/{self.bucket}/{key}"


def get_storage() -> MinioStorage:
    return MinioStorage(
        endpoint_url=settings.s3_endpoint_url,
        public_url=settings.s3_public_url,
        access_key=settings.s3_access_key,
        secret_key=settings.s3_secret_key,
        bucket=settings.s3_bucket,
        region=settings.s3_region,
    )

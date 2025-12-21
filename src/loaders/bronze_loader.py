from pathlib import Path
from src.storage.s3_client import get_s3_client


def upload_raw_file(local_path: str, bucket: str):
    s3 = get_s3_client()

    file_path = Path(local_path)
    s3.upload_file(
        Filename=str(file_path),
        Bucket=bucket,
        Key=file_path.name,
    )

    print(f"Uploaded {file_path.name} to {bucket}")

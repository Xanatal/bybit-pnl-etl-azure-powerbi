"""Azure Blob Storage upload and download utilities."""
from azure.storage.blob import BlobClient


def download_file(url: str, token: str, container: str, blob: str, local_path: str) -> None:
    """Downloads a blob from Azure Blob Storage to a local file.

    Args:
        url: Azure storage account URL (e.g. https://account.blob.core.windows.net).
        token: SAS token for authentication.
        container: Name of the blob container.
        blob: Name of the blob to download.
        local_path: Local file path to write the downloaded content.
    """
    client = BlobClient(
        account_url=url,
        credential=token,
        container_name=container,
        blob_name=blob,
    )
    with open(local_path, "wb") as file:
        client.download_blob().readinto(file)
    print(f"Downloaded {blob} -> {local_path}")


def upload_file(url: str, token: str, container: str, blob: str, local_path: str) -> None:
    """Uploads a local file to Azure Blob Storage, overwriting if it exists.

    Args:
        url: Azure storage account URL (e.g. https://account.blob.core.windows.net).
        token: SAS token for authentication.
        container: Name of the blob container.
        blob: Name of the blob to create or overwrite.
        local_path: Local file path to upload.
    """
    client = BlobClient(
        account_url=url,
        credential=token,
        container_name=container,
        blob_name=blob,
    )
    with open(local_path, "rb") as data:
        client.upload_blob(data, overwrite=True)
    print(f"Uploaded {local_path} -> {blob}")

"""Bybit Closed PnL ETL — extracts futures trading P&L and persists to Azure Blob Storage."""
import os
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
import requests
from azure.identity import ManagedIdentityCredential
from azure.keyvault.secrets import SecretClient

from auth import generate_signature
from storage import download_file, upload_file

RECV_WINDOW = "5000"
API_PARAMS = {
    "category": "linear",
    "limit": "500",
}


def load_secrets() -> tuple:
    """Loads Bybit API credentials and Azure SAS token.

    In production (USE_KEY_VAULT=true), retrieves secrets from Azure Key Vault
    using Managed Identity. For local development (USE_KEY_VAULT=false), reads
    directly from environment variables.

    Returns:
        Tuple of (api_key, api_secret, sas_token) as strings.

    Raises:
        KeyError: If a required environment variable is missing.
    """
    if os.getenv("USE_KEY_VAULT", "false").lower() == "true":
        vault_uri = f"https://{os.environ['VAULT_NAME']}.vault.azure.net"
        client = SecretClient(vault_url=vault_uri, credential=ManagedIdentityCredential())
        api_key = client.get_secret(os.environ["SECRET_NAME_KEY"]).value
        api_secret = client.get_secret(os.environ["SECRET_NAME_SECRET"]).value
        sas_token = client.get_secret(os.environ["TOKEN_SECRET_NAME"]).value
    else:
        api_key = os.environ["BYBIT_API_KEY"]
        api_secret = os.environ["BYBIT_API_SECRET"]
        sas_token = os.environ["AZURE_SAS_TOKEN"]
    return api_key, api_secret, sas_token


def fetch_closed_pnl(api_key: str, api_secret: str) -> pd.DataFrame:
    """Fetches the latest closed PnL records from the Bybit futures API.

    Calls GET /v5/position/closed-pnl with HMAC SHA256 authentication
    and returns results as a flat DataFrame.

    Args:
        api_key: Bybit API key.
        api_secret: Bybit API secret.

    Returns:
        DataFrame with one row per closed position.

    Raises:
        RuntimeError: If the Bybit API returns a non-200 status code.
    """
    timestamp = str(int(time.time() * 1000))
    signature = generate_signature(API_PARAMS, timestamp, api_key, api_secret, RECV_WINDOW)
    headers = {
        "X-BAPI-API-KEY": api_key,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-SIGN": signature,
        "X-BAPI-RECV-WINDOW": RECV_WINDOW,
    }
    response = requests.get(
        "https://api.bybit.com/v5/position/closed-pnl",
        headers=headers,
        params=API_PARAMS,
        timeout=10,
    )
    if response.status_code != 200:
        raise RuntimeError(f"Bybit API error {response.status_code}: {response.text}")

    records = response.json().get("result", {}).get("list", [])
    return pd.DataFrame(records)


def merge_with_existing(df_new: pd.DataFrame, file_path: str) -> pd.DataFrame:
    """Merges new PnL records with the existing Excel file, deduplicating by orderId.

    If no existing file is found, returns df_new unchanged.

    Args:
        df_new: DataFrame with freshly fetched PnL records.
        file_path: Local path to the existing Excel file.

    Returns:
        Combined DataFrame with no duplicate orderIds, new records appended.
    """
    if not os.path.exists(file_path):
        return df_new
    df_existing = pd.read_excel(file_path)
    new_order_ids = df_new["orderId"].unique()
    df_existing = df_existing[~df_existing["orderId"].isin(new_order_ids)]
    return pd.concat([df_existing, df_new], ignore_index=True)


def fetch_and_save_data() -> None:
    """Orchestrates the full ETL pipeline: download -> fetch -> merge -> upload.

    Reads configuration from environment variables. Downloads the current
    Excel snapshot from Azure Blob Storage, fetches new closed PnL records
    from Bybit, deduplicates by orderId, and uploads the merged result back.
    """
    api_key, api_secret, sas_token = load_secrets()
    storage_url = os.environ["STORAGE_URL"]
    container = os.environ["CONTAINER_NAME"]
    blob_name = os.environ["BLOB_NAME"]
    local_path = blob_name

    download_file(url=storage_url, token=sas_token, container=container,
                  blob=blob_name, local_path=local_path)

    df_new = fetch_closed_pnl(api_key, api_secret)
    now = datetime.utcnow()
    df_new["run_date"] = now.strftime("%Y-%m-%d")
    df_new["update_time"] = now.strftime("%H:%M:%S")
    df_new["bot_version"] = "bot_5"

    df_combined = merge_with_existing(df_new, local_path)
    df_combined.to_excel(local_path, index=False)
    print(f"Saved {len(df_combined)} total records to {local_path}")

    upload_file(url=storage_url, token=sas_token, container=container,
                blob=blob_name, local_path=local_path)


if __name__ == "__main__":
    fetch_and_save_data()

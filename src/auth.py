"""Bybit API HMAC SHA256 authentication."""
import hmac
import hashlib


def generate_signature(
    params: dict,
    timestamp: str,
    api_key: str,
    api_secret: str,
    recv_window: str,
) -> str:
    """Generates HMAC SHA256 signature for Bybit API authentication.

    Builds the payload as: timestamp + api_key + recv_window + sorted query params,
    then signs it with the API secret using HMAC SHA256.

    Args:
        params: Query parameters dict to include in the payload.
        timestamp: Unix timestamp in milliseconds as string.
        api_key: Bybit API key.
        api_secret: Bybit API secret.
        recv_window: Receive window in milliseconds as string.

    Returns:
        Hexadecimal HMAC SHA256 signature string.
    """
    payload = f"{timestamp}{api_key}{recv_window}"
    for key, value in sorted(params.items()):
        payload += f"{key}={value}&"
    payload = payload.rstrip("&")
    signature = hmac.new(
        api_secret.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return signature

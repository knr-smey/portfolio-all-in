"""
secret_box.py - Locks and opens the bots' token and chat ID in the database (AES-256-GCM).

Opening needs BOT_KEY from .env, which is never in the database. Every value has its own
random salt. Laravel does the same in app/Casts/Locked.php: change both together.

Stored text: "v1." + base64(salt 16 + nonce 12 + encrypted value + tag 16)
"""
import base64
import binascii
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

import config

PREFIX = "v1."


class CannotOpen(Exception):
    """BOT_KEY is missing, or the value was locked with another key."""


def _cipher(salt: bytes) -> AESGCM:
    if len(config.BOT_KEY) < 32:
        raise CannotOpen("BOT_KEY is missing in .env, or shorter than 32 characters")
    return AESGCM(HKDF(SHA256(), 32, salt, b"signal-bots").derive(config.BOT_KEY.encode()))


def lock(value: str, market: str, column: str) -> str:
    salt, nonce = os.urandom(16), os.urandom(12)
    text = _cipher(salt).encrypt(nonce, value.encode(), f"{market}.{column}".encode())
    return PREFIX + base64.b64encode(salt + nonce + text).decode()


def unlock(stored: str | None, market: str, column: str) -> str:
    """'' when nothing is stored."""
    if not stored:
        return ""
    try:
        if not stored.startswith(PREFIX):
            raise ValueError("not a locked value")
        data = base64.b64decode(stored[len(PREFIX):], validate=True)
        return _cipher(data[:16]).decrypt(data[16:28], data[28:], f"{market}.{column}".encode()).decode()
    except (InvalidTag, ValueError, binascii.Error):
        raise CannotOpen("the value was locked with another key") from None

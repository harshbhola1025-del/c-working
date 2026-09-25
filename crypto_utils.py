"""
crypto_utils.py
----------------
End-to-end encryption for QR code payloads.

Pipeline: plaintext -> JSON (with optional expiry) -> zlib compress
-> Fernet encrypt (AES-128-CBC + HMAC-SHA256) with a key derived from a
passphrase. A random salt is generated per encryption and embedded in
the QR payload itself, so decryption only ever requires the passphrase
- no separate key file to manage or lose.

Key derivation (current default): Argon2id, a memory-hard KDF that is
far more resistant to GPU/ASIC brute-force cracking than PBKDF2, since
each guess requires a large chunk of memory, not just CPU time. Older
QR codes generated before this upgrade (PBKDF2-based) still decrypt
correctly - the format tag in the payload tells the decryptor which
KDF to use.

Compressing before encrypting keeps the encoded QR payload as small as
possible - a smaller payload means a lower-density QR code, which scans
faster and more reliably.

Embedding an optional expiry timestamp in the encrypted payload lets a
QR code be time-limited: even with the correct passphrase, a QR code
scanned after its expiry is rejected (defends against replay).

Payload format embedded in the QR code:
    <TAG>|<base64-salt>|<fernet-token>

Format tags, oldest to newest (all remain decryptable):
    ENC1  - PBKDF2 key derivation, plain Fernet encryption, no
            compression, no expiry (earliest version)
    ENC2  - PBKDF2 key derivation, JSON + zlib compression, optional
            expiry
    ENC3  - Argon2id key derivation (current default), JSON + zlib
            compression, optional expiry
"""

import base64
import json
import os
import time
import zlib

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Argon2id is preferred (memory-hard, stronger against brute-force) but
# argon2-cffi can fail to install in some environments (needs a C
# compiler if no pre-built wheel matches the platform/Python version).
# Rather than make the whole project depend on it, we detect whether
# it's available and fall back to PBKDF2 automatically if not - the
# program always runs either way.
try:
    from argon2.low_level import hash_secret_raw, Type as Argon2Type
    ARGON2_AVAILABLE = True
except ImportError:
    ARGON2_AVAILABLE = False

CURRENT_PREFIX = "ENC3|"
PBKDF2_COMPRESSED_PREFIX = "ENC2|"  # PBKDF2 + compression/expiry, no Argon2
LEGACY_PREFIX = "ENC1|"             # PBKDF2, no compression, no expiry

PBKDF2_ITERATIONS = 390_000  # OWASP-recommended minimum for PBKDF2-SHA256 (2023+)

# Argon2id parameters - tuned to take a noticeable but tolerable amount
# of time/memory for a legitimate user (one login), while being
# expensive enough to make large-scale brute-force guessing impractical.
ARGON2_TIME_COST = 3           # number of passes over memory
ARGON2_MEMORY_COST = 65536     # 64 MiB
ARGON2_PARALLELISM = 2
ARGON2_HASH_LEN = 32

SALT_SIZE = 16


def _derive_key_pbkdf2(passphrase: str, salt: bytes) -> bytes:
    """Key derivation for ENC1/ENC2 payloads, and the automatic fallback
    for ENC3 when argon2-cffi isn't installed (see ENC2_FALLBACK_PREFIX)."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    key = kdf.derive(passphrase.encode("utf-8"))
    return base64.urlsafe_b64encode(key)


def _derive_key_argon2(passphrase: str, salt: bytes) -> bytes:
    """Current key derivation (ENC3 payloads) - Argon2id, memory-hard.
    Only called when ARGON2_AVAILABLE is True."""
    raw = hash_secret_raw(
        secret=passphrase.encode("utf-8"),
        salt=salt,
        time_cost=ARGON2_TIME_COST,
        memory_cost=ARGON2_MEMORY_COST,
        parallelism=ARGON2_PARALLELISM,
        hash_len=ARGON2_HASH_LEN,
        type=Argon2Type.ID,
    )
    return base64.urlsafe_b64encode(raw)


def encrypt_data(plaintext: str, passphrase: str, valid_for_seconds: float = None) -> str:
    """
    Encrypt plaintext with the given passphrase.

    Uses Argon2id (ENC3 format) if argon2-cffi is installed - this is
    the stronger, recommended option. If it's not installed, this
    automatically falls back to PBKDF2 (ENC2 format) instead, so the
    program still works fully without that dependency; it just uses
    the slightly weaker (but still solid) key derivation.

    Args:
        plaintext: The data to protect.
        passphrase: Passphrase used to derive the encryption key.
        valid_for_seconds: If given, the QR code will be rejected on
            decrypt after this many seconds have passed, even with the
            correct passphrase (anti-replay / time-limited access).

    Returns:
        A self-contained string (format tag + salt + ciphertext)
        suitable for encoding directly into a QR code.
    """
    if not passphrase:
        raise ValueError("Passphrase cannot be empty.")

    payload = {"data": plaintext}
    if valid_for_seconds is not None:
        payload["exp"] = time.time() + valid_for_seconds

    raw_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    compressed = zlib.compress(raw_bytes, level=9)

    salt = os.urandom(SALT_SIZE)
    if ARGON2_AVAILABLE:
        key = _derive_key_argon2(passphrase, salt)
        prefix = CURRENT_PREFIX
    else:
        key = _derive_key_pbkdf2(passphrase, salt)
        prefix = PBKDF2_COMPRESSED_PREFIX

    token = Fernet(key).encrypt(compressed)
    salt_b64 = base64.urlsafe_b64encode(salt).decode("utf-8")
    return f"{prefix}{salt_b64}|{token.decode('utf-8')}"


def is_encrypted(data: str) -> bool:
    """Check whether decoded QR data looks like any of our encrypted
    formats (current ENC3, or the older ENC2 / ENC1 formats)."""
    return isinstance(data, str) and (
        data.startswith(CURRENT_PREFIX)
        or data.startswith(PBKDF2_COMPRESSED_PREFIX)
        or data.startswith(LEGACY_PREFIX)
    )


def decrypt_data(payload: str, passphrase: str) -> str:
    """
    Decrypt a payload previously produced by encrypt_data().
    Transparently handles the current format (ENC3: Argon2id, compressed,
    optional expiry) and both older formats (ENC2: PBKDF2 + compression/
    expiry; ENC1: PBKDF2, no compression/expiry) so QR codes generated
    before this upgrade still scan correctly.

    Raises:
        ValueError: If the payload isn't in the expected format, the
            passphrase is wrong, the data has been tampered with, or
            the QR code's expiry has passed.
    """
    if not is_encrypted(payload):
        raise ValueError("Data is not in the expected encrypted format.")

    try:
        tag, salt_b64, token = payload.split("|", 2)
        salt = base64.urlsafe_b64decode(salt_b64)
    except (ValueError, Exception):
        raise ValueError("Malformed encrypted payload.")

    if tag + "|" == LEGACY_PREFIX:
        key = _derive_key_pbkdf2(passphrase, salt)
        try:
            plaintext = Fernet(key).decrypt(token.encode("utf-8"))
        except InvalidToken:
            raise ValueError("Incorrect passphrase or corrupted/tampered QR data.")
        return plaintext.decode("utf-8")

    if tag + "|" == PBKDF2_COMPRESSED_PREFIX:
        key = _derive_key_pbkdf2(passphrase, salt)
    else:  # CURRENT_PREFIX (ENC3)
        if not ARGON2_AVAILABLE:
            raise ValueError(
                "This QR code was encrypted with Argon2id, but the "
                "argon2-cffi library isn't installed on this machine. "
                "Install it (pip install argon2-cffi) to decrypt this "
                "particular QR code, or regenerate it — new QR codes "
                "will automatically use the available PBKDF2 fallback."
            )
        key = _derive_key_argon2(passphrase, salt)

    try:
        compressed = Fernet(key).decrypt(token.encode("utf-8"))
    except InvalidToken:
        raise ValueError("Incorrect passphrase or corrupted/tampered QR data.")

    try:
        raw_bytes = zlib.decompress(compressed)
        parsed = json.loads(raw_bytes.decode("utf-8"))
    except Exception:
        raise ValueError("Decrypted data is corrupted.")

    expires_at = parsed.get("exp")
    if expires_at is not None and time.time() > expires_at:
        raise ValueError("This QR code has expired.")

    return parsed["data"]

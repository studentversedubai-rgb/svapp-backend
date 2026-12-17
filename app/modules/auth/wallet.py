"""Build and sign the Student Verse identity pass for Apple Wallet."""

import base64
import hashlib
import json
import logging
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.serialization import pkcs12, pkcs7
from fastapi import HTTPException

from app.core.config import Settings

logger = logging.getLogger(__name__)
ASSETS = Path(__file__).with_name("wallet_assets")


def create_student_pass(user: dict, settings: Settings) -> bytes:
    """Issue a pass from the authenticated profile and server-side signing credentials."""
    pass_type = settings.APPLE_WALLET_PASS_TYPE_ID
    team_id = settings.APPLE_WALLET_TEAM_ID
    signing_bundle = settings.APPLE_WALLET_SIGNING_P12_BASE64
    wwdr = settings.APPLE_WALLET_WWDR_CERT_BASE64
    if not all((pass_type, team_id, signing_bundle, wwdr)):
        raise HTTPException(503, "Apple Wallet passes are not configured")

    first_last = " ".join(filter(None, (user.get("first_name"), user.get("last_name"))))
    name = first_last or user.get("name") or "Student"
    raw_id = (user.get("student_id") or user["id"][:8]).upper()
    student_id = raw_id if raw_id.startswith("SV-") else f"SV-{raw_id}"
    now = datetime.now(timezone.utc)
    # The Profile card shows one year of validity. Preserve that policy in the pass.
    expiry = now.replace(year=now.year + 1, day=28 if (now.month, now.day) == (2, 29) else now.day)
    pass_data = {
        "formatVersion": 1,
        "passTypeIdentifier": pass_type,
        "teamIdentifier": team_id,
        "serialNumber": user["id"],
        "organizationName": "StudentVerse",
        "description": "Student Verse Student Identity",
        "backgroundColor": "rgb(8, 11, 25)",
        "foregroundColor": "rgb(255, 255, 255)",
        "labelColor": "rgb(147, 195, 240)",
        "expirationDate": expiry.isoformat(timespec="seconds"),
        "sharingProhibited": True,
        "generic": {
            "headerFields": [{"key": "status", "label": "STATUS", "value": "VERIFIED"}],
            "primaryFields": [{"key": "name", "label": "STUDENT IDENTITY", "value": name}],
            "secondaryFields": [
                {"key": "university", "label": "UNIVERSITY", "value": user.get("university") or "—"}
            ],
            "auxiliaryFields": [
                {"key": "id", "label": "ID", "value": student_id},
                {"key": "expiry", "label": "VALID THRU", "value": expiry.strftime("%m/%y")},
            ],
            "backFields": [
                {"key": "support", "label": "Student Verse", "value": "https://studentverse.app"},
            ],
        },
    }

    try:
        password = settings.APPLE_WALLET_SIGNING_P12_PASSWORD
        key, certificate, _ = pkcs12.load_key_and_certificates(
            base64.b64decode(signing_bundle, validate=True), password.encode() if password else None
        )
        if key is None or certificate is None:
            raise ValueError("Pass signing bundle must contain a certificate and a private key")
        intermediate = x509.load_der_x509_certificate(base64.b64decode(wwdr, validate=True))
        files = {asset.name: asset.read_bytes() for asset in ASSETS.glob("*.png")}
        files["pass.json"] = json.dumps(pass_data, ensure_ascii=False).encode("utf-8")
        manifest = json.dumps(
            {
                filename: hashlib.sha1(data, usedforsecurity=False).hexdigest()
                for filename, data in files.items()
            }
        ).encode("utf-8")
        signature = (
            pkcs7.PKCS7SignatureBuilder()
            .set_data(manifest)
            .add_signer(certificate, key, hashes.SHA256())
            .add_certificate(intermediate)
            .sign(
                serialization.Encoding.DER,
                [pkcs7.PKCS7Options.DetachedSignature, pkcs7.PKCS7Options.Binary],
            )
        )
    except (ValueError, TypeError, OSError) as exc:
        logger.error("Apple Wallet pass signing failed (%s)", type(exc).__name__)
        raise HTTPException(503, "Apple Wallet pass signing is unavailable") from exc

    package = BytesIO()
    with ZipFile(package, "w", ZIP_DEFLATED) as archive:
        for filename, data in files.items():
            archive.writestr(filename, data)
        archive.writestr("manifest.json", manifest)
        archive.writestr("signature", signature)
    return package.getvalue()

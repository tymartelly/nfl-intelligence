"""RFC 3161 timestamp verification utilities."""

import hashlib
import subprocess
import tempfile

from datetime import datetime, timezone
from pathlib import Path

from asn1crypto import tsp


OPENSSL = Path(
    r"C:\Program Files\OpenSSL-Win64\bin\openssl.exe"
)

ROOTS = (
    Path(__file__).resolve().parent
    / "data"
    / "timestamp_evidence"
    / "infrastructure_test"
    / "trusted_roots.pem"
)


def verify_timestamp(
    content,
    response,
    cutoff_utc=None,
    request=None,
):
    result = {
        "verified": False,
        "timestamp_utc": None,
        "content_sha256": None,
        "response_sha256": None,
        "reason": None,
    }

    try:
        if not isinstance(content, bytes):
            raise TypeError("Content must be bytes.")

        if not isinstance(response, bytes):
            raise TypeError("Response must be bytes.")

        result["content_sha256"] = (
            hashlib.sha256(content).hexdigest()
        )

        result["response_sha256"] = (
            hashlib.sha256(response).hexdigest()
        )

        if not OPENSSL.is_file():
            raise FileNotFoundError("OpenSSL unavailable.")

        if not ROOTS.is_file():
            raise FileNotFoundError(
                "Trusted certificate bundle unavailable."
            )

        parsed = tsp.TimeStampResp.load(response)

        status = parsed["status"]["status"].native

        if status not in (
            "granted",
            "granted_with_mods",
        ):
            raise ValueError("Timestamp not granted.")

        token = parsed["time_stamp_token"]

        info = (
            token["content"]
            ["encap_content_info"]
            ["content"].parsed
        )

        timestamp = info["gen_time"].native

        if timestamp.tzinfo is None:
            raise ValueError("Missing timestamp timezone.")

        timestamp = timestamp.astimezone(timezone.utc)

        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)

            content_path = directory / "content.bin"
            response_path = directory / "response.tsr"

            content_path.write_bytes(content)
            response_path.write_bytes(response)

            base = [
                str(OPENSSL),
                "ts",
                "-verify",
                "-in",
                str(response_path),
                "-CAfile",
                str(ROOTS),
            ]

            commands = [
                base + ["-data", str(content_path)]
            ]

            if request is not None:
                request_path = directory / "request.tsq"
                request_path.write_bytes(request)

                commands.append(
                    base + [
                        "-queryfile",
                        str(request_path),
                    ]
                )

            for command in commands:
                verification = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=False,
                )

                if verification.returncode != 0:
                    raise ValueError(
                        "Cryptographic verification failed."
                    )

        result["timestamp_utc"] = timestamp.isoformat()

        if cutoff_utc is not None:
            if cutoff_utc.tzinfo is None:
                raise ValueError(
                    "Cutoff must include timezone."
                )

            if timestamp > cutoff_utc.astimezone(
                timezone.utc
            ):
                raise ValueError(
                    "Timestamp occurred after cutoff."
                )

        result["verified"] = True
        result["reason"] = "verified"

    except Exception as exc:
        result["reason"] = str(exc)

    return result

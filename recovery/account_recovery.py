import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from identity_verification import verify_identity

LOG_DIR = (
    Path(__file__).resolve().parent.parent / "logs"
)

LOG_FILE = LOG_DIR / "recovery_audit.jsonl"


def request_recovery(
    username,
    student_id,
    email,
    recovery_type
):
    matched = verify_identity(
        username,
        student_id,
        email
    )

    valid_type = recovery_type in (
        "PASSWORD", "TOTP"
    )

    if not valid_type:
        status = "DENIED"
        reason = "INVALID_RECOVERY_TYPE"

    elif not matched:
        status = "DENIED"
        reason = "IDENTITY_MISMATCH"

    else:
        status = "PENDING_REVIEW"
        reason = "MANUAL_VERIFICATION_REQUIRED"

    event = {
        "request_id": str(uuid4()),
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "username": username,
        "recovery_type": recovery_type,
        "status": status,
        "reason": reason
    }

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")

    return event


if __name__ == "__main__":
    username = input("Username: ")
    student_id = input("Student ID: ")
    email = input("Email: ")
    recovery_type = input(
        "Recovery type (PASSWORD/TOTP): "
    ).strip().upper()

    result = request_recovery(
        username,
        student_id,
        email,
        recovery_type
    )

    print(json.dumps(result, indent=4))
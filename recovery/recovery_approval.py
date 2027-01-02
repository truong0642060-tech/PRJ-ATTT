import json
from datetime import datetime, timezone

import account_recovery


def review_recovery(
    request_id,
    reviewer,
    identity_verified,
    evidence_ref=""
):
    log_file = account_recovery.LOG_FILE

    if not log_file.exists():
        raise ValueError("No recovery requests found.")

    with open(log_file, encoding="utf-8") as f:
        events = [
            json.loads(line)
            for line in f
            if line.strip()
        ]

    history = [
        event for event in events
        if event["request_id"] == request_id
    ]

    if not history:
        raise ValueError("Request not found.")

    request = history[-1]

    if request["status"] != "PENDING_REVIEW":
        raise ValueError("Request is not pending review.")

    if not reviewer.strip():
        raise ValueError("Reviewer is required.")

    if identity_verified and not evidence_ref.strip():
        raise ValueError("Verification evidence is required.")

    if identity_verified:
        status = "APPROVED"
        reason = "IDENTITY_VERIFIED"
    else:
        status = "DENIED"
        reason = "IDENTITY_NOT_VERIFIED"

    event = {
        "request_id": request_id,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "username": request["username"],
        "recovery_type": request["recovery_type"],
        "reviewer": reviewer,
        "identity_verified": identity_verified,
        "evidence_ref": evidence_ref,
        "status": status,
        "reason": reason
    }

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")

    return event


if __name__ == "__main__":
    print("RECOVERY APPROVAL - LAB SIMULATION")

    request_id = input("Request ID: ").strip()
    reviewer = input("Reviewer: ").strip()

    decision = input(
        "Identity verified (yes/no): "
    ).strip().lower()

    if decision not in ("yes", "no"):
        raise ValueError("Enter yes or no.")

    evidence = input("Evidence reference: ").strip()

    result = review_recovery(
        request_id,
        reviewer,
        decision == "yes",
        evidence
    )

    print(json.dumps(result, indent=4))
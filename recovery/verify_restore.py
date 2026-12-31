import subprocess
import json
from pathlib import Path
from datetime import datetime

CONTAINER = "tv3-recovery-lab-postgres-1"
DB_USER = "keycloak"

SOURCE_DB = "keycloak"
RESTORE_DB = "keycloak_restore_test"
REALM = "digital-identity-lab"

QUERIES = {
    "Realm": f"""
        SELECT id, name FROM realm
        WHERE name = '{REALM}'
        ORDER BY id;
    """,

    "Users": f"""
        SELECT id, username, email, enabled
        FROM user_entity
        WHERE realm_id = (
            SELECT id FROM realm
            WHERE name = '{REALM}'
        )
        ORDER BY id;
    """,

    "Roles": f"""
        SELECT id, name
        FROM keycloak_role
        WHERE realm_id = (
            SELECT id FROM realm
            WHERE name = '{REALM}'
        )
        AND client_role = false
        ORDER BY id;
    """,

    "Role mappings": f"""
        SELECT u.username, r.name
        FROM user_entity u
        JOIN user_role_mapping m ON u.id = m.user_id
        JOIN keycloak_role r ON m.role_id = r.id
        WHERE u.realm_id = (
            SELECT id FROM realm
            WHERE name = '{REALM}'
        )
        ORDER BY u.username, r.name, r.id;
    """
}


def query(database, sql):
    result = subprocess.run(
        [
            "docker", "exec", CONTAINER,
            "psql", "-U", DB_USER,
            "-d", database,
            "-v", "ON_ERROR_STOP=1",
            "--csv", "-t", "-c", sql
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True
    )

    return result.stdout.strip().splitlines()


def main():
    results = []

    print("=" * 50)
    print("KEYCLOAK RESTORE VERIFICATION")
    print("=" * 50)

    for name, sql in QUERIES.items():
        original = query(SOURCE_DB, sql)
        restored = query(RESTORE_DB, sql)

        passed = bool(original) and original == restored

        result = {
            "component": name,
            "original_count": len(original),
            "restored_count": len(restored),
            "status": "PASS" if passed else "FAIL"
        }

        results.append(result)

        print(
            f"{name:20} "
            f"Original: {len(original):3} | "
            f"Restored: {len(restored):3} | "
            f"{result['status']}"
        )

    passed_count = sum(
        r["status"] == "PASS" for r in results
    )

    summary = {
        "test_id": "TC15",
        "timestamp": datetime.now().isoformat(),
        "source_database": SOURCE_DB,
        "restored_database": RESTORE_DB,
        "total_checks": len(results),
        "passed_checks": passed_count,
        "verification_rate": (
            passed_count / len(results) * 100
        ),
        "verification_status": (
            "PASS"
            if passed_count == len(results)
            else "FAIL"
        ),
        "results": results
    }

    output_dir = Path(__file__).resolve().parent.parent / "data"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "restore_verification.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=4)

    print("-" * 50)
    print(f"Passed: {passed_count}/{len(results)}")
    print(f"Verification: {summary['verification_status']}")
    print(f"Report: {output_file}")

    return 0 if passed_count == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
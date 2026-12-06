
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

LOG_FILE = Path("audit/audit_log.jsonl")

GENESIS_HASH = "ZERO_TRUST_BROKER_START"

def get_hash(data):
    text = json.dumps(data, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()

def write_audit_log(event):

    LOG_FILE.parent.mkdir(exist_ok=True)

    previous_hash = GENESIS_HASH

    if LOG_FILE.exists():
        lines = LOG_FILE.read_text(encoding="utf-8").splitlines()

        if lines:
            previous_record = json.loads(lines[-1])
            previous_hash = previous_record["hash"]

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        "previous_hash": previous_hash
    }

    record["hash"] = get_hash(record)

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")

    print("AUDIT: Record saved successfully.")

def verify_audit_log():

    if not LOG_FILE.exists():
        print("No audit log found.")
        return

    previous_hash = GENESIS_HASH

    with LOG_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                print(f"INVALID: Record {line_number} is corrupted.")
                return

            stored_hash = record.pop("hash", None)

            if record.get("previous_hash") != previous_hash:
                print(f"INVALID: Chain broken at record {line_number}.")
                return

            calculated_hash = get_hash(record)

            if stored_hash != calculated_hash:
                print(f"INVALID: Modification detected at record {line_number}.")
                return

            previous_hash = stored_hash

    print("VALID: Audit chain verified. No modification detected.")
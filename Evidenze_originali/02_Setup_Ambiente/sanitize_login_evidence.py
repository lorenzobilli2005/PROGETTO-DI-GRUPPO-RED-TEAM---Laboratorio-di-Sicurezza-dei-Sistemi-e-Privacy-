"""Derive public, token-free evidence from the original local login CDP capture."""

import base64
import hashlib
import json
from pathlib import Path


LOGS = Path(r"C:\Cybersecurity-Project\06_Logs_Output")
SOURCE = LOGS / "_private" / "MAN-001-ui-login-cdp.json"
OUT = LOGS / "MAN-001-ui-login-cdp.redacted.json"
REQUEST = LOGS / "MAN-001-ui-login.request.txt"
RESPONSE = LOGS / "MAN-001-ui-login.response.redacted.txt"

raw = SOURCE.read_bytes()
original = json.loads(raw)
auth = json.loads(original["response"]["body"])["authentication"]
token = auth["token"]
payload = token.split(".")[1]
payload += "=" * (-len(payload) % 4)
claims = json.loads(base64.urlsafe_b64decode(payload))
data = claims.get("data", {})

allowed_request_headers = {"Accept", "Content-Type", "Referer", "User-Agent"}
allowed_response_headers = {"Content-Type", "Content-Length", "Date", "X-Content-Type-Options", "X-Frame-Options"}
public = {
    "test_id": "MAN-001",
    "captured_at_utc": original["captured_at_utc"],
    "source": original["source"],
    "private_original": {
        "path": "06_Logs_Output/_private/MAN-001-ui-login-cdp.json",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
        "excluded_from_delivery": True,
    },
    "request": {
        "method": original["request"]["method"],
        "url": original["request"]["url"],
        "headers": {key: value for key, value in original["request"]["headers"].items() if key in allowed_request_headers},
        "body": json.loads(original["request"]["postData"]),
    },
    "response": {
        "status": original["response"]["status"],
        "statusText": original["response"]["statusText"],
        "headers": {key: value for key, value in original["response"]["headers"].items() if key in allowed_response_headers},
        "body": {"authentication": {"token": "[REDACTED]", "bid": auth["bid"], "umail": auth["umail"]}},
    },
    "jwt_claims_unverified_decode": {
        "id": data.get("id"), "email": data.get("email"), "role": data.get("role")
    },
    "note": "JWT bytes removed; decoded claims are not independent signature validation. Browser UI and admin page provide the functional verification.",
}

OUT.write_text(json.dumps(public, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
REQUEST.write_text(
    "Captured from the UI login via browser CDP; original SHA-256: " + public["private_original"]["sha256"] + "\n"
    + f"{public['request']['method']} {public['request']['url']} HTTP/1.1\n"
    + "\n".join(f"{key}: {value}" for key, value in public["request"]["headers"].items())
    + "\n\n" + json.dumps(public["request"]["body"], ensure_ascii=False) + "\n",
    encoding="utf-8",
)
RESPONSE.write_text(
    "Captured from the UI login via browser CDP; token redacted\n"
    + f"HTTP/1.1 {public['response']['status']} {public['response']['statusText']}\n"
    + "\n".join(f"{key}: {value}" for key, value in public["response"]["headers"].items())
    + "\n\n" + json.dumps(public["response"]["body"], ensure_ascii=False) + "\n",
    encoding="utf-8",
)
print(f"{OUT.name}: {hashlib.sha256(OUT.read_bytes()).hexdigest()}")
print(f"{REQUEST.name}: {hashlib.sha256(REQUEST.read_bytes()).hexdigest()}")
print(f"{RESPONSE.name}: {hashlib.sha256(RESPONSE.read_bytes()).hexdigest()}")

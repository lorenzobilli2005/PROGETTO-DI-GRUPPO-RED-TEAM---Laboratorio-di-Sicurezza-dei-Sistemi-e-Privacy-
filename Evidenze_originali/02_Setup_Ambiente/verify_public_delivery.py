"""Check delivery contents and prevent inclusion of the local admin session token."""

import hashlib
import json
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(r"C:\Cybersecurity-Project")
PRIVATE = ROOT / "06_Logs_Output" / "_private" / "MAN-001-ui-login-cdp.json"
ARCHIVE = ROOT / "09_Consegna_ZIP" / "VAPT_Exploitation_PostExploitation_2026-10-16.zip"
REQUIRED = {
    "08_Relazione/RELAZIONE_FINALE_FASI_3_4.pdf",
    "03_Exploitation/MAN-001-SQLi-login-admin-2026-10-15.md",
    "03_Exploitation/MAN-002-DOM-XSS-2026-10-15.md",
    "04_PostExploitation/ESITO_POST_EXPLOITATION_2026-10-15.md",
    "06_Logs_Output/MAN-001-ui-login-cdp.redacted.json",
    "06_Logs_Output/MAN-002-browser-cdp.json",
    "06_Logs_Output/VERIFICA_DOCUMENTALE_TERMINALE_2026-10-16.txt",
    "06_Logs_Output/VISUALIZZAZIONE_COMANDI_SETUP_2026-10-16.txt",
    "06_Logs_Output/VERIFICA_DOCKER_PS_2026-10-16.txt",
    "06_Logs_Output/VERIFICA_WHOAMI_2026-10-16.txt",
    "06_Logs_Output/NOTA_VERIFICA_DOCUMENTALE_TERMINALE_2026-10-16.md",
    "06_Logs_Output/MAN-001-ui-login.request.display.redacted.txt",
    "06_Logs_Output/PROVA_1_FINESTRA_POWERSHELL_2026-10-16.txt",
    "06_Logs_Output/PROVA_2_FINESTRA_POWERSHELL_2026-10-16.txt",
    "06_Logs_Output/PROVA_3_FINESTRA_POWERSHELL_2026-10-16.txt",
    "06_Logs_Output/PROVA_4_FINESTRA_POWERSHELL_2026-10-16.txt",
    "02_Setup_Ambiente/mostra_prova_1_digest_2026-10-16.ps1",
    "02_Setup_Ambiente/mostra_prova_2_container_http_2026-10-16.ps1",
    "02_Setup_Ambiente/mostra_prova_3_sqli_tracce_2026-10-16.ps1",
    "02_Setup_Ambiente/mostra_prova_4_xss_eventi_2026-10-16.ps1",
    "05_Screenshots/MAN001_ADMIN_SECTION.jpg",
    "05_Screenshots/MAN001_ADMIN_FEEDBACK_READONLY.jpg",
    "05_Screenshots/MAN002_XSS_IFRAME_AFTER_ALERT.jpg",
    "05_Screenshots/TERM01_DOCKER_DIGEST_VERSION_2026-10-16.png",
    "05_Screenshots/TERM02_CONTAINER_HTTP_ANON_2026-10-16.png",
    "05_Screenshots/TERM03_SQLI_HTTP_REDACTED_2026-10-16.png",
    "05_Screenshots/TERM04_XSS_CDP_EVENT_2026-10-16.png",
    "VAPT_PLAN.md",
    "07_Utilizzo_IA/AI_USAGE_LOG.md",
}

original = json.loads(PRIVATE.read_text(encoding="utf-8"))
token = json.loads(original["response"]["body"])["authentication"]["token"].encode()
with ZipFile(ARCHIVE) as bundle:
    names = set(bundle.namelist())
    missing = sorted(REQUIRED - names)
    forbidden = sorted(name for name in names if "_private" in Path(name).parts or name.lower().endswith((".exe", ".msi")))
    token_locations = sorted(name for name in names if token in bundle.read(name))
    result = {
        "archive": str(ARCHIVE),
        "archive_sha256": hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),
        "member_count": len(names),
        "required_missing": missing,
        "forbidden_members": forbidden,
        "admin_token_locations": token_locations,
        "crc_check": bundle.testzip(),
    }

OUT = ROOT / "09_Consegna_ZIP" / "VERIFICA_CONSEGNA_2026-10-16.json"
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
if missing or forbidden or token_locations or result["crc_check"] is not None:
    raise SystemExit(1)

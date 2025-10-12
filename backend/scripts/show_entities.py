import sys
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.scripts.run_glpi_validation import load_env_local
from backend.utils.glpi_client import GLPIClient
import requests


def main() -> None:
    load_env_local()
    c = GLPIClient()
    sess = c.init_session(get_full_session=True)
    tok = sess.get("session_token") or sess.get("session", {}).get("token")
    if not tok:
        print("Erro: Session-Token não obtido")
        return
    url_active = f"{c.base_url.rstrip('/')}/getActiveEntities"
    url_my = f"{c.base_url.rstrip('/')}/getMyEntities"
    ra = requests.get(url_active, headers=c._headers(tok), timeout=c.timeout)
    rm = requests.get(url_my, headers=c._headers(tok), timeout=c.timeout)
    print("getActiveEntities:", ra.status_code, ra.text)
    print("getMyEntities:", rm.status_code, rm.text[:1000])


if __name__ == "__main__":
    main()
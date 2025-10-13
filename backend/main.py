import logging
import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )

def load_env_files() -> None:
    """Carrega variáveis de ambiente de arquivos .env locais, se existirem."""
    here = Path(__file__).parent
    candidates = [here / ".env.local", here / ".env"]
    for p in candidates:
        if p.exists():
            try:
                for line in p.read_text(encoding="utf-8").splitlines():
                    if not line or line.strip().startswith("#"):
                        continue
                    if "=" in line:
                        k, v = line.split("=", 1)
                        k, v = k.strip(), v.strip()
                        if k and v and (k not in os.environ):
                            os.environ[k] = v
            except Exception:
                pass

setup_logging()
load_env_files()

from backend.api import carregadores_router
from backend.logic.carregadores_logic import get_carregadores, _start_session, _get_active_entity_ids

app = FastAPI(title="Dashboard Carregadores")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5000",
        "http://127.0.0.1:5000",
        "http://localhost:5001",
        "http://127.0.0.1:5001",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
        "http://localhost:5181",
        "http://127.0.0.1:5181",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(carregadores_router.router)

@app.get("/health")
def health() -> dict:
    itens_resp = get_carregadores()
    occ = sum(1 for it in itens_resp.itens if it.ocupado)
    # Diagnóstico leve: base GLPI e entidades ativas
    sess = _start_session()
    client = sess["client"]
    token = sess.get("token")
    active_entities = _get_active_entity_ids(client, token)
    return {
        "status": "ok",
        "force_entity_id": os.environ.get("FORCE_ENTITY_ID"),
        "glpi_occupied_status": os.environ.get("GLPI_OCCUPIED_STATUS", "2,3,4"),
        "qtd_carregadores": len(itens_resp.itens),
        "qtd_ocupados": occ,
        "glpi_base_url": client.base_url,
        "glpi_itemtype_carregador": client.itemtype_carregador,
        "active_entities": active_entities,
    }

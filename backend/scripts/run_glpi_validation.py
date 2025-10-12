import argparse
from typing import List
import sys
import os
from pathlib import Path

# Garantir que o diretório do projeto esteja no PYTHONPATH
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.logic.carregadores_logic import get_carregadores, get_carregador_tickets


def load_env_local() -> None:
    env_path = ROOT / "backend" / ".env.local"
    if env_path.exists():
        try:
            for line in env_path.read_text(encoding="utf-8").splitlines():
                if not line or line.strip().startswith("#"):
                    continue
                if "=" in line:
                    k, v = line.split("=", 1)
                    k, v = k.strip(), v.strip()
                    if k and v and (k not in os.environ):
                        os.environ[k] = v
        except Exception:
            pass


def main():
    parser = argparse.ArgumentParser(description="Validação rápida — Carregadores via Item_Ticket")
    parser.add_argument("--limit", type=int, default=50, help="Limite de linhas de saída")
    args = parser.parse_args()

    load_env_local()

    resp = get_carregadores()
    print(f"Total vínculos: {resp.qtd_vinculos} | tempo_consulta: {resp.tempo_consulta_ms}ms | p95: {resp.p95_ms}ms")

    count = 0
    for item in resp.itens:
        if args.limit and count >= args.limit:
            break
        if item.ocupado:
            print(f"Carregador {item.id} | Ocupado desde {item.desde or '-'} | Ticket {item.ticket_id}")
        else:
            print(f"Carregador {item.id} | Disponível")
        count += 1

    # Amostra de tickets por um carregador ocupado
    for item in resp.itens:
        if item.ocupado and item.ticket_id:
            tickets = get_carregador_tickets(item.id)
            print(f"Tickets ativos para Carregador {item.id}:")
            for t in tickets:
                print(f" - Ticket {t.id} (status={t.status}) | {t.name} | date={t.date} | time_spent={t.time_spent}")
            break


if __name__ == "__main__":
    main()
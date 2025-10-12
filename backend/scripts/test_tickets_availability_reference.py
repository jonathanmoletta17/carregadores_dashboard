import os
import sys
from datetime import datetime, timezone
from typing import List, Dict, Any

from backend.utils.glpi_client import GLPIClient, GLPIQuery, GLPICriterion


def parse_dt(dt_str: str) -> datetime | None:
    if not dt_str:
        return None
    # GLPI typically uses 'YYYY-MM-DD HH:MM:SS' in server timezone.
    try:
        return datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except Exception:
        return None


def minutes_since(date_str: str | None) -> int | None:
    dt = parse_dt(date_str) if date_str else None
    if not dt:
        return None
    now = datetime.now(timezone.utc)
    diff = now - dt
    mins = int(diff.total_seconds() // 60)
    return max(0, mins)


def fetch_ticket_info(client: GLPIClient, ticket_id: int, session_token: str) -> Dict[str, Any] | None:
    # Resolve field IDs for robustness
    id_id = client.get_search_option_id("Ticket", "id", session_token) or "2"
    status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
    closedate_id = client.get_search_option_id("Ticket", "closedate", session_token) or "31"
    solvedate_id = client.get_search_option_id("Ticket", "solvedate", session_token) or "32"
    date_mod_id = client.get_search_option_id("Ticket", "date_mod", session_token) or "16"
    date_id = client.get_search_option_id("Ticket", "date", session_token) or "15"

    q = GLPIQuery(
        resource="Ticket",
        criteria=[GLPICriterion(field=id_id, operator="equals", value=int(ticket_id))],
        forcedisplay=[
            id_id, status_id, closedate_id, solvedate_id, date_mod_id, date_id,
            "id", "status", "closedate", "solvedate", "date_mod", "date",
        ],
        limit=1,
    )
    res = client.search(q, session_token)
    rows: List[Dict[str, Any]] = []
    if isinstance(res, dict) and isinstance(res.get("data"), list):
        rows = [r for r in res.get("data") if isinstance(r, dict)]
    elif isinstance(res, list):
        rows = [r for r in res if isinstance(r, dict)]
    return rows[0] if rows else None


def fetch_ticket_info_via_get(client: GLPIClient, ticket_id: int, session_token: str) -> Dict[str, Any] | None:
    import requests
    url = f"{client.base_url.rstrip('/')}/Ticket/{ticket_id}"
    r = requests.get(url, headers=client._headers(session_token), timeout=client.timeout)
    if r.status_code != 200:
        return None
    js = r.json() or {}
    return js if isinstance(js, dict) else None


def list_log_search_options(client: GLPIClient, session_token: str) -> None:
    try:
        opts = client.list_search_options("Log", session_token)
        print("\nCampos Log (amostra):")
        if isinstance(opts, dict):
            cnt = 0
            for k, v in opts.items():
                if isinstance(v, dict):
                    print(f" - {k}: {v.get('field')} :: {v.get('name')}")
                    cnt += 1
                    if cnt >= 15:
                        break
        elif isinstance(opts, list):
            for v in opts[:15]:
                if isinstance(v, dict):
                    print(f" - {v.get('id')}: {v.get('field')} :: {v.get('name')}")
    except Exception:
        pass


def fetch_ticket_status_change_log(client: GLPIClient, ticket_id: int, session_token: str) -> Dict[str, Any] | None:
    """Busca logs do Ticket e tenta identificar o evento de mudança de status para solved/closed.
    Retorna o log mais recente compatível com solved/closed, com sua data."""
    # IDs de campo em Log
    itemtype_id = client.get_search_option_id("Log", "itemtype", session_token) or "131"
    items_id_id = client.get_search_option_id("Log", "items_id", session_token) or "13"
    date_id = client.get_search_option_id("Log", "date", session_token) or "15"
    id_id = client.get_search_option_id("Log", "id", session_token) or "1"
    # Campos de conteúdo variam; tentaremos várias opções
    content_id = client.get_search_option_id("Log", "content", session_token) or "4"
    linked_action_id = client.get_search_option_id("Log", "linked_action", session_token) or "8"

    q = GLPIQuery(
        resource="Log",
        criteria=[
            GLPICriterion(field=itemtype_id, operator="equals", value="Ticket"),
            GLPICriterion(field=items_id_id, operator="equals", value=int(ticket_id), link="AND"),
        ],
        forcedisplay=[
            id_id, date_id, content_id, linked_action_id,
            "id", "date", "content", "linked_action", "itemtype", "items_id",
        ],
        limit=200,
    )
    res = client.search(q, session_token)
    rows: List[Dict[str, Any]] = []
    if isinstance(res, dict) and isinstance(res.get("data"), list):
        rows = [r for r in res.get("data") if isinstance(r, dict)]
    elif isinstance(res, list):
        rows = [r for r in res if isinstance(r, dict)]

    target_keywords = {"solved", "closed", "status", "fechado", "solucionado"}
    best_row: Dict[str, Any] | None = None
    best_dt: datetime | None = None

    for r in rows:
        # Conteúdo pode estar em várias chaves; agregamos texto
        texts: List[str] = []
        for key in [content_id, linked_action_id, "content", "linked_action"]:
            val = r.get(key)
            if isinstance(val, str) and val:
                texts.append(val.lower())
        blob = " ".join(texts)
        if not blob:
            continue
        if any(kw in blob for kw in target_keywords):
            dt_str = r.get(date_id) or r.get("date")
            dt = parse_dt(dt_str) if dt_str else None
            if dt and (best_dt is None or dt > best_dt):
                best_dt = dt
                best_row = {"date": dt_str, "id": r.get(id_id) or r.get("id"), "match": blob[:200]}

    return best_row


def main():
    args = sys.argv[1:]
    if not args:
        print("Usage: python -m backend.scripts.test_tickets_availability_reference <ticket_id> [<ticket_id> ...]")
        sys.exit(1)

    # Prepare client
    api_url = os.environ.get("API_URL")
    app_token = os.environ.get("APP_TOKEN")
    user_token = os.environ.get("USER_TOKEN")
    if not api_url or not app_token or not user_token:
        print("API_URL/APP_TOKEN/USER_TOKEN envs are required")
        sys.exit(2)

    # GLPIClient lê envs internamente
    os.environ["API_URL"] = api_url
    os.environ["APP_TOKEN"] = app_token
    os.environ["USER_TOKEN"] = user_token
    client = GLPIClient()
    init = client.init_session()
    session_token = (
        init.get("session_token")
        or (init.get("session") or {}).get("session_token")
        or ""
    )
    if not session_token:
        print("Falha ao obter Session-Token do GLPI")
        sys.exit(3)

    # Opcional: mudar entidade ativa se configurado
    if os.environ.get("GLPI_CHANGE_ENTITY", "0") == "1":
        ent_id = os.environ.get("FORCE_ENTITY_ID", "1")
        import requests
        url = f"{client.base_url.rstrip('/')}/changeActiveEntities"
        params = {"entities_id": ent_id, "session_write": "true"}
        r = requests.get(url, headers=client._headers(session_token), params=params, timeout=client.timeout)
        try:
            r.raise_for_status()
        except Exception:
            print(f"Aviso: não foi possível mudar entidade ativa para {ent_id}")

    ticket_ids = [int(a) for a in args]
    for tid in ticket_ids:
        print(f"\n=== Ticket {tid} ===")
        info = fetch_ticket_info(client, tid, session_token) or fetch_ticket_info_via_get(client, tid, session_token)
        if not info:
            print("Ticket não encontrado")
            continue

        # Prefer numeric IDs returned by listSearchOptions when payload usa chaves numéricas
        status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
        closedate_id = client.get_search_option_id("Ticket", "closedate", session_token) or "17"
        solvedate_id = client.get_search_option_id("Ticket", "solvedate", session_token) or "19"
        date_mod_id = client.get_search_option_id("Ticket", "date_mod", session_token) or "16"
        date_id = client.get_search_option_id("Ticket", "date", session_token) or "15"

        status = info.get(status_id)
        closedate = info.get(closedate_id)
        solvedate = info.get(solvedate_id)
        date_mod = info.get(date_mod_id)
        date = info.get(date_id)

        print(f"status: {status}")
        print(f"closedate: {closedate}")
        print(f"solvedate: {solvedate}")
        print(f"date_mod: {date_mod}")
        print(f"date: {date}")

        ref = closedate or solvedate or date_mod or date
        mins = minutes_since(ref)
        print(f"referência: {ref}")
        print(f"minutos desde referência: {mins}")

        if ref is None:
            # Dump leve para diagnosticar formatos/keys
            try:
                import json as _json
                print("Raw ticket payload:")
                print(_json.dumps(info, ensure_ascii=False, indent=2)[:2000])
            except Exception:
                pass
        else:
            # Buscar o log exato da mudança de status para solved/closed
            log_row = fetch_ticket_status_change_log(client, tid, session_token)
            if log_row:
                log_mins = minutes_since(log_row.get("date"))
                print(f"Log status change: date {log_row.get('date')}, minutos {log_mins}, hint '{log_row.get('match')}'")
            else:
                print("Log status change não encontrado ou não legível")

        # Listar vínculos Item_Ticket deste ticket
        item_tickets = client.list_item_tickets_for_ticket(tid, session_token) or []
        if not item_tickets:
            print("Sem vínculos Item_Ticket para este ticket")
        else:
            print("Vínculos Item_Ticket:")
            for it in item_tickets:
                print(f" - id: {it.get('id')}, items_id: {it.get('items_id')}, itemtype: {it.get('itemtype')}")

    # Consulta meta: último ticket resolvido/fechado por carregador
    def last_closed_or_solved_for_carregador(carregador_id: int) -> Dict[str, Any] | None:
        # IDs de campo para Item_Ticket e Ticket
        itemtype_id_item_ticket = client.get_search_option_id("Item_Ticket", "itemtype", session_token) or "131"
        items_id_id_item_ticket = client.get_search_option_id("Item_Ticket", "items_id", session_token) or "13"
        status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
        closedate_id = client.get_search_option_id("Ticket", "closedate", session_token) or "17"
        solvedate_id = client.get_search_option_id("Ticket", "solvedate", session_token) or "19"
        date_mod_id = client.get_search_option_id("Ticket", "date_mod", session_token) or "16"
        date_id = client.get_search_option_id("Ticket", "date", session_token) or "15"

        criteria = [
            GLPICriterion(field=itemtype_id_item_ticket, operator="equals", value=client.itemtype_carregador, meta=True, itemtype="Item_Ticket"),
            GLPICriterion(field=items_id_id_item_ticket, operator="equals", value=str(carregador_id), link="AND", meta=True, itemtype="Item_Ticket"),
            GLPICriterion(field=status_id, operator="equals", value="5", link="AND"),  # solved
            GLPICriterion(field=status_id, operator="equals", value="6", link="OR"),   # closed
        ]
        forcedisplay = [
            "id", status_id, closedate_id, solvedate_id, date_mod_id, date_id,
            "status", "closedate", "solvedate", "date_mod", "date",
        ]
        q = GLPIQuery(resource="Ticket", criteria=criteria, forcedisplay=forcedisplay, limit=200)
        res = client.search(q, session_token)
        rows: List[Dict[str, Any]] = []
        if isinstance(res, dict) and isinstance(res.get("data"), list):
            rows = [r for r in res.get("data") if isinstance(r, dict)]
        elif isinstance(res, list):
            rows = [r for r in res if isinstance(r, dict)]
        # Encontrar a maior data entre closedate/solvedate/date_mod
        best_row: Dict[str, Any] | None = None
        best_dt: datetime | None = None
        for r in rows:
            c = r.get(closedate_id) or r.get("closedate")
            s = r.get(solvedate_id) or r.get("solvedate")
            dm = r.get(date_mod_id) or r.get("date_mod")
            ref = c or s or dm
            dt = parse_dt(ref) if ref else None
            if dt and (best_dt is None or dt > best_dt):
                best_dt = dt
                best_row = r
        return best_row

    def last_closed_or_solved_via_item_ticket(carregador_id: int) -> Dict[str, Any] | None:
        # Tenta via /search/Item_Ticket primeiro
        try:
            q_it = client.build_item_ticket_por_carregador_query(carregador_id, session_token)
            res_it = client.search(q_it, session_token)
        except Exception:
            res_it = None
        # Se falhar ou vier vazio, tenta sub-recurso direto
        if not res_it:
            import requests
            url = f"{client.base_url.rstrip('/')}/{client.itemtype_carregador}/{carregador_id}/Item_Ticket"
            r = requests.get(url, headers=client._headers(session_token), timeout=client.timeout)
            if r.status_code != 200:
                return None
            res_it = r.json()
        rows_it: List[Dict[str, Any]] = []
        if isinstance(res_it, dict) and isinstance(res_it.get("data"), list):
            rows_it = [r for r in res_it.get("data") if isinstance(r, dict)]
        elif isinstance(res_it, list):
            rows_it = [r for r in res_it if isinstance(r, dict)]

        # IDs campo para tickets
        status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
        closedate_id = client.get_search_option_id("Ticket", "closedate", session_token) or "17"
        solvedate_id = client.get_search_option_id("Ticket", "solvedate", session_token) or "19"
        date_mod_id = client.get_search_option_id("Ticket", "date_mod", session_token) or "16"
        ticket_id_id = client.get_search_option_id("Item_Ticket", "tickets_id", session_token) or "3"

        best_row: Dict[str, Any] | None = None
        best_dt: datetime | None = None

        for it in rows_it:
            tid = it.get(ticket_id_id) or it.get("tickets_id")
            if not tid:
                continue
            info = fetch_ticket_info_via_get(client, int(str(tid)), session_token)
            if not info:
                continue
            # Filtrar apenas status 5/6
            st = info.get(status_id)
            if str(st) not in {"5", "6"}:
                continue
            ref = info.get(closedate_id) or info.get(solvedate_id) or info.get(date_mod_id)
            dt = parse_dt(ref) if ref else None
            if dt and (best_dt is None or dt > best_dt):
                best_dt = dt
                best_row = {"ticket_id": tid, "status": st, "ref": ref}
        return best_row

    # Rodar para carregadores descobertos nos dois tickets
    print("\n=== Meta consulta: último resolvido/fechado por carregador ===")
    for carg_id in [2, 4]:
        row = last_closed_or_solved_via_item_ticket(carg_id)
        if not row:
            print(f"Carregador {carg_id}: nenhum ticket resolvido/fechado retornado (via Item_Ticket)")
            continue
        mins = minutes_since(row.get("ref"))
        print(f"Carregador {carg_id}: ticket {row.get('ticket_id')}, status {row.get('status')}, referência {row.get('ref')}, minutos {mins}")

    # Encerramento de sessão não é necessário aqui; GLPI expira por tempo


if __name__ == "__main__":
    main()
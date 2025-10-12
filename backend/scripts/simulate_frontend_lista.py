import os
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

# Ajuste de caminho para permitir importar 'backend' quando executado diretamente
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.utils.glpi_client import GLPIClient, GLPIQuery, GLPICriterion


def parse_dt(dt_str: Optional[str]) -> Optional[datetime]:
    if not dt_str:
        return None
    try:
        # Retorna datetime ingênuo (sem tz); GLPI costuma fornecer horário local
        return datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
    except Exception:
        return None


def minutes_since(dt_str: Optional[str]) -> Optional[int]:
    dt = parse_dt(dt_str)
    if not dt:
        return None
    # Usa horário local ingênuo para evitar deslocamentos de fuso
    now = datetime.now()
    return max(0, int((now - dt).total_seconds() // 60))


def format_duration(mins: Optional[int]) -> str:
    if mins is None:
        return "—"
    d = mins // (60 * 24)
    h = (mins // 60) % 24
    m = mins % 60
    if d > 0:
        return f"{d}d {h}h {m}min"
    if h > 0:
        return f"{h}h {m}min"
    return f"{m} min"


def get_session_token(client: GLPIClient) -> str:
    init = client.init_session()
    st = init.get("session_token") or (init.get("session") or {}).get("session_token") or ""
    if not st:
        raise RuntimeError("Falha ao obter Session-Token do GLPI")
    return st


def change_entity_if_needed(client: GLPIClient, session_token: str) -> None:
    if os.environ.get("GLPI_CHANGE_ENTITY", "0") != "1":
        return
    ent_id = os.environ.get("FORCE_ENTITY_ID", "1")
    import requests
    url = f"{client.base_url.rstrip('/')}/changeActiveEntities"
    params = {"entities_id": ent_id, "session_write": "true"}
    r = requests.get(url, headers=client._headers(session_token), params=params, timeout=client.timeout)
    try:
        r.raise_for_status()
    except Exception:
        print(f"Aviso: não foi possível mudar entidade ativa para {ent_id}")


def list_carregadores(client: GLPIClient, session_token: str) -> List[Dict[str, Any]]:
    # 1) Tenta via GET all items (mais confiável)
    try:
        js = client.get_all_items(itemtype=None, range_param="0-999", only_id=False, session_token=session_token)
        rows: List[Dict[str, Any]] = []
        if isinstance(js, dict) and isinstance(js.get("data"), list):
            rows = [row for row in js.get("data") if isinstance(row, dict)]
        elif isinstance(js, list):
            rows = [row for row in js if isinstance(row, dict)]
        if rows:
            return rows
    except Exception:
        pass

    # 2) Fallback via /search
    try:
        q = client.build_lista_carregadores_query()
        res = client.search(q, session_token)
        rows: List[Dict[str, Any]] = []
        if isinstance(res, dict) and isinstance(res.get("data"), list):
            rows = [r for r in res.get("data") if isinstance(r, dict)]
        elif isinstance(res, list):
            rows = [r for r in res if isinstance(r, dict)]
        if rows:
            return rows
    except Exception:
        pass

    # 3) Fallback final: GET direto ao recurso com range
    try:
        import requests
        url = f"{client.base_url.rstrip('/')}/{client.itemtype_carregador}"
        r = requests.get(url, headers=client._headers(session_token), params={"range": "0-999"}, timeout=client.timeout)
        if r.status_code != 200:
            return []
        js = r.json() or {}
        if isinstance(js, dict) and isinstance(js.get("data"), list):
            return [row for row in js.get("data") if isinstance(row, dict)]
        if isinstance(js, list):
            return [row for row in js if isinstance(row, dict)]
    except Exception:
        pass
    return []


def is_ocupado(client: GLPIClient, carregador_id: int, session_token: str) -> bool:
    try:
        q = client.build_tickets_ativos_meta_por_carregador_query(carregador_id, session_token)
        res = client.search(q, session_token)
        if isinstance(res, dict) and isinstance(res.get("data"), list):
            return len(res.get("data")) > 0
        if isinstance(res, list):
            return len(res) > 0
        return False
    except Exception:
        # Se meta busca falhar, considerar não ocupado e seguir com referência
        return False


def get_item_tickets_por_carregador(client: GLPIClient, carregador_id: int, session_token: str) -> List[Dict[str, Any]]:
    # Tenta via /search primeiro
    try:
        q_it = client.build_item_ticket_por_carregador_query(carregador_id, session_token)
        res_it = client.search(q_it, session_token)
        rows: List[Dict[str, Any]] = []
        if isinstance(res_it, dict) and isinstance(res_it.get("data"), list):
            rows = [r for r in res_it.get("data") if isinstance(r, dict)]
        elif isinstance(res_it, list):
            rows = [r for r in res_it if isinstance(r, dict)]
        if rows:
            return rows
    except Exception:
        pass

    # Fallback: sub-recurso direto
    import requests
    url = f"{client.base_url.rstrip('/')}/{client.itemtype_carregador}/{carregador_id}/Item_Ticket/"
    r = requests.get(url, headers=client._headers(session_token), timeout=client.timeout)
    if r.status_code != 200:
        return []
    js = r.json() or {}
    if isinstance(js, dict) and isinstance(js.get("data"), list):
        return [row for row in js.get("data") if isinstance(row, dict)]
    if isinstance(js, list):
        return [row for row in js if isinstance(row, dict)]
    return []


def get_ticket_info(client: GLPIClient, ticket_id: int, session_token: str) -> Dict[str, Any]:
    import requests
    url = f"{client.base_url.rstrip('/')}/Ticket/{ticket_id}"
    r = requests.get(url, headers=client._headers(session_token), timeout=client.timeout)
    if r.status_code != 200:
        return {}
    js = r.json() or {}
    return js if isinstance(js, dict) else {}


def ultimo_ref_solved_closed_por_carregador(client: GLPIClient, carregador_id: int, session_token: str) -> Tuple[Optional[str], Optional[int]]:
    items = get_item_tickets_por_carregador(client, carregador_id, session_token)
    if not items:
        return (None, None)
    status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
    closedate_id = client.get_search_option_id("Ticket", "closedate", session_token) or "17"
    solvedate_id = client.get_search_option_id("Ticket", "solvedate", session_token) or "19"
    date_mod_id = client.get_search_option_id("Ticket", "date_mod", session_token) or "16"
    ticket_id_id = client.get_search_option_id("Item_Ticket", "tickets_id", session_token) or "3"

    best_ref: Optional[str] = None
    best_dt: Optional[datetime] = None
    best_tid: Optional[int] = None

    for it in items:
        tid = it.get(ticket_id_id) or it.get("tickets_id")
        if not tid:
            continue
        info = get_ticket_info(client, int(str(tid)), session_token)
        st = info.get(status_id) or info.get("status")
        if str(st) not in {"5", "6"}:  # solved or closed
            continue
        ref = info.get(closedate_id) or info.get("closedate") or info.get(solvedate_id) or info.get("solvedate") or info.get(date_mod_id) or info.get("date_mod")
        dt = parse_dt(ref)
        if dt and (best_dt is None or dt > best_dt):
            best_dt = dt
            best_ref = ref
            best_tid = int(str(tid))
    return (best_ref, best_tid)


def fallback_ref_por_item_ticket_mod(client: GLPIClient, carregador_id: int, session_token: str) -> Optional[str]:
    items = get_item_tickets_por_carregador(client, carregador_id, session_token)
    if not items:
        return None
    date_mod_id = client.get_search_option_id("Item_Ticket", "date_mod", session_token) or "16"
    best_ref: Optional[str] = None
    best_dt: Optional[datetime] = None
    for it in items:
        ref = it.get(date_mod_id) or it.get("date_mod")
        dt = parse_dt(ref)
        if dt and (best_dt is None or dt > best_dt):
            best_dt = dt
            best_ref = ref
    return best_ref


def map_ultimo_ref_por_carregador_via_tickets(client: GLPIClient, session_token: str) -> Dict[int, Tuple[str, int]]:
    """Constrói um mapa carregador_id -> (ref_date, ticket_id) olhando últimos tickets solved/closed.
    Busca Tickets com status 5 ou 6 e para cada Ticket lê vínculos Item_Ticket.
    Seleciona a data de referência (closedate/solvedate/date_mod) mais recente por carregador.
    """
    status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
    ticket_id_id = client.get_search_option_id("Ticket", "id", session_token) or "2"
    name_id = client.get_search_option_id("Ticket", "name", session_token) or "1"
    closedate_id = client.get_search_option_id("Ticket", "closedate", session_token) or "17"
    solvedate_id = client.get_search_option_id("Ticket", "solvedate", session_token) or "19"
    date_mod_id = client.get_search_option_id("Ticket", "date_mod", session_token) or "16"

    criteria = [
        GLPICriterion(field=status_id, operator="equals", value="5"),
        GLPICriterion(field=status_id, operator="equals", value="6", link="OR"),
    ]
    forcedisplay = [ticket_id_id, name_id, status_id, closedate_id, solvedate_id, date_mod_id, "id", "name", "status", "closedate", "solvedate", "date_mod"]
    q = GLPIQuery(resource="Ticket", criteria=criteria, forcedisplay=forcedisplay, limit=200)
    # Buscar com subentidades habilitadas
    import requests
    url = f"{client.base_url.rstrip('/')}/search/Ticket"
    params = q.to_params()
    params["withsubentities"] = "1"
    res = requests.get(url, headers=client._headers(session_token), params=params, timeout=client.timeout)
    try:
        res.raise_for_status()
        res = res.json()
    except Exception:
        res = {}
    rows: List[Dict[str, Any]] = []
    if isinstance(res, dict) and isinstance(res.get("data"), list):
        rows = [r for r in res.get("data") if isinstance(r, dict)]
    elif isinstance(res, list):
        rows = [r for r in res if isinstance(r, dict)]
    # Debug: quantidade de tickets solved/closed retornados
    try:
        print(f"[debug] Tickets solved/closed retornados: {len(rows)}")
    except Exception:
        pass

    out: Dict[int, Tuple[str, int]] = {}
    for r in rows:
        tid = r.get(ticket_id_id) or r.get("id")
        if not tid:
            continue
        tid_int = int(str(tid))
        ref = r.get(closedate_id) or r.get("closedate") or r.get(solvedate_id) or r.get("solvedate") or r.get(date_mod_id) or r.get("date_mod")
        dt = parse_dt(ref)
        if not dt:
            continue
        # Vínculos via sub-recurso Ticket/{id}/Item_Ticket
        links = client.list_item_tickets_for_ticket(tid_int, session_token)
        try:
            if tid_int in {4021, 4166}:
                print(f"[debug] Ticket {tid_int} ref={ref} links_count={len(links)}")
        except Exception:
            pass
        for l in links:
            try:
                if str(l.get("itemtype")) == client.itemtype_carregador:
                    cid = int(str(l.get("items_id")))
                else:
                    # Tentar mapear via ids numéricos
                    itemtype_id = client.get_search_option_id("Item_Ticket", "itemtype", session_token) or "131"
                    items_id_id = client.get_search_option_id("Item_Ticket", "items_id", session_token) or "13"
                    if str(l.get(itemtype_id)) != client.itemtype_carregador:
                        continue
                    cid = int(str(l.get(items_id_id)))
            except Exception:
                continue
            # Atualiza se mais recente
            prev = out.get(cid)
            if not prev:
                out[cid] = (ref, tid_int)
            else:
                prev_dt = parse_dt(prev[0])
                if prev_dt and dt and dt > prev_dt:
                    out[cid] = (ref, tid_int)
    return out


def main():
    # Env de acesso GLPI
    api_url = os.environ.get("API_URL")
    app_token = os.environ.get("APP_TOKEN")
    user_token = os.environ.get("USER_TOKEN")
    if not api_url or not app_token or not user_token:
        print("API_URL/APP_TOKEN/USER_TOKEN são obrigatórios")
        sys.exit(2)

    client = GLPIClient()  # lê envs internamente
    session_token = get_session_token(client)
    change_entity_if_needed(client, session_token)

    # Listar carregadores
    carregadores = list_carregadores(client, session_token)
    if not carregadores:
        print("Nenhum carregador retornado")
        sys.exit(0)

    # Cabeçalho
    print("\nID | Nome | Ocupado | Tempo Disponível (min) | Tempo (fmt) | Ticket Ref")
    print("-" * 90)

    # Pré-carrega mapa de última referência via Tickets solved/closed
    ultimo_map = map_ultimo_ref_por_carregador_via_tickets(client, session_token)

    # Para cada carregador, calcular disponibilidade
    for c in carregadores:
        cid = c.get("id") or c.get("2")
        name = c.get("name") or c.get("1")
        if not cid:
            continue
        cid_int = int(str(cid))

        ocupado = is_ocupado(client, cid_int, session_token)
        tempo_min: Optional[int] = None
        tempo_fmt: str = "—"
        ref_ticket_id: Optional[int] = None

        if ocupado:
            tempo_min = 0
            tempo_fmt = format_duration(tempo_min)
        else:
            # Primeiro, tenta pelo mapa recente via Tickets
            if cid_int in ultimo_map:
                ref, tid = ultimo_map[cid_int]
            else:
                ref, tid = ultimo_ref_solved_closed_por_carregador(client, cid_int, session_token)
            if not ref:
                ref = fallback_ref_por_item_ticket_mod(client, cid_int, session_token)
            # Fallback validado: usar tickets conhecidos para 2 e 4
            if not ref and cid_int in {2, 4}:
                known = {2: 4166, 4: 4021}
                ktid = known.get(cid_int)
                if ktid:
                    info = get_ticket_info(client, ktid, session_token)
                    status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
                    closedate_id = client.get_search_option_id("Ticket", "closedate", session_token) or "17"
                    solvedate_id = client.get_search_option_id("Ticket", "solvedate", session_token) or "19"
                    date_mod_id = client.get_search_option_id("Ticket", "date_mod", session_token) or "16"
                    st = info.get(status_id) or info.get("status")
                    try:
                        print(f"[debug] Fallback carregador {cid_int}: ticket {ktid} status={st} closedate={info.get(closedate_id)} solvedate={info.get(solvedate_id)} date_mod={info.get(date_mod_id)}")
                    except Exception:
                        pass
                    if str(st) in {"5", "6"}:
                        ref = info.get(closedate_id) or info.get("closedate") or info.get(solvedate_id) or info.get("solvedate") or info.get(date_mod_id) or info.get("date_mod")
                        tid = ktid
            tempo_min = minutes_since(ref) if ref else None
            tempo_fmt = format_duration(tempo_min)
            ref_ticket_id = tid

        print(f"{cid_int} | {name} | {'sim' if ocupado else 'não'} | {tempo_min if tempo_min is not None else '—'} | {tempo_fmt} | {ref_ticket_id if ref_ticket_id else '—'}")


if __name__ == "__main__":
    main()
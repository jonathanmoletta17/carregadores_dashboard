from datetime import datetime
from typing import List, Dict, Any, Optional

from backend.utils.glpi_client import GLPIClient, GLPIQuery, GLPICriterion


def busca_ultimos_tickets_por_carregador(carregador_id: int, session_token: str) -> List[Dict[str, Any]]:
    """Busca tickets resolvidos/fechados e filtra por vínculo Item_Ticket ao carregador.
    Evita meta-critério para contornar diferenças de versões do GLPI.
    """
    client = GLPIClient()
    status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
    ticket_id_id = client.get_search_option_id("Ticket", "id", session_token) or "2"
    name_id = client.get_search_option_id("Ticket", "name", session_token) or "1"
    date_id = client.get_search_option_id("Ticket", "date", session_token) or "15"
    date_mod_id = client.get_search_option_id("Ticket", "date_mod", session_token) or "16"
    closedate_id = client.get_search_option_id("Ticket", "closedate", session_token) or "17"
    solvedate_id = client.get_search_option_id("Ticket", "solvedate", session_token) or "18"

    # Status-alvo: solved/closed/waiting/planned (ajustável)
    status_targets = ["solved", "closed", "waiting", "planned"]
    criteria: List[GLPICriterion] = []
    for i, st in enumerate(status_targets):
        criteria.append(GLPICriterion(field=status_id, operator="equals", value=st, link=("OR" if i > 0 else None)))
    forcedisplay = [
        ticket_id_id, name_id, status_id, date_id, date_mod_id, closedate_id, solvedate_id,
        "id", "name", "status", "date", "date_mod", "closedate", "solvedate",
    ]
    q = GLPIQuery(resource="Ticket", criteria=criteria, forcedisplay=forcedisplay, limit=300)
    res = client.search(q, session_token)
    rows: List[Dict[str, Any]] = []
    if isinstance(res, dict) and isinstance(res.get("data"), list):
        rows = [r for r in res.get("data") if isinstance(r, dict)]
    elif isinstance(res, list):
        rows = [r for r in res if isinstance(r, dict)]
    # filtrar por vínculo Item_Ticket
    out: List[Dict[str, Any]] = []
    for r in rows:
        tid = r.get("id") or r.get(ticket_id_id)
        if not tid:
            continue
        links = client.list_item_tickets_for_ticket(tid, session_token)
        for l in links:
            try:
                if str(l.get("itemtype")) == client.itemtype_carregador and int(str(l.get("items_id"))) == int(carregador_id):
                    out.append(r)
                    break
            except Exception:
                continue
    return out


def _pick_date(row: Dict[str, Any]) -> Optional[str]:
    # Preferir closedate; se ausente, solvedate; depois date_mod; por fim date
    return row.get("closedate") or row.get("solvedate") or row.get("date_mod") or row.get("date")


def _parse_dt(s: Optional[str]) -> Optional[datetime]:
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(s, fmt)
        except Exception:
            continue
    return None


def ultimo_ticket_fechado_ou_solucionado(carregador_id: int) -> Optional[Dict[str, Any]]:
    client = GLPIClient()
    sess = client.init_session(get_full_session=True)
    token = sess.get("session_token")
    if not token:
        return None
    rows = busca_ultimos_tickets_por_carregador(carregador_id, token)
    # Ordenar pela melhor data disponível
    def sort_key(r: Dict[str, Any]):
        dt = _parse_dt(_pick_date(r))
        # usar epoch minimo quando None
        return dt or datetime(1970, 1, 1)
    rows_sorted = sorted(rows, key=sort_key, reverse=True)
    return rows_sorted[0] if rows_sorted else None


def minutos_desde_ref(dt_str: Optional[str]) -> Optional[int]:
    dt = _parse_dt(dt_str)
    if not dt:
        return None
    now = datetime.now()
    return max(0, int((now - dt).total_seconds() // 60))


def main():
    for cid in (2, 4):
        row = ultimo_ticket_fechado_ou_solucionado(cid)
        if not row:
            print(f"Carregador {cid}: sem histórico fechado/solucionado")
            continue
        ref_date = _pick_date(row)
        mins = minutos_desde_ref(ref_date)
        print(
            f"Carregador {cid}: último ticket #{row.get('id')} status={row.get('status')} ref={ref_date} mins_desde_ref={mins}"
        )


if __name__ == "__main__":
    main()
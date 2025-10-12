import os
import time
import requests
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple

from backend.schemas import (
    CarregadorItem,
    CarregadorListaResponse,
    CarregadorTicket,
    CarregadorRankingItem,
)
from backend.utils.glpi_client import GLPIClient

logger = logging.getLogger(__name__)

# Nova regra de ocupação: tickets ativos (parametrizável via env GLPI_OCCUPIED_STATUS)
def _occupied_status_from_env() -> set:
    raw = os.environ.get("GLPI_OCCUPIED_STATUS", "2,3,4")
    out = set()
    for p in raw.split(","):
        p = p.strip()
        if p.isdigit():
            try:
                out.add(int(p))
            except Exception:
                pass
    return out or {2, 3, 4}

OCCUPIED_STATUS = _occupied_status_from_env()

def _parse_dt(dt_str: Optional[str]) -> Optional[datetime]:
    if not dt_str:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(dt_str, fmt)
        except ValueError:
            continue
    return None

def _find_last_ref_for_carregador(client: GLPIClient, token: str, carregador_id: int) -> Tuple[Optional[str], Optional[int]]:
    """Retorna (ref_date, ticket_id) do último ticket fechado/solucionado vinculado ao carregador.
    Usa Item_Ticket para localizar vínculos e lê o Ticket para obter closedate/solvedate/date_mod.
    """
    try:
        qlinks = client.build_item_ticket_por_carregador_query(carregador_id, token)
        rows = _safe_search_rows(client, qlinks, token)
        candidates: List[Tuple[Optional[str], Optional[int]]] = []
        # chaves possíveis nas linhas
        tickets_id_key = client.get_search_option_id("Item_Ticket", "tickets_id", token) or "3"
        date_mod_key = client.get_search_option_id("Item_Ticket", "date_mod", token) or "16"
        date_creation_key = client.get_search_option_id("Item_Ticket", "date_creation", token) or "15"
        for lk in rows:
            tid_val = lk.get("tickets_id") or lk.get(tickets_id_key)
            if tid_val is None:
                continue
            try:
                tid = int(tid_val)
            except (ValueError, TypeError):
                continue
            try:
                url = f"{client.base_url.rstrip('/')}/Ticket/{tid}"
                r = requests.get(url, headers=client._headers(token), timeout=client.timeout)
                r.raise_for_status()
                t = r.json() or {}
                st_raw = t.get("status")
                try:
                    st = int(st_raw) if st_raw is not None else None
                except (ValueError, TypeError):
                    st = None
                # considerar fechados(6) e solucionados(5)
                if st not in (5, 6):
                    continue
                ref = (
                    t.get("closedate")
                    or t.get("solvedate")
                    or lk.get("date_mod")
                    or lk.get(date_mod_key)
                    or lk.get("date_creation")
                    or lk.get(date_creation_key)
                    or t.get("date_mod")
                    or t.get("date")
                )
                candidates.append((ref, tid))
            except requests.exceptions.RequestException as e:
                logger.warning("Failed to fetch Ticket %s: %s", tid, e)
                continue
        # escolher o mais recente
        best_ref: Optional[str] = None
        best_tid: Optional[int] = None
        best_dt: Optional[datetime] = None
        for ref, tid in candidates:
            dt = _parse_dt(ref)
            if not dt:
                continue
            if not best_dt or dt > best_dt:
                best_dt = dt
                best_ref = ref
                best_tid = tid
        return best_ref, best_tid
    except Exception:
        logger.exception("_find_last_ref_for_carregador failed for carregador_id=%s", carregador_id)
        return None, None


def _start_session() -> Dict[str, Any]:
    client = GLPIClient()
    try:
        session = client.init_session(get_full_session=True)
    except Exception:
        logger.exception("Failed to initialize GLPI session")
        return {"client": client, "token": None}
    # Opcional: forçar entidade ativa via env
    force_entity = os.environ.get("FORCE_ENTITY_ID")
    if client.change_entity_enabled and force_entity:
        try:
            # Invoca changeActiveEntities se necessário
            url = f"{client.base_url.rstrip('/')}/changeActiveEntities"
            token = session.get("session_token") if isinstance(session, dict) else None
            # Conforme contrato da API, usar GET com params para alterar a entidade ativa
            params = {"entities_id": int(force_entity), "session_write": "true"}
            r = requests.get(url, headers=client._headers(token), params=params, timeout=client.timeout)
            r.raise_for_status()
        except requests.exceptions.RequestException:
            logger.warning("Failed to change active entity to %s", force_entity)
    token = session.get("session_token") if isinstance(session, dict) else None
    return {"client": client, "token": token}


def _get_active_entity_ids(client: GLPIClient, token: Optional[str]) -> List[int]:
    """Obtém IDs de entidades ativas da sessão atual.
    Retorna lista vazia se não disponível ou em caso de erro.
    """
    if not token:
        return []
    try:
        url = f"{client.base_url.rstrip('/')}/getActiveEntities"
        r = requests.get(url, headers=client._headers(token), timeout=client.timeout)
        if r.status_code != 200:
            return []
        js = r.json() or {}
        ae = js.get("active_entity")
        # Formatos possíveis:
        # - dict: {"id": 28, "active_entities": [{"id": 28}, ...]}
        # - lista: [28, ...]
        # - número/string: 28
        out: List[int] = []
        if isinstance(ae, dict):
            # id único
            entity_id_raw = ae.get("id")
            if entity_id_raw is not None:
                try:
                    out.append(int(entity_id_raw))
                except (ValueError, TypeError):
                    pass
            # lista de entidades ativas
            ents = ae.get("active_entities")
            if isinstance(ents, list):
                for e in ents:
                    entity_id_raw2 = e.get("id")
                    if entity_id_raw2 is not None:
                        try:
                            out.append(int(entity_id_raw2))
                        except (ValueError, TypeError):
                            pass
            return out
        elif isinstance(ae, list):
            for v in ae:
                try:
                    out.append(int(v))
                except (ValueError, TypeError):
                    pass
            return out
        else:
            try:
                return [int(ae)]
            except (ValueError, TypeError):
                return []
    except requests.exceptions.RequestException:
        logger.warning("Failed to get active entities")
        return []


def _get_my_entity_ids(client: GLPIClient, token: Optional[str]) -> List[int]:
    """Obtém IDs das entidades acessíveis ao usuário (getMyEntities)."""
    if not token:
        return []
    try:
        url = f"{client.base_url.rstrip('/')}/getMyEntities"
        r = requests.get(url, headers=client._headers(token), timeout=client.timeout)
        if r.status_code != 200:
            return []
        js = r.json() or {}
        out: List[int] = []
        if isinstance(js, list):
            for e in js:
                eid_raw = e.get("id")
                if eid_raw is not None:
                    try:
                        eid = int(eid_raw)
                        out.append(eid)
                    except (ValueError, TypeError):
                        pass
        elif isinstance(js, dict):
            ents = js.get("myentities") or js.get("entities") or []
            if isinstance(ents, list):
                for e in ents:
                    eid_raw2 = e.get("id")
                    if eid_raw2 is not None:
                        try:
                            out.append(int(eid_raw2))
                        except (ValueError, TypeError):
                            pass
        return out
    except requests.exceptions.RequestException:
        logger.warning("Failed to get my entities")
        return []


def _safe_search_rows(client: GLPIClient, query: Any, token: Optional[str]) -> List[Dict[str, Any]]:
    """Executa busca no GLPI e normaliza resposta para lista de dicts.
    Em caso de erro (HTTP 4xx/5xx ou exceções), retorna lista vazia.
    """
    if not token:
        return []
    try:
        res = client.search(query, token)
    except Exception:
        logger.exception("GLPI search failed")
        return []
    rows: List[Dict[str, Any]] = []
    if isinstance(res, dict) and isinstance(res.get("data"), list):
        rows = [r for r in res.get("data") if isinstance(r, dict)]
    elif isinstance(res, list):
        rows = [r for r in res if isinstance(r, dict)]
    return rows


def _get_location_label(client: GLPIClient, token: str, locations_id: Optional[int]) -> Optional[str]:
    if not locations_id:
        return None
    try:
        url = f"{client.base_url.rstrip('/')}/Location/{locations_id}"
        r = requests.get(url, headers=client._headers(token), timeout=client.timeout)
        if r.status_code == 200:
            js = r.json()
            return js.get("name") or js.get("completename")
    except requests.exceptions.RequestException:
        logger.warning("Failed to fetch location label for id=%s", locations_id)
    return None


def get_carregadores() -> CarregadorListaResponse:
    """Lista carregadores com ocupação derivada exclusivamente de Item_Ticket."""
    s = _start_session()
    client: GLPIClient = s["client"]
    token: Optional[str] = s.get("token")

    if not token:
        return CarregadorListaResponse(itens=[], qtd_vinculos=0, tempo_consulta_ms=0, p95_ms=None)

    start = time.time()
    per_item_durations: List[float] = []
    total_links = 0

    # Lista todos os carregadores diretamente (GET itemtype), evitando ambiguidades do /search
    raw = client.get_all_items(client.itemtype_carregador, range_param="0-499", only_id=False, session_token=token)
    carregadores_rows: List[Dict[str, Any]] = []
    if isinstance(raw, dict) and isinstance(raw.get("data"), list):
        carregadores_rows = [r for r in raw.get("data") if isinstance(r, dict)]
    elif isinstance(raw, list):
        carregadores_rows = [r for r in raw if isinstance(r, dict)]

    # Filtrar pela(s) entidade(s) ativa(s), se disponível(s)
    active_entity_ids = set(_get_active_entity_ids(client, token))
    if active_entity_ids:
        filtered_rows: List[Dict[str, Any]] = []
        for r in carregadores_rows:
            raw_ent = r.get("entities_id")
            try:
                ent_id = int(raw_ent) if raw_ent is not None else None
            except (ValueError, TypeError):
                ent_id = None
            if ent_id is None or ent_id in active_entity_ids:
                filtered_rows.append(r)
        carregadores_rows = filtered_rows

    # Filtrar itens inválidos (templates/deletados), mantendo simplicidade
    def _row_is_valid(it: Dict[str, Any]) -> bool:
        try:
            is_deleted = it.get("is_deleted")
            is_template = it.get("is_template")
            if str(is_deleted).strip() in {"1", "true", "True"}:
                return False
            if str(is_template).strip() in {"1", "true", "True"}:
                return False
        except Exception:
            pass
        return True

    carregadores_rows = [r for r in carregadores_rows if _row_is_valid(r)]

    # Fallback simples de entidade: se não houver itens, tenta outras entidades acessíveis
    if not carregadores_rows:
        force_entity_env = os.environ.get("FORCE_ENTITY_ID")
        try:
            preferred = int(force_entity_env) if force_entity_env and force_entity_env.isdigit() else None
        except Exception:
            preferred = None
        my_ents = _get_my_entity_ids(client, token)
        # Define ordem: se 1 está preferida, tenta 24; se 24 preferida, tenta 1; caso contrário, tenta todas exceto a preferida
        fallback_order: List[int] = []
        if preferred == 1 and 24 in my_ents:
            fallback_order = [24]
        elif preferred == 24 and 1 in my_ents:
            fallback_order = [1]
        else:
            fallback_order = [e for e in my_ents if e != preferred]
        for eid in fallback_order:
            try:
                url = f"{client.base_url.rstrip('/')}/changeActiveEntities"
                params = {"entities_id": int(eid), "session_write": "true"}
                r2 = requests.get(url, headers=client._headers(token), params=params, timeout=client.timeout)
                if r2.status_code == 200:
                    # Recarrega lista com nova entidade ativa
                    raw2 = client.get_all_items(client.itemtype_carregador, range_param="0-499", only_id=False, session_token=token)
                    tmp_rows: List[Dict[str, Any]] = []
                    if isinstance(raw2, dict) and isinstance(raw2.get("data"), list):
                        tmp_rows = [r for r in raw2.get("data") if isinstance(r, dict)]
                    elif isinstance(raw2, list):
                        tmp_rows = [r for r in raw2 if isinstance(r, dict)]
                    tmp_rows = [r for r in tmp_rows if _row_is_valid(r)]
                    if tmp_rows:
                        carregadores_rows = tmp_rows
                        break
            except requests.exceptions.RequestException:
                logger.warning("Failed to change active entity during fallback to %s", eid)

    # Opcional: permitir whitelist explícita por IDs (ALLOWED_CARREGADORES_IDS="1,2,3")
    allowed_ids_env = os.environ.get("ALLOWED_CARREGADORES_IDS")
    if allowed_ids_env:
        try:
            allowed_set = {
                int(x.strip())
                for x in allowed_ids_env.split(",")
                if x.strip().isdigit()
            }
        except Exception:
            allowed_set = set()
        if allowed_set:
            carregadores_rows = [r for r in carregadores_rows if str(r.get("id")).isdigit() and int(str(r.get("id"))) in allowed_set]

    itens: List[CarregadorItem] = []

    for row in carregadores_rows:
        t0 = time.time()
        cid_raw = row.get("id")
        try:
            cid = int(cid_raw) if cid_raw is not None else None
        except (ValueError, TypeError):
            cid = None
        if cid is None:
            continue
        nome = row.get("name") or f"Carregador {cid}"
        locations_id = row.get("locations_id")
        loc_id_int: Optional[int] = None
        try:
            if locations_id is not None:
                loc_id_int = int(locations_id)
        except (ValueError, TypeError):
            loc_id_int = None
        location_label = _get_location_label(client, token, loc_id_int) if loc_id_int else None

        # Vínculos do carregador
        qlinks = client.build_item_ticket_por_carregador_query(cid, token)
        links_list = _safe_search_rows(client, qlinks, token)
        # Mapear chaves numéricas reais de Item_Ticket
        tickets_id_key = client.get_search_option_id("Item_Ticket", "tickets_id", token) or "3"
        date_mod_key = client.get_search_option_id("Item_Ticket", "date_mod", token) or "16"
        date_creation_key = client.get_search_option_id("Item_Ticket", "date_creation", token) or "15"
        total_links += len(links_list)

        # Tickets ativos por meta (filtra status ∈ OCCUPIED_STATUS)
        qt = client.build_tickets_ativos_meta_por_carregador_query(cid, token)
        ativo_tickets: List[CarregadorTicket] = []
        tickets_rows: List[Dict[str, Any]] = _safe_search_rows(client, qt, token)
        if tickets_rows:
            for t in tickets_rows:
                try:
                    tid_raw2 = t.get("id")
                    status_raw2 = t.get("status")
                    if tid_raw2 is None or status_raw2 is None:
                        continue
                    ativo_tickets.append(
                        CarregadorTicket(
                            id=int(tid_raw2),
                            status=int(status_raw2),
                            name=t.get("name"),
                            # Priorizar data de modificação do Ticket
                            date=t.get("date_mod") or t.get("date"),
                            time_spent=int(t.get("actiontime")) if t.get("actiontime") is not None else None,
                        )
                    )
                except (ValueError, TypeError):
                    continue
        # Fallback: se meta não retornar, buscar por vínculos Item_Ticket e validar status
        if not ativo_tickets and links_list:
            for lk in links_list:
                tid_val3 = lk.get("tickets_id") or lk.get(tickets_id_key)
                if tid_val3 is None:
                    continue
                try:
                    tid3 = int(tid_val3)
                except (ValueError, TypeError):
                    continue
                try:
                    url = f"{client.base_url.rstrip('/')}/Ticket/{tid3}"
                    r = requests.get(url, headers=client._headers(token), timeout=client.timeout)
                    if r.status_code != 200:
                        continue
                    t = r.json() or {}
                    st_raw3 = t.get("status")
                    try:
                        st3 = int(st_raw3) if st_raw3 is not None else None
                    except (ValueError, TypeError):
                        st3 = None
                    if st3 is not None and st3 in OCCUPIED_STATUS:
                        since = (
                            lk.get("date_mod")
                            or lk.get(date_mod_key)
                            or lk.get("date_creation")
                            or lk.get(date_creation_key)
                            or t.get("date")
                        )
                        ativo_tickets.append(
                            CarregadorTicket(
                                id=tid3,
                                status=st3,
                                name=t.get("name"),
                                date=since,
                                time_spent=None,
                            )
                        )
                except requests.exceptions.RequestException as e:
                    logger.warning("Failed to fetch Ticket %s: %s", tid3, e)
                    continue

        # Reutiliza a lógica consolidada de tickets para obter datas de atribuição reais
        tickets_do_carregador = get_carregador_tickets(cid)
        ocupado = len(tickets_do_carregador) > 0
        desde: Optional[str] = None
        ticket_id: Optional[int] = None
        tempo_disponivel_min: Optional[int] = None
        # Exposição de referência para disponíveis
        ref_exposed_date: Optional[str] = None
        ref_exposed_id: Optional[int] = None
        # Política de capacidade padrão quando não há actiontime explícito
        try:
            DEFAULT_MAX_OCCUPANCY_MINUTES = int(os.environ.get("DEFAULT_MAX_OCCUPANCY_MINUTES", "120"))
        except (ValueError, TypeError):
            DEFAULT_MAX_OCCUPANCY_MINUTES = 120
        if ocupado:
            # Política: mostrar o mais antigo baseado na data de atribuição do Item_Ticket
            com_data = [t for t in tickets_do_carregador if t.date]
            if com_data:
                com_data_sorted = sorted(com_data, key=lambda x: x.date)
                desde = com_data_sorted[0].date
                ticket_id = com_data_sorted[0].id
                # Calcular tempo disponível (restante) com base em actiontime quando disponível
                try:
                    actiontime_sec = com_data_sorted[0].time_spent or 0
                    # actiontime em GLPI costuma ser em segundos
                    target_minutes = int(actiontime_sec // 60) if actiontime_sec > 0 else DEFAULT_MAX_OCCUPANCY_MINUTES
                    # diferença entre agora e 'desde' em minutos
                    now = datetime.now()
                    dt_desde = _parse_dt(desde)
                    if dt_desde is None:
                        tempo_disponivel_min = None
                    else:
                        elapsed_min = max(0, int((now - dt_desde).total_seconds() // 60))
                        tempo_disponivel_min = max(0, target_minutes - elapsed_min)
                except Exception:
                    tempo_disponivel_min = None
        else:
            # Carregador livre: calcular desde a última referência de ticket fechado/solucionado
            ref_date, ref_ticket = _find_last_ref_for_carregador(client, token, cid)
            if ref_date:
                try:
                    now = datetime.now()
                    dt_ref = _parse_dt(ref_date)
                    tempo_disponivel_min = max(0, int((now - dt_ref).total_seconds() // 60)) if dt_ref else DEFAULT_MAX_OCCUPANCY_MINUTES
                except Exception:
                    tempo_disponivel_min = DEFAULT_MAX_OCCUPANCY_MINUTES
            else:
                tempo_disponivel_min = DEFAULT_MAX_OCCUPANCY_MINUTES
            # também expor referência
            desde = None
            ticket_id = None
            ref_exposed_date = ref_date
            ref_exposed_id = ref_ticket

        itens.append(
            CarregadorItem(
                id=cid,
                nome=nome,
                location=location_label,
                ocupado=ocupado,
                desde=desde,
                ticket_id=ticket_id,
                ref_date=(ref_exposed_date if not ocupado else None),
                ref_ticket_id=(ref_exposed_id if not ocupado else None),
                tempo_disponivel_min=tempo_disponivel_min,
            )
        )
        per_item_durations.append(time.time() - t0)

    total_ms = int((time.time() - start) * 1000)
    # p95 simples
    p95_ms = None
    if per_item_durations:
        arr = sorted(per_item_durations)
        idx = int(0.95 * (len(arr) - 1))
        p95_ms = int(arr[idx] * 1000)

    return CarregadorListaResponse(
        itens=itens,
        qtd_vinculos=total_links,
        tempo_consulta_ms=total_ms,
        p95_ms=p95_ms,
    )


def get_carregador_tickets(carregador_id: int) -> List[CarregadorTicket]:
    """Retorna tickets ativos vinculados ao carregador via Item_Ticket.
    Usa busca meta; se vazia, aplica fallback consultando os vínculos e lendo cada Ticket.
    """
    s = _start_session()
    client: GLPIClient = s["client"]
    token: Optional[str] = s.get("token")
    if not token:
        return []

    # Mapa de datas de atribuição por ticket (via Item_Ticket)
    # Construir since_map usando sub-recurso Ticket/{id}/Item_Ticket para cada Ticket ativo
    since_map: Dict[int, str] = {}

    q = client.build_tickets_ativos_meta_por_carregador_query(carregador_id, token)
    rows: List[Dict[str, Any]] = _safe_search_rows(client, q, token)
    out: List[CarregadorTicket] = []
    if rows:
        # Pré-carregar datas de vínculo por ticket
        try:
            for t in rows:
                try:
                    tid = int(str(t.get("id")))
                except Exception:
                    continue
                it_links = client.list_item_tickets_for_ticket(tid, token)
                for l in it_links:
                    try:
                        if str(l.get("itemtype")) == client.itemtype_carregador and int(str(l.get("items_id"))) == carregador_id:
                            # Ler detalhes do Item_Ticket para obter datas reais
                            lk_id = l.get("id") or l.get(client.get_search_option_id("Item_Ticket", "id", token) or "1")
                            det = client.search_item_ticket_dates_by_id(lk_id, token) if lk_id is not None else {}
                            dm = det.get("date_mod") or det.get(client.get_search_option_id("Item_Ticket", "date_mod", token) or "16")
                            dc = det.get("date_creation") or det.get(client.get_search_option_id("Item_Ticket", "date_creation", token) or "15")
                            if dm or dc:
                                since_map[tid] = dm or dc
                    except Exception:
                        pass
        except Exception:
            pass
        for t in rows or []:
            try:
                tid = int(t.get("id"))
                out.append(
                    CarregadorTicket(
                        id=tid,
                        status=int(t.get("status")),
                        name=t.get("name"),
                        # Usar data de atribuição do Item_Ticket; se indisponível, usar Ticket.date_mod
                        date=since_map.get(tid) or t.get("date_mod"),
                        time_spent=int(t.get("actiontime")) if t.get("actiontime") is not None else None,
                    )
                )
            except Exception:
                pass
        return out
    # Fallback via vínculos
    links_q = client.build_item_ticket_por_carregador_query(carregador_id, token)
    links = _safe_search_rows(client, links_q, token)
    tickets_id_key = client.get_search_option_id("Item_Ticket", "tickets_id", token) or "3"
    date_mod_key = client.get_search_option_id("Item_Ticket", "date_mod", token) or "16"
    date_creation_key = client.get_search_option_id("Item_Ticket", "date_creation", token) or "15"
    for lk in links or []:
        tid_val = lk.get("tickets_id") or lk.get(tickets_id_key)
        if tid_val is None:
            continue
        try:
            tid = int(tid_val)
        except (ValueError, TypeError):
            continue
        try:
            url = f"{client.base_url.rstrip('/')}/Ticket/{tid}"
            r = requests.get(url, headers=client._headers(token), timeout=client.timeout)
            if r.status_code != 200:
                continue
            t = r.json() or {}
            st_raw = t.get("status")
            try:
                st = int(st_raw) if st_raw is not None else None
            except (ValueError, TypeError):
                st = None
            if st is not None and st in OCCUPIED_STATUS:
                # Preferir datas do vínculo Item_Ticket; se indisponível, usar Ticket.date_mod
                since = (
                    lk.get("date_mod")
                    or lk.get(date_mod_key)
                    or lk.get("date_creation")
                    or lk.get(date_creation_key)
                    or t.get("date_mod")
                )
                out.append(
                    CarregadorTicket(
                        id=tid,
                        status=st,
                        name=t.get("name"),
                        date=since,
                        time_spent=None,
                    )
                )
        except requests.exceptions.RequestException:
            continue
    return out


def get_carregadores_ranking(
    inicio: Optional[str] = None,
    fim: Optional[str] = None,
    date_field_name: str = "date_creation",
) -> List[CarregadorRankingItem]:
    """Retorna ranking de carregadores pelo total de vínculos (Item_Ticket) no período.
    Filtra por `Item_Ticket.<date_field_name>` (ex.: `date_creation` ou `date_mod`).
    """
    s = _start_session()
    client: GLPIClient = s["client"]
    token: Optional[str] = s.get("token")

    if not token:
        return []

    # Se período não informado, usar últimos 30 dias
    if not inicio or not fim:
        from datetime import datetime, timedelta
        fim = datetime.now().strftime("%Y-%m-%d")
        inicio = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    # Lista carregadores e filtra por entidades ativas e validade
    raw = client.get_all_items(client.itemtype_carregador, range_param="0-499", only_id=False, session_token=token)
    carregadores_rows: List[Dict[str, Any]] = []
    if isinstance(raw, dict) and isinstance(raw.get("data"), list):
        carregadores_rows = [r for r in raw.get("data") if isinstance(r, dict)]
    elif isinstance(raw, list):
        carregadores_rows = [r for r in raw if isinstance(r, dict)]

    active_entity_ids = set(_get_active_entity_ids(client, token))
    if active_entity_ids:
        tmp: List[Dict[str, Any]] = []
        for r in carregadores_rows:
            try:
                ent_id = int(str(r.get("entities_id"))) if r.get("entities_id") is not None else None
            except Exception:
                ent_id = None
            if ent_id is None or ent_id in active_entity_ids:
                tmp.append(r)
        carregadores_rows = tmp

    def _row_is_valid(it: Dict[str, Any]) -> bool:
        try:
            is_deleted = it.get("is_deleted")
            is_template = it.get("is_template")
            if str(is_deleted).strip() in {"1", "true", "True"}:
                return False
            if str(is_template).strip() in {"1", "true", "True"}:
                return False
        except Exception:
            pass
        return True

    carregadores_rows = [r for r in carregadores_rows if _row_is_valid(r)]

    # Construir mapa id->nome dos carregadores válidos
    nome_por_id: Dict[int, str] = {}
    for row in carregadores_rows:
        try:
            cid = int(str(row.get("id")))
            nome_por_id[cid] = str(row.get("name") or f"Carregador {cid}")
        except Exception:
            continue

    counts: Dict[int, int] = {}
    # Priorizar campos de data do Ticket (ex.: 'closedate', 'solvedate') para evitar consultas inválidas em Item_Ticket
    ticket_date_fields = {"closedate", "solvedate"}
    if str(date_field_name).lower() in ticket_date_fields:
        # Contar via Tickets do período + sub-recurso Item_Ticket
        q_t = client.build_tickets_por_periodo_meta_carregador_query(inicio, fim, token, date_field_name)
        ticket_rows = _safe_search_rows(client, q_t, token)
        ticket_id_key = client.get_search_option_id("Ticket", "id", token) or "id"
        for tr in ticket_rows:
            try:
                tid = tr.get(ticket_id_key) or tr.get("id")
                tid = int(str(tid)) if tid is not None else None
            except Exception:
                tid = None
            if not tid:
                continue
            links = client.list_item_tickets_for_ticket(tid, token) or []
            for lk in links:
                try:
                    if str(lk.get("itemtype")) != client.itemtype_carregador:
                        continue
                    rid = lk.get("items_id")
                    if rid is None:
                        continue
                    cid = int(str(rid))
                    counts[cid] = counts.get(cid, 0) + 1
                except Exception:
                    continue
    else:
        # Buscar vínculos Item_Ticket no período e agregar por items_id
        q_rank = client.build_item_ticket_ranking_query(inicio, fim, token, date_field_name=date_field_name)
        rows = _safe_search_rows(client, q_rank, token)
        items_id_key = client.get_search_option_id("Item_Ticket", "items_id", token) or "items_id"
        for r in rows:
            try:
                rid = r.get(items_id_key) or r.get("items_id")
                if rid is None:
                    continue
                cid = int(str(rid))
                counts[cid] = counts.get(cid, 0) + 1
            except Exception:
                continue

        # Fallback: se agregação global não retornou nada, contar por carregador individualmente
        if not counts and carregadores_rows:
            for row in carregadores_rows:
                try:
                    cid = int(str(row.get("id")))
                except Exception:
                    continue
                qlinks = client.build_item_ticket_por_carregador_period_query(cid, inicio, fim, token, date_field_name=date_field_name)
                links = _safe_search_rows(client, qlinks, token)
                total = len(links)
                if total > 0:
                    counts[cid] = total

        # Fallback 2: se ainda vazio, contar via Tickets do período + sub-recurso Item_Ticket
        if not counts:
            q_t = client.build_tickets_por_periodo_meta_carregador_query(inicio, fim, token, date_field_name)
            ticket_rows = _safe_search_rows(client, q_t, token)
            ticket_id_key = client.get_search_option_id("Ticket", "id", token) or "id"
            for tr in ticket_rows:
                try:
                    tid = tr.get(ticket_id_key) or tr.get("id")
                    tid = int(str(tid)) if tid is not None else None
                except Exception:
                    tid = None
                if not tid:
                    continue
                links = client.list_item_tickets_for_ticket(tid, token) or []
                for lk in links:
                    try:
                        if str(lk.get("itemtype")) != client.itemtype_carregador:
                            continue
                        rid = lk.get("items_id")
                        if rid is None:
                            continue
                        cid = int(str(rid))
                        counts[cid] = counts.get(cid, 0) + 1
                    except Exception:
                        continue

    ranking: List[CarregadorRankingItem] = []
    for cid, total in counts.items():
        nome = nome_por_id.get(cid, f"Carregador {cid}")
        ranking.append(CarregadorRankingItem(id=cid, nome=nome, tickets_atribuidos=total))

    # Ordenar por total desc e por nome asc como tie-breaker
    ranking.sort(key=lambda x: (-x.tickets_atribuidos, x.nome))
    return ranking

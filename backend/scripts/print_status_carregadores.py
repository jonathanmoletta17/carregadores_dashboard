import os
import sys
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from backend.utils.glpi_client import GLPIClient, GLPIQuery, GLPICriterion


def load_env() -> None:
    # Carrega env do backend/.env.local se existir
    env_path = Path("backend/.env.local")
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def parse_iso(dt: Optional[str]) -> Optional[datetime]:
    if not dt:
        return None
    try:
        # GLPI normalmente retorna sem timezone; tratamos como local e convertendo para UTC
        return datetime.fromisoformat(dt.replace("Z", "+00:00")).astimezone(timezone.utc)
    except Exception:
        return None


def get_location_name(client: GLPIClient, session_token: str, locations_id: Optional[int]) -> str:
    if not locations_id:
        return "-"
    url = f"{client.base_url.rstrip('/')}/Location/{locations_id}"
    try:
        import requests

        r = requests.get(url, headers=client._headers(session_token), timeout=client.timeout)
        r.raise_for_status()
        data = r.json() or {}
        return data.get("name") or data.get("completename") or str(locations_id)
    except Exception:
        return str(locations_id)


# Somente tickets com status "atribuído" contam como ocupação
OCCUPIED_STATUS = {2}  # assigned

# Mapeamento de teste opcional: "GLPI_TEST_CARREGADOR_TICKETS=1:4166,2:4021"
TEST_MAP: Dict[int, int] = {}
try:
    raw = os.environ.get("GLPI_TEST_CARREGADOR_TICKETS")
    if raw:
        for pair in raw.split(","):
            if ":" in pair:
                cid, tid = pair.split(":", 1)
                if cid.strip().isdigit() and tid.strip().isdigit():
                    TEST_MAP[int(cid.strip())] = int(tid.strip())
except Exception:
    TEST_MAP = {}

# Considerar ocupação assumida nos testes quando não for possível obter status
TEST_ASSUME_OCCUPIED = os.environ.get("GLPI_TEST_ASSUME_OCCUPIED", "0") == "1"
FORCE_ENTITY_ID = os.environ.get("GLPI_FORCE_ENTITY_ID")


def fetch_tickets_por_carregador(
    client: GLPIClient, session_token: str, carregador_id: int
) -> Dict[str, Any]:
    # Atalho de teste: se houver mapeamento manual, retorna busca direta por id
    if carregador_id in TEST_MAP:
        tid = TEST_MAP[carregador_id]
        print(f"  [debug] Usando mapeamento de teste: carregador {carregador_id} -> ticket {tid}")
        ticket_id_id = client.get_search_option_id("Ticket", "id", session_token) or "2"
        status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
        date_id = client.get_search_option_id("Ticket", "date", session_token) or "15"
        q = GLPIQuery(
            resource="Ticket",
            criteria=[GLPICriterion(field=ticket_id_id, operator="equals", value=str(tid))],
            forcedisplay=[ticket_id_id, status_id, date_id],
            limit=1,
        )
        res = client.search(q, session_token) or {"data": []}
        rows = res.get("data") or []
        if rows:
            row = rows[0]
            print(f"  [debug] Resultado do search por ticket {tid}: status={row.get(status_id)} date={row.get(date_id)}")
        else:
            print(f"  [debug] Nenhum dado retornado para ticket {tid} via search")
            if TEST_ASSUME_OCCUPIED:
                # Retorna linha sintética para fins de demonstração, com status 'atribuído'
                now_iso = datetime.now(timezone.utc).isoformat()
                synthetic = {
                    ticket_id_id: tid,
                    status_id: 2,
                    date_id: now_iso,
                }
                print(f"  [debug] Gerando linha sintética ocupada para ticket {tid} (teste)")
                return {"data": [synthetic], "totalcount": 1, "count": 1}
        return res
    # Primeiro tenta via campo custom no Ticket
    q = client.build_tickets_por_carregador_customfield_query(
        carregador_id=str(carregador_id), open_only=False, session_token=session_token
    )
    # Garantir datas presentes
    # 15: Ticket.date, 16: Ticket.closedate
    for col in ("15", "16"):
        if col not in q.forcedisplay:
            q.forcedisplay.append(col)
    res = client.search(q, session_token)
    if (res.get("totalcount") in (None, 0)) or not (res.get("data") or []):
        # Fallback: busca todos tickets abertos ligados a algum Carregador (meta)
        q_meta = client.build_tickets_abertos_meta_carregador_query(session_token=session_token)
        for col in ("15", "16"):
            if col not in q_meta.forcedisplay:
                q_meta.forcedisplay.append(col)
        res_meta = client.search(q_meta, session_token) or {}

        # Pré-carregar vínculos Item_Ticket para este carregador
        q_links = client.build_item_ticket_por_carregador_query(carregador_id, session_token=session_token)
        links = client.search(q_links, session_token) or {}
        link_tickets = set()
        for row in (links.get("data") or []):
            tid = row.get("3")  # Item_Ticket.tickets_id
            if tid:
                link_tickets.add(str(tid))

        # Filtra apenas tickets dos vínculos deste carregador
        filtered_rows = []
        for row in (res_meta.get("data") or []):
            tid = row.get("2")  # Ticket.id
            if tid and str(tid) in link_tickets:
                filtered_rows.append(row)

        res = {
            "totalcount": len(filtered_rows),
            "count": len(filtered_rows),
            "data": filtered_rows,
        }
    return res


def check_ticket_details(client: GLPIClient, session_token: str, ticket_ids: List[int]) -> None:
    print("\n[3] Diagnóstico de tickets específicos (campo custom e vínculos):")
    # Detectar IDs de campos
    itemtype_id = client.get_search_option_id("Item_Ticket", "itemtype", session_token) or "131"
    items_id_id = client.get_search_option_id("Item_Ticket", "items_id", session_token) or "13"
    tickets_id_id = client.get_search_option_id("Item_Ticket", "tickets_id", session_token) or "3"
    status_id = client.get_search_option_id("Ticket", "status", session_token) or "12"
    ticket_id_id = client.get_search_option_id("Ticket", "id", session_token) or "2"
    # Descobrir id do campo custom
    custom_id = "76668"
    servente_id = "76670"
    try:
        lso_ticket = client.list_search_options("Ticket", session_token)
        if isinstance(lso_ticket, dict):
            for k, v in lso_ticket.items():
                if (
                    isinstance(v, dict)
                    and v.get("table") == "glpi_plugin_fields_ticketcarregadors"
                    and v.get("field") == "plugin_genericobject_carregadors_id_carregadorfield"
                    and str(k).isdigit()
                ):
                    custom_id = str(k)
                    break
            for k, v in lso_ticket.items():
                if (
                    isinstance(v, dict)
                    and v.get("table") == "glpi_plugin_fields_ticketcarregadors"
                    and v.get("field") == "plugin_genericobject_serventes_id_serventefield"
                    and str(k).isdigit()
                ):
                    servente_id = str(k)
                    break
    except Exception:
        pass

    from backend.utils.glpi_client import GLPICriterion, GLPIQuery
    import requests

    for tid in ticket_ids:
        # GET Ticket/<id>
        try:
            url = f"{client.base_url.rstrip('/')}/Ticket/{tid}"
            r = requests.get(url, headers=client._headers(session_token), timeout=client.timeout)
            r.raise_for_status()
            t = r.json() or {}
            print(f"  Ticket {tid}: status={t.get('status')} name={t.get('name')} loc={t.get('locations_id')} cat={t.get('itilcategories_id')}")
        except Exception as e:
            print(f"  Ticket {tid}: erro ao obter detalhe: {e}")

        # Buscar valor do campo custom para este ticket
        try:
            q = GLPIQuery(
                resource="Ticket",
                criteria=[GLPICriterion(field=ticket_id_id, operator="equals", value=str(tid))],
                forcedisplay=[ticket_id_id, status_id, custom_id, servente_id,
                              client.get_search_option_id("Ticket", "name", session_token) or "1",
                              client.get_search_option_id("Ticket", "entities_id", session_token) or "4",
                              client.get_search_option_id("Ticket", "itilcategories_id", session_token) or "7"],
                limit=1,
            )
            res = client.search(q, session_token)
            val = None
            val_serv = None
            rows = res.get("data") or []
            if rows:
                print(f"    Linha search: {rows[0]}")
                val = rows[0].get(custom_id)
                val_serv = rows[0].get(servente_id)
            print(f"    Campo Carregador (id={custom_id}) = {val} | Campo Servente (id={servente_id}) = {val_serv}")
        except Exception as e:
            print(f"    Erro no campo custom: {e}")

        # Buscar vínculos Item_Ticket deste ticket para Carregador
        try:
            q_links = GLPIQuery(
                resource="Item_Ticket",
                criteria=[
                    GLPICriterion(field=itemtype_id, operator="equals", value=client.itemtype_carregador),
                    GLPICriterion(field=tickets_id_id, operator="equals", value=str(tid), link="AND"),
                ],
                forcedisplay=[items_id_id, tickets_id_id],
                limit=99,
            )
            links = client.search(q_links, session_token)
            linked = [(row.get(items_id_id), row.get(tickets_id_id)) for row in (links.get("data") or [])]
            print(f"    Vínculos Item_Ticket (Carregador): {linked}")
        except Exception as e:
            print(f"    Erro ao buscar vínculos: {e}")

        # Inspecionar respostas de formulário ligadas ao ticket
        try:
            itemtype_id = client.get_search_option_id("Item_Ticket", "itemtype", session_token) or "131"
            items_id_id = client.get_search_option_id("Item_Ticket", "items_id", session_token) or "13"
            tickets_id_id = client.get_search_option_id("Item_Ticket", "tickets_id", session_token) or "3"
            q_form = GLPIQuery(
                resource="Item_Ticket",
                criteria=[
                    GLPICriterion(field=itemtype_id, operator="equals", value="PluginFormcreatorFormAnswer"),
                    GLPICriterion(field=tickets_id_id, operator="equals", value=str(tid), link="AND"),
                ],
                forcedisplay=[items_id_id, tickets_id_id],
                limit=99,
            )
            links_form = client.search(q_form, session_token)
            form_ids = [row.get(items_id_id) for row in (links_form.get("data") or []) if row.get(items_id_id)]
            print(f"    Formcreator answers ligados: {form_ids}")
            import requests
            for fid in form_ids[:3]:
                url_fa = f"{client.base_url.rstrip('/')}/PluginFormcreatorFormAnswer/{fid}"
                rf = requests.get(url_fa, headers=client._headers(session_token), timeout=client.timeout)
                if rf.status_code == 200:
                    fa = rf.json()
                    # Tentar achar referência a Carregador dentro dos campos
                    # Muitos ambientes guardam respostas em 'answers' ou 'content'
                    keys = list(fa.keys())[:8]
                    print(f"      Detalhe FormAnswer {fid}: keys={keys}")
                    # Imprimir partes relevantes se existirem
                    for k in ("answers", "content", "form_answers", "fields"):
                        if isinstance(fa, dict) and k in fa:
                            snippet = str(fa[k])
                            print(f"        {k}: {snippet[:200]}")
                else:
                    print(f"      Falha ao obter FormAnswer {fid}: HTTP {rf.status_code}")
        except Exception as e:
            print(f"    Erro ao inspecionar Formcreator: {e}")

        # Tentativa: acessar via caminho /front/apirest.php/Ticket/<id> para ambientes que exigem 'front'
        try:
            import requests
            url_front = client.base_url.rstrip('/').replace('/apirest.php', '/front/apirest.php')
            url_ft = f"{url_front}/Ticket/{tid}"
            rf = requests.get(url_ft, headers=client._headers(session_token), timeout=client.timeout)
            if rf.status_code == 200:
                print(f"    Detalhe via front/apirest.php disponível para Ticket {tid}.")
                # mostrar chaves principais
                doc = rf.json()
                keys = list(doc.keys())[:10]
                print(f"      keys={keys}")
            else:
                print(f"    Caminho front/apirest.php retornou HTTP {rf.status_code} para Ticket {tid}")
        except Exception as e:
            print(f"    Erro ao acessar via front/apirest.php: {e}")

    # Amostra geral de Item_Ticket para inspecionar valores de itemtype
    try:
        print("\n[3.1] Amostra de Item_Ticket (itemtype, items_id, tickets_id):")
        itemtype_id = client.get_search_option_id("Item_Ticket", "itemtype", session_token) or "131"
        items_id_id = client.get_search_option_id("Item_Ticket", "items_id", session_token) or "13"
        tickets_id_id = client.get_search_option_id("Item_Ticket", "tickets_id", session_token) or "3"
        from backend.utils.glpi_client import GLPIQuery
        q = GLPIQuery(resource="Item_Ticket", criteria=[], forcedisplay=[itemtype_id, items_id_id, tickets_id_id], limit=20)
        res = client.search(q, session_token)
        for row in (res.get("data") or [])[:10]:
            print(f"    row: itemtype={row.get(itemtype_id)} items_id={row.get(items_id_id)} tickets_id={row.get(tickets_id_id)}")
    except Exception as e:
        print(f"  Aviso: não foi possível listar amostra de Item_Ticket ({e}).")


def format_minutes(delta: Optional[datetime]) -> str:
    if not delta:
        return "-"
    return delta


def humanize_duration(delta_seconds: Optional[float]) -> str:
    if delta_seconds is None or delta_seconds < 0:
        return "-"
    minutes = int(delta_seconds // 60)
    hours = minutes // 60
    mins = minutes % 60
    if hours:
        return f"{hours}h {mins}m"
    return f"{mins}m"


def diagnose_session_entities_and_profiles(client: GLPIClient, session_token: str) -> None:
    try:
        import requests
        print("[1.1] Entidades e perfis ativos...")
        url_my_entities = f"{client.base_url.rstrip('/')}/getMyEntities"
        url_active_entities = f"{client.base_url.rstrip('/')}/getActiveEntities"
        r1 = requests.get(url_my_entities, headers=client._headers(session_token), timeout=client.timeout)
        r2 = requests.get(url_active_entities, headers=client._headers(session_token), timeout=client.timeout)
        if r1.status_code == 200:
            ents = r1.json() or []
            print(f"  getMyEntities: {len(ents)} entidades")
            for e in (ents[:3] if isinstance(ents, list) else []):
                print(f"    - id={e.get('id')} name={e.get('name')} recursive={e.get('is_recursive')}")
        else:
            print(f"  getMyEntities: HTTP {r1.status_code}")
        if r2.status_code == 200:
            ae = r2.json() or {}
            print(f"  getActiveEntities: ids={ae.get('active_entity')} recursive={ae.get('is_recursive')}")
        else:
            print(f"  getActiveEntities: HTTP {r2.status_code}")
        # Perfis
        try:
            url_my_profiles = f"{client.base_url.rstrip('/')}/getMyProfiles"
            r3 = requests.get(url_my_profiles, headers=client._headers(session_token), timeout=client.timeout)
            if r3.status_code == 200:
                profs = r3.json() or []
                print(f"  getMyProfiles: {len(profs)} perfis")
                for p in (profs[:2] if isinstance(profs, list) else []):
                    print(f"    - id={p.get('id')} name={p.get('name')}")
            else:
                print(f"  getMyProfiles: HTTP {r3.status_code}")
        except Exception as e:
            print(f"  Aviso: getMyProfiles falhou ({e})")
    except Exception as e:
        print(f"  Aviso: diagnóstico de entidades/perfis falhou ({e}).")


def main():
    load_env()
    client = GLPIClient()

    # Iniciar sessão
    print("[1] Iniciando sessão...")
    sess = client.init_session(get_full_session=True)
    session_token = sess.get("session_token") or sess.get("session", {}).get("token")
    if not session_token:
        raise RuntimeError("Session-Token não retornado pelo GLPI")
    print("  OK")
    diagnose_session_entities_and_profiles(client, session_token)
    # Opcional: forçar entidade ativa para alinhar com os Carregadores
    try:
        import requests
        if FORCE_ENTITY_ID and FORCE_ENTITY_ID.isdigit():
            print(f"[1.2] Forçando entidade ativa para id={FORCE_ENTITY_ID} (recursive=true)...")
            url_change = f"{client.base_url.rstrip('/')}/changeActiveEntities"
            r = requests.post(
                url_change,
                headers=client._headers(session_token),
                json={"active_entity": int(FORCE_ENTITY_ID), "is_recursive": True},
                timeout=client.timeout,
            )
            print(f"  changeActiveEntities: HTTP {r.status_code}")
            # Revalidar estado
            url_active_entities = f"{client.base_url.rstrip('/')}/getActiveEntities"
            r2 = requests.get(url_active_entities, headers=client._headers(session_token), timeout=client.timeout)
            if r2.status_code == 200:
                ae = r2.json() or {}
                print(f"  getActiveEntities (após troca): ids={ae.get('active_entity')} recursive={ae.get('is_recursive')}")
    except Exception as e:
        print(f"  Aviso: não foi possível forçar entidade ativa ({e}).")

    # Listar carregadores
    print("[2] Listando carregadores...")
    carregadores = client.get_all_items(client.itemtype_carregador, range_param="0-999", only_id=False, session_token=session_token)
    print(f"  OK: {len(carregadores)} itens")
    diagnose_carregador_details(client, session_token, [c.get("id") for c in carregadores])

    # Diagnóstico: listar campos custom do Ticket relacionados a Carregador
    try:
        print("[2.1.1] Campos custom em Ticket (plugin fields relacionados)...")
        lso_ticket = client.list_search_options("Ticket", session_token)
        if isinstance(lso_ticket, dict):
            for k, v in lso_ticket.items():
                if isinstance(v, dict) and str(k).isdigit():
                    table = v.get("table") or ""
                    if table.startswith("glpi_plugin_fields_"):
                        print(f"  id={k} | name={v.get('name')} | field={v.get('field')} | table={table}")
        else:
            print("  (listSearchOptions não retornou dict)")
    except Exception:
        print("  Aviso: não foi possível listar campos custom do Ticket.")

    # Diagnóstico: listar vínculos Item_Ticket para Carregador
    try:
        print("[2.1] Verificando vínculos Item_Ticket do tipo Carregador...")
        # Descobrir IDs de campos
        itemtype_id = client.get_search_option_id("Item_Ticket", "itemtype", session_token) or "131"
        items_id_id = client.get_search_option_id("Item_Ticket", "items_id", session_token) or "13"
        tickets_id_id = client.get_search_option_id("Item_Ticket", "tickets_id", session_token) or "3"
        from backend.utils.glpi_client import GLPICriterion, GLPIQuery
        q_links_all = GLPIQuery(
            resource="Item_Ticket",
            criteria=[GLPICriterion(field=itemtype_id, operator="equals", value=client.itemtype_carregador)],
            forcedisplay=[items_id_id, tickets_id_id],
            limit=999,
        )
        links_all = client.search(q_links_all, session_token)
        total_links = links_all.get("totalcount") or len(links_all.get("data") or [])
        print(f"  Vínculos encontrados: {total_links}")
    except Exception:
        print("  Aviso: não foi possível verificar vínculos Item_Ticket.")

    # Checar via endpoint de relação do Carregador -> Item_Ticket
    try:
        import requests
        print("\n[3.2] Endpoint de relação /PluginGenericobjectCarregador/<id>/Item_Ticket/")
        for cid in [1, 2, 3, 4, 5]:
            url_rel = f"{client.base_url.rstrip('/')}/PluginGenericobjectCarregador/{cid}/Item_Ticket/"
            r = requests.get(url_rel, headers=client._headers(session_token), timeout=client.timeout)
            if r.status_code == 200:
                data = r.json()
                total = len(data) if isinstance(data, list) else (data.get('totalcount') or 0)
                print(f"  Carregador {cid}: {total} vínculos retornados")
                # Mostrar alguns vínculos
                rows = data if isinstance(data, list) else (data.get('data') or [])
                for row in rows[:3]:
                    print(f"    - row: {row}")
            else:
                print(f"  Carregador {cid}: HTTP {r.status_code} ao consultar relação")
    except Exception as e:
        print(f"  Aviso: não foi possível consultar endpoint de relação ({e}).")

    # Montar tabela consolidada (fora da função auxiliar)
    print()
    print("ID  | Nome           | Localização             | Status     | Tempo        | Ticket")
    print("----+----------------+-------------------------+------------+-------------+--------")

    now = datetime.now(timezone.utc)
    for c in carregadores:
        cid = c.get("id")
        name = c.get("name") or str(cid)
        loc_id = c.get("locations_id")
        loc_name = get_location_name(client, session_token, loc_id)

        res = fetch_tickets_por_carregador(client, session_token, cid)
        rows = res.get("data") or []
        ativos, fechados = [], []
        for row in rows:
            status = row.get("12")
            if status in OCCUPIED_STATUS:
                ativos.append(row)
            elif status == 6:
                fechados.append(row)
        status_txt = "disponível"
        tempo_txt = "-"
        ticket_txt = "-"
        if ativos:
            oldest = min(ativos, key=lambda r: r.get("15") or "9999-99-99T99:99:99")
            tdate = parse_iso(oldest.get("15"))
            delta = (now - tdate).total_seconds() if tdate else None
            status_txt = "ocupado"
            tempo_txt = humanize_duration(delta)
            ticket_txt = str(oldest.get("2"))
        else:
            if fechados:
                latest = max(fechados, key=lambda r: r.get("16") or "0000-00-00T00:00:00")
                closed = parse_iso(latest.get("16"))
                delta = (now - closed).total_seconds() if closed else None
                tempo_txt = humanize_duration(delta)
        print(
            f"{str(cid).ljust(3)} | {name[:14].ljust(14)} | {loc_name[:23].ljust(23)} | {status_txt.ljust(10)} | {tempo_txt.ljust(11)} | {ticket_txt}"
        )

    # Diagnóstico específico dos tickets informados
    check_ticket_details(client, session_token, [4166, 4021])

def diagnose_carregador_details(client: GLPIClient, session_token: str, ids: List[int]) -> None:
    try:
        import requests
        print("\n[2.0] Detalhes de Carregadores (entidade, links)...")
        for cid in ids:
            url = f"{client.base_url.rstrip('/')}/PluginGenericobjectCarregador/{cid}"
            r = requests.get(url, headers=client._headers(session_token), timeout=client.timeout)
            if r.status_code == 200:
                data = r.json() or {}
                en = data.get("entities_id")
                nm = data.get("name")
                loc = data.get("locations_id")
                links = data.get("links") or []
                print(f"  Carregador {cid}: name={nm} entities_id={en} locations_id={loc} links={len(links)}")
                for lk in links[:3]:
                    print(f"    - link: rel={lk.get('rel')} href={lk.get('href')}")
            else:
                print(f"  Carregador {cid}: HTTP {r.status_code} ao obter detalhes")
    except Exception as e:
        print(f"  Aviso: não foi possível obter detalhes dos carregadores ({e}).")
    # Encerrar função aqui; demais diagnósticos ocorrem no fluxo principal
        return

    # Diagnóstico: listar campos custom do Ticket relacionados a Carregador
    try:
        print("[2.1.1] Campos custom em Ticket (plugin fields relacionados)...")
        lso_ticket = client.list_search_options("Ticket", session_token)
        if isinstance(lso_ticket, dict):
            for k, v in lso_ticket.items():
                if isinstance(v, dict) and str(k).isdigit():
                    table = v.get("table") or ""
                    if table.startswith("glpi_plugin_fields_"):
                        print(f"  id={k} | name={v.get('name')} | field={v.get('field')} | table={table}")
        else:
            print("  (listSearchOptions não retornou dict)")
    except Exception:
        print("  Aviso: não foi possível listar campos custom do Ticket.")

    # Montar tabela
    print()
    print("ID  | Nome           | Localização             | Status     | Tempo        | Ticket")
    print("----+----------------+-------------------------+------------+-------------+--------")

    now = datetime.now(timezone.utc)

    for c in carregadores:
        cid = c.get("id")
        name = c.get("name") or str(cid)
        loc_id = c.get("locations_id")
        loc_name = get_location_name(client, session_token, loc_id)

        # Buscar tickets por campo custom
        res = fetch_tickets_por_carregador(client, session_token, cid)
        rows = res.get("data") or []

        # Selecionar ativos (status ATRIBUÍDO) e fechados
        ativos = []
        fechados = []
        for row in rows:
            # row é um dict com chaves numéricas
            status = row.get("12")
            if status in OCCUPIED_STATUS:
                ativos.append(row)
            elif status == 6:  # closed
                fechados.append(row)

        status_txt = "disponível"
        tempo_txt = "-"
        ticket_txt = "-"

        if ativos:
            # Ocupado: usar o ticket aberto mais antigo
            oldest = min(ativos, key=lambda r: r.get("15") or "9999-99-99T99:99:99")
            tdate = parse_iso(oldest.get("15"))  # Ticket.date
            delta = (now - tdate).total_seconds() if tdate else None
            status_txt = "ocupado"
            tempo_txt = humanize_duration(delta)
            ticket_txt = str(oldest.get("2"))
        else:
            # Disponível: usar último fechado
            if fechados:
                latest = max(fechados, key=lambda r: r.get("16") or "0000-00-00T00:00:00")
                closed = parse_iso(latest.get("16"))  # Ticket.closedate
                delta = (now - closed).total_seconds() if closed else None
                tempo_txt = humanize_duration(delta)

        # Imprimir linha
        print(
            f"{str(cid).ljust(3)} | {name[:14].ljust(14)} | {loc_name[:23].ljust(23)} | {status_txt.ljust(10)} | {tempo_txt.ljust(11)} | {ticket_txt}"
        )

    # Diagnóstico: verificar se há tickets com campo custom Carregador preenchido
    try:
        print("\n[2.2] Checando tickets abertos com campo custom 'Carregador' preenchido...")
        q_custom = client.build_tickets_abertos_customfield_carregador_query(session_token=session_token)
        res_custom = client.search(q_custom, session_token)
        data = res_custom.get("data") or []
        # Descobrir qual coluna é o campo custom
        custom_col = None
        # Pegar forcedisplay usado
        if hasattr(q_custom, "forcedisplay"):
            for col in q_custom.forcedisplay:
                if col not in ("1", "2", "12"):
                    custom_col = col
                    break
        non_null = [r for r in data if (custom_col and r.get(custom_col) not in (None, "", "0"))]
        print(f"  Tickets abertos: {res_custom.get('totalcount')} | com 'Carregador' preenchido: {len(non_null)}")
        for r in non_null[:5]:
            print(f"   - Ticket {r.get('2')} -> Carregador value: {r.get(custom_col)}")
    except Exception:
        print("  Aviso: não foi possível checar campo custom em tickets.")

    # Diagnóstico específico dos tickets informados
    check_ticket_details(client, session_token, [4166, 4021])

    # Tentativa: trocar entidade ativa para descobrir onde os campos/vínculos aparecem
    try:
        print("\n[4] Descobrindo entidades e tentando alternar para encontrar dados de Carregador...")
        import requests
        # Tenta listar entidades ativas
        url_active = f"{client.base_url.rstrip('/')}/getActiveEntities"
        r = requests.get(url_active, headers=client._headers(session_token), timeout=client.timeout)
        active_entities = r.json() if r.status_code == 200 else []
        print(f"  Entidades ativas: {active_entities}")

        # Tenta listar minhas entidades
        url_my = f"{client.base_url.rstrip('/')}/getMyEntities"
        r2 = requests.get(url_my, headers=client._headers(session_token), timeout=client.timeout)
        my_entities = r2.json() if r2.status_code == 200 else []
        print(f"  Minhas entidades: {my_entities}")

        # Descobrir id do campo custom para contar valores não nulos
        custom_id = "76668"
        try:
            lso_ticket = client.list_search_options("Ticket", session_token)
            if isinstance(lso_ticket, dict):
                for k, v in lso_ticket.items():
                    if (
                        isinstance(v, dict)
                        and v.get("table") == "glpi_plugin_fields_ticketcarregadors"
                        and v.get("field") == "plugin_genericobject_carregadors_id_carregadorfield"
                        and str(k).isdigit()
                    ):
                        custom_id = str(k)
                        break
        except Exception:
            pass

        def count_custom_non_null() -> int:
            q_custom = client.build_tickets_abertos_customfield_carregador_query(session_token=session_token)
            res_custom = client.search(q_custom, session_token)
            data = res_custom.get("data") or []
            non_null = [r for r in data if r.get(custom_id) not in (None, "", "0")]
            return len(non_null)

        # Primeiro conta na entidade atual
        base_count = count_custom_non_null()
        print(f"  Campo custom preenchido (entidade atual): {base_count}")

        # Se zero, tenta alternar para minhas entidades
        tried = []
        for ent in my_entities:
            if isinstance(ent, dict):
                ent_id = ent.get("id") or ent.get("entities_id")
            else:
                ent_id = ent
            if not ent_id or ent_id in tried:
                continue
            tried.append(ent_id)
            url_change = f"{client.base_url.rstrip('/')}/changeActiveEntities?entities_id={ent_id}&session_write=true"
            rc = requests.get(url_change, headers=client._headers(session_token), timeout=client.timeout)
            if rc.status_code == 200:
                cnt = count_custom_non_null()
                print(f"  Trocado para entidade {ent_id}: campo custom preenchido = {cnt}")
                # Imprime tabela nesta entidade se encontrou valores
                if cnt > 0:
                    print("\n[4.1] Reimprimindo a tabela nesta entidade:")
                    # Reexecuta a tabela simples
                    carregadores2 = client.get_all_items(client.itemtype_carregador, range_param="0-999", only_id=False, session_token=session_token)
                    now2 = datetime.now(timezone.utc)
                    print("ID  | Nome           | Localização             | Status     | Tempo        | Ticket")
                    print("----+----------------+-------------------------+------------+-------------+--------")
                    for c in carregadores2:
                        cid = c.get("id")
                        name = c.get("name") or str(cid)
                        loc_id = c.get("locations_id")
                        loc_name = get_location_name(client, session_token, loc_id)
                        res = fetch_tickets_por_carregador(client, session_token, cid)
                        rows = res.get("data") or []
                        ativos, fechados = [], []
                        for row in rows:
                            status = row.get("12")
                            if status in OCCUPIED_STATUS:
                                ativos.append(row)
                            elif status == 6:
                                fechados.append(row)
                        status_txt = "disponível"
                        tempo_txt = "-"
                        ticket_txt = "-"
                        if ativos:
                            oldest = min(ativos, key=lambda r: r.get("15") or "9999-99-99T99:99:99")
                            tdate = parse_iso(oldest.get("15"))
                            delta = (now2 - tdate).total_seconds() if tdate else None
                            status_txt = "ocupado"
                            tempo_txt = humanize_duration(delta)
                            ticket_txt = str(oldest.get("2"))
                        else:
                            if fechados:
                                latest = max(fechados, key=lambda r: r.get("16") or "0000-00-00T00:00:00")
                                closed = parse_iso(latest.get("16"))
                                delta = (now2 - closed).total_seconds() if closed else None
                                tempo_txt = humanize_duration(delta)
                        print(
                            f"{str(cid).ljust(3)} | {name[:14].ljust(14)} | {loc_name[:23].ljust(23)} | {status_txt.ljust(10)} | {tempo_txt.ljust(11)} | {ticket_txt}"
                        )
                    break
                # Independente de encontrar valores, checar novamente os tickets 4166/4021 nesta entidade
                print("\n[4.2] Rechecando tickets 4166 e 4021 nesta entidade...")
                check_ticket_details(client, session_token, [4166, 4021])
            else:
                print(f"  Falha ao trocar para entidade {ent_id}: HTTP {rc.status_code}")
    except Exception as e:
        print(f"  Aviso: não foi possível alternar entidades ({e}).")


if __name__ == "__main__":
    main()
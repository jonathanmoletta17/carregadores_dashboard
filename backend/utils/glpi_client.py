import os
import json
from urllib.parse import urlencode
import requests
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Union, Tuple


@dataclass
class GLPICriterion:
    field: str
    operator: str  # e.g., 'equals', 'between', 'in', 'open', 'notequals'
    value: Union[str, int, Dict[str, str], Sequence[Union[str, int]]]
    link: Optional[str] = None  # 'AND' | 'OR'
    # Meta-busca: permite referenciar outro itemtype (ex.: Item_Ticket em Ticket)
    meta: bool = False
    itemtype: Optional[str] = None


@dataclass
class GLPIQuery:
    resource: str  # e.g., 'Ticket', 'Computer', '<EntidadeCarregador>'
    criteria: List[GLPICriterion] = field(default_factory=list)
    forcedisplay: List[str] = field(default_factory=list)
    limit: int = 50
    offset: int = 0


class GLPIClient:
    def __init__(self) -> None:
        # Aceita nomes alternativos vindos do usuário: API_URL, APP_TOKEN, USER_TOKEN
        self._raw_base = (
            os.environ.get("GLPI_BASE_URL")
            or os.environ.get("API_URL")
            or "http://localhost"
        )
        self.app_token = (
            os.environ.get("GLPI_APP_TOKEN")
            or os.environ.get("APP_TOKEN")
            or "<APP_TOKEN>"
        )
        self.user_token = (
            os.environ.get("GLPI_USER_TOKEN")
            or os.environ.get("USER_TOKEN")
            or "<USER_TOKEN>"
        )
        self.change_entity_enabled = os.environ.get("GLPI_CHANGE_ENTITY", "0") == "1"
        # Itemtype real identificado: PluginGenericobjectCarregador
        self.itemtype_carregador = os.environ.get(
            "GLPI_ITEMTYPE_CARREGADOR", "PluginGenericobjectCarregador"
        )
        self.timeout = int(os.environ.get("GLPI_HTTP_TIMEOUT", "15"))
        # Habilitar busca recursiva em subentidades por padrão
        self.with_subentities = os.environ.get("GLPI_SEARCH_WITH_SUBENTITIES", "1") == "1"
        # Cache leve de listSearchOptions por (token,itemtype)
        self._search_options_cache: Dict[Tuple[str, str], Dict[str, int]] = {}

    class GLPIValidationError(Exception):
        pass

    def occupied_status_values(self) -> List[str]:
        """Lê GLPI_OCCUPIED_STATUS do ambiente e retorna lista de strings.
        Padrão: ["2","3","4"]. Para incluir "Novo": ["1","2","3","4"].
        """
        raw = os.environ.get("GLPI_OCCUPIED_STATUS", "2,3,4")
        vals: List[str] = []
        for p in raw.split(","):
            p = p.strip()
            if p.isdigit():
                vals.append(str(int(p)))
        return vals or ["2", "3", "4"]

    @property
    def base_url(self) -> str:
        """Retorna URL base garantindo a presença única de /apirest.php."""
        b = self._raw_base.rstrip("/")
        return b if b.endswith("/apirest.php") else f"{b}/apirest.php"


    # -------- Chamadas reais ---------
    def _headers(self, session_token: Optional[str] = None) -> Dict[str, str]:
        h = {"App-Token": self.app_token}
        if session_token:
            h["Session-Token"] = session_token
        return h

    def init_session(self, get_full_session: bool = False) -> Dict[str, Any]:
        url = f"{self.base_url.rstrip('/')}/initSession"
        params = {"get_full_session": "true"} if get_full_session else None
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"user_token {self.user_token}",
            "App-Token": self.app_token,
        }
        r = requests.get(url, headers=headers, params=params, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def list_search_options(self, itemtype: Optional[str], session_token: str) -> Any:
        it = itemtype or self.itemtype_carregador
        url = f"{self.base_url.rstrip('/')}/listSearchOptions/{it}"
        r = requests.get(url, headers=self._headers(session_token), timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def get_search_option_id(self, itemtype: str, field_name: str, session_token: str) -> Optional[str]:
        """Obtém o ID numérico do campo via listSearchOptions.
        Suporta retorno como dict (chaves numéricas) ou lista.
        Compara pelo valor de 'field'.
        """
        try:
            opts = self.list_search_options(itemtype, session_token)
            # Dict: {"<id>": {"field": "name", ...}}
            if isinstance(opts, dict):
                for k, v in opts.items():
                    if isinstance(v, dict) and str(v.get("field")) == field_name and k.isdigit():
                        return str(k)
            # Lista: [{"id": <id>, "field": "name", ...}]
            elif isinstance(opts, list):
                for v in opts:
                    if isinstance(v, dict) and str(v.get("field")) == field_name:
                        return str(v.get("id"))
        except Exception:
            pass
        return None

    # Removidos: helpers específicos de ranking de técnicos

    def get_all_items(self, itemtype: Optional[str], range_param: str, only_id: bool, session_token: str) -> Any:
        it = itemtype or self.itemtype_carregador
        url = f"{self.base_url.rstrip('/')}/{it}"
        params = {"range": range_param}
        if only_id:
            params["only_id"] = 1
        r = requests.get(url, headers=self._headers(session_token), params=params, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def _get_search_options_map(self, itemtype: str, session_token: str) -> Dict[str, int]:
        """Retorna um mapa {field_literal: id_int} usando cache por (token,itemtype)."""
        key = (session_token, itemtype)
        if key in self._search_options_cache:
            return self._search_options_cache[key]
        opts = self.list_search_options(itemtype, session_token)
        mapping: Dict[str, int] = {}
        if isinstance(opts, dict):
            for k, v in opts.items():
                try:
                    if isinstance(v, dict) and "field" in v and str(k).isdigit():
                        mapping[str(v["field"])]= int(k)
                except Exception:
                    continue
        elif isinstance(opts, list):
            for v in opts:
                try:
                    if isinstance(v, dict) and "field" in v and "id" in v:
                        vid = v["id"]
                        if isinstance(vid, int) or (isinstance(vid, str) and vid.isdigit()):
                            mapping[str(v["field"])]= int(vid)
                except Exception:
                    continue
        self._search_options_cache[key] = mapping
        return mapping

    def _resolve_field_id(self, itemtype: str, literal_or_id: Union[str, int], session_token: str) -> int:
        """Aceita ID numérico (str/int) ou literal de campo; retorna ID int.
        Lança GLPIValidationError se literal não existir no itemtype.
        """
        # Já é número?
        if isinstance(literal_or_id, int):
            return literal_or_id
        s = str(literal_or_id)
        if s.isdigit():
            return int(s)
        mapping = self._get_search_options_map(itemtype, session_token)
        if s in mapping:
            return mapping[s]
        raise GLPIClient.GLPIValidationError(f"Campo '{s}' não encontrado em listSearchOptions de '{itemtype}'")

    def _to_params_with_ids(self, query: GLPIQuery, session_token: str) -> Dict[str, Any]:
        """Normaliza criteria[].field e forcedisplay[] para IDs inteiros, validando contra listSearchOptions.
        - criteria[].field: valida em c.itemtype quando presente; caso contrário, no recurso da query.
        - forcedisplay[]: valida no recurso da query, remove inválidos silenciosamente e garante 'id' se vazio.
        """
        params: Dict[str, Any] = {}
        # criteria
        for i, c in enumerate(query.criteria):
            owner_itemtype = c.itemtype if c.itemtype else query.resource
            try:
                fid = self._resolve_field_id(owner_itemtype, c.field, session_token)
            except GLPIClient.GLPIValidationError:
                # Critério com literal inválido deve falhar cedo
                raise
            params[f"criteria[{i}][field]"] = fid
            params[f"criteria[{i}][searchtype]"] = c.operator
            # value encoding: support dict for 'between' and sequences for 'in'
            if isinstance(c.value, dict) and c.operator.lower() == "between":
                begin = str(c.value.get("begin", ""))
                end = str(c.value.get("end", ""))
                params[f"criteria[{i}][value][begin]"] = begin
                params[f"criteria[{i}][value][end]"] = end
            elif isinstance(c.value, (list, tuple, set)):
                params[f"criteria[{i}][value]"] = ",".join(str(v) for v in c.value)
            else:
                params[f"criteria[{i}][value]"] = c.value if isinstance(c.value, (str, int)) else str(c.value)
            if c.link:
                params[f"criteria[{i}][link]"] = c.link
            if c.meta:
                params[f"criteria[{i}][meta]"] = "true"
            if c.itemtype:
                params[f"criteria[{i}][itemtype]"] = c.itemtype
        # forcedisplay
        cleaned_fd: List[int] = []
        for f in query.forcedisplay:
            try:
                cleaned_fd.append(self._resolve_field_id(query.resource, f, session_token))
            except GLPIClient.GLPIValidationError:
                continue
        if not cleaned_fd:
            # Tentar incluir o ID principal
            try:
                cleaned_fd.append(self._resolve_field_id(query.resource, "id", session_token))
            except GLPIClient.GLPIValidationError:
                pass
        for i, fid in enumerate(cleaned_fd):
            params[f"forcedisplay[{i}]"] = fid
        # range
        params["range"] = f"{query.offset}-{query.offset + query.limit}"
        return params

    def validate_query_fields(self, query: GLPIQuery, session_token: str) -> None:
        """Validação enxuta: garante que todos os criteria[].field existam.
        Para forcedisplay, apenas tenta resolução e ignora inválidos.
        Lança GLPIValidationError se algum criterion tiver literal ausente.
        """
        for c in query.criteria:
            owner_itemtype = c.itemtype if c.itemtype else query.resource
            self._resolve_field_id(owner_itemtype, c.field, session_token)
        # forcedisplay: best-effort (não levanta exceção)
        for f in query.forcedisplay:
            try:
                self._resolve_field_id(query.resource, f, session_token)
            except GLPIClient.GLPIValidationError:
                continue

    def search(self, query: GLPIQuery, session_token: str) -> Any:
        url = f"{self.base_url.rstrip('/')}/search/{query.resource}"
        # Validação enxuta antes da chamada HTTP
        try:
            self.validate_query_fields(query, session_token)
        except GLPIClient.GLPIValidationError as e:
            # Mapear para retorno legível: estrutura semelhante ao GLPI (lista/dict), sem 400
            return {"data": [], "validation_error": str(e)}
        params = self._to_params_with_ids(query, session_token)
        if self.with_subentities:
            params["withsubentities"] = "1"
        r = requests.get(url, headers=self._headers(session_token), params=params, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def build_tickets_por_periodo_meta_por_carregador_query(
        self,
        inicio: str,
        fim: str,
        carregador_id: Union[str, int],
        session_token: Optional[str] = None,
        date_field_name: str = "date",
    ) -> GLPIQuery:
        """Consulta Tickets por período com filtros meta em Item_Ticket:
        - Item_Ticket.itemtype == PluginGenericobjectCarregador
        - Item_Ticket.items_id == carregador_id
        Campo de data aplicado em Ticket (date|date_mod|closedate|solvedate).
        """
        # Usar literais de campos e delegar resolução para o validador
        df_lower = str(date_field_name).lower()
        if df_lower not in {"date", "date_mod", "closedate", "solvedate"}:
            df_lower = "date"
        date_field_literal = df_lower

        begin = f"{inicio} 00:00:00" if inicio else None
        end = f"{fim} 23:59:59" if fim else None

        criteria: List[GLPICriterion] = []
        if begin or end:
            criteria.append(
                GLPICriterion(
                    field=date_field_literal,
                    operator="between",
                    value={"begin": begin or "", "end": end or ""},
                )
            )
        criteria.append(
            GLPICriterion(
                field="itemtype",
                operator="equals",
                value=self.itemtype_carregador,
                meta=True,
                itemtype="Item_Ticket",
            )
        )
        criteria.append(
            GLPICriterion(
                field="items_id",
                operator="equals",
                value=str(carregador_id),
                link="AND",
                meta=True,
                itemtype="Item_Ticket",
            )
        )

        # Deduplicar forcedisplay (usar literais)
        fd = ["id", "id", date_field_literal]
        seen: Dict[str, bool] = {}
        forcedisplay = []
        for x in fd:
            sx = str(x)
            if seen.get(sx):
                continue
            seen[sx] = True
            forcedisplay.append(sx)
        return GLPIQuery(
            resource="Ticket",
            criteria=criteria,
            forcedisplay=forcedisplay,
            limit=999,
        )


    def list_item_tickets_for_ticket(self, ticket_id: Union[str, int], session_token: str) -> List[Dict[str, Any]]:
        """Lista vínculos Item_Ticket de um Ticket via sub-recurso oficial.
        Retorna lista de dicts, cada um contendo campos do Item_Ticket.
        Compatível com retornos em forma de dict {data: [...]} ou lista direta.
        """
        try:
            url = f"{self.base_url.rstrip('/')}/Ticket/{int(str(ticket_id))}/Item_Ticket"
            r = requests.get(url, headers=self._headers(session_token), timeout=self.timeout)
            if r.status_code != 200:
                return []
            js = r.json() or {}
            if isinstance(js, dict) and isinstance(js.get("data"), list):
                return [row for row in js.get("data") if isinstance(row, dict)]
            if isinstance(js, list):
                return [row for row in js if isinstance(row, dict)]
            return []
        except Exception:
            return []


    def search_item_ticket_dates_by_id(self, item_ticket_id: Union[str, int], session_token: str) -> Dict[str, Any]:
        """Busca um Item_Ticket via /search para expor date_creation/date_mod."""
        try:
            id_id = self.get_search_option_id("Item_Ticket", "id", session_token) or "1"
            date_creation_id = self.get_search_option_id("Item_Ticket", "date_creation", session_token) or "15"
            date_mod_id = self.get_search_option_id("Item_Ticket", "date_mod", session_token) or "16"
            q = GLPIQuery(
                resource="Item_Ticket",
                criteria=[GLPICriterion(field=id_id, operator="equals", value=int(str(item_ticket_id)))],
                forcedisplay=[id_id, date_creation_id, date_mod_id, "id", "date_creation", "date_mod"],
                limit=1,
            )
            res = self.search(q, session_token)
            rows: List[Dict[str, Any]] = []
            if isinstance(res, dict) and isinstance(res.get("data"), list):
                rows = [r for r in res.get("data") if isinstance(r, dict)]
            elif isinstance(res, list):
                rows = [r for r in res if isinstance(r, dict)]
            return rows[0] if rows else {}
        except Exception:
            return {}

    # Removida: build_ranking_query (ranking de técnicos)

    def build_lista_carregadores_query(self) -> GLPIQuery:
        forcedisplay = ["id", "name", "locations_id"]
        return GLPIQuery(resource=self.itemtype_carregador, forcedisplay=forcedisplay, limit=500)

    def build_get_all_items_curl(
        self,
        itemtype: Optional[str] = None,
        range_param: str = "0-999",
        only_id: bool = False,
        session_token: Optional[str] = None,
    ) -> str:
        """Retorna cURL para GET de todos itens do itemtype com paginação."""
        it = itemtype or self.itemtype_carregador
        url = f"{self.base_url.rstrip('/')}/{it}?range={range_param}"
        if only_id:
            url += "&only_id=1"
        headers = [f"-H \"App-Token: {self.app_token}\""]
        if session_token:
            headers.append(f"-H \"Session-Token: {session_token}\"")
        return f"curl -s {' '.join(headers)} \"{url}\""

    def build_item_ticket_por_carregador_query(self, item_id: Union[str, int], session_token: Optional[str] = None) -> GLPIQuery:
        """Busca associações em Item_Ticket para um carregador específico usando IDs reais de campos."""
        # Fallbacks serão substituídos por IDs reais via listSearchOptions
        itemtype_id = "131"       # Item_Ticket.itemtype
        items_id_id = "13"        # Item_Ticket.items_id
        id_id = "1"               # Item_Ticket.id
        tickets_id_id = "3"       # Item_Ticket.tickets_id
        date_creation_id = "15"   # Item_Ticket.date_creation (se disponível)
        date_mod_id = "16"        # Item_Ticket.date_mod (se disponível)
        if session_token:
            itemtype_id = self.get_search_option_id("Item_Ticket", "itemtype", session_token) or itemtype_id
            items_id_id = self.get_search_option_id("Item_Ticket", "items_id", session_token) or items_id_id
            id_id = self.get_search_option_id("Item_Ticket", "id", session_token) or id_id
            tickets_id_id = self.get_search_option_id("Item_Ticket", "tickets_id", session_token) or tickets_id_id
            date_creation_id = self.get_search_option_id("Item_Ticket", "date_creation", session_token) or date_creation_id
            date_mod_id = self.get_search_option_id("Item_Ticket", "date_mod", session_token) or date_mod_id

        criteria = [
            GLPICriterion(field=itemtype_id, operator="equals", value=self.itemtype_carregador),
            GLPICriterion(field=items_id_id, operator="equals", value=item_id, link="AND"),
        ]
        # Inclui IDs numéricos e nomes literais para aumentar compatibilidade
        forcedisplay = [
            id_id,
            tickets_id_id,
            date_creation_id,
            date_mod_id,
            "id",
            "tickets_id",
            "date_creation",
            "date_mod",
        ]
        return GLPIQuery(resource="Item_Ticket", criteria=criteria, forcedisplay=forcedisplay, limit=200)

    def build_item_ticket_por_carregador_period_query(
        self,
        item_id: Union[str, int],
        inicio: str,
        fim: str,
        session_token: Optional[str] = None,
        date_field_name: Optional[str] = None,
    ) -> GLPIQuery:
        """Busca associações Item_Ticket para um carregador com filtro por período no campo escolhido.
        Campo de data padrão: `date_creation`. Alternativa: `date_mod`.
        """
        itemtype_id = "131"       # Item_Ticket.itemtype
        items_id_id = "13"        # Item_Ticket.items_id
        id_id = "1"               # Item_Ticket.id
        tickets_id_id = "3"       # Item_Ticket.tickets_id
        date_creation_id = "15"   # Item_Ticket.date_creation
        date_mod_id = "16"        # Item_Ticket.date_mod
        chosen_date_field = date_field_name or "date_creation"
        chosen_date_field_id: str = chosen_date_field
        if session_token:
            itemtype_id = self.get_search_option_id("Item_Ticket", "itemtype", session_token) or itemtype_id
            items_id_id = self.get_search_option_id("Item_Ticket", "items_id", session_token) or items_id_id
            id_id = self.get_search_option_id("Item_Ticket", "id", session_token) or id_id
            tickets_id_id = self.get_search_option_id("Item_Ticket", "tickets_id", session_token) or tickets_id_id
            date_creation_id = self.get_search_option_id("Item_Ticket", "date_creation", session_token) or date_creation_id
            date_mod_id = self.get_search_option_id("Item_Ticket", "date_mod", session_token) or date_mod_id
            chosen_date_field_id = self.get_search_option_id("Item_Ticket", chosen_date_field, session_token) or chosen_date_field
        criteria = [
            GLPICriterion(field=itemtype_id, operator="equals", value=self.itemtype_carregador),
            GLPICriterion(field=items_id_id, operator="equals", value=item_id, link="AND"),
            GLPICriterion(field=chosen_date_field_id, operator="morethan", value=inicio, link="AND"),
            GLPICriterion(field=chosen_date_field_id, operator="lessthan", value=fim, link="AND"),
        ]
        forcedisplay = [
            id_id,
            tickets_id_id,
            items_id_id,
            date_creation_id,
            date_mod_id,
            "id",
            "tickets_id",
            "items_id",
            "date_creation",
            "date_mod",
        ]
        return GLPIQuery(resource="Item_Ticket", criteria=criteria, forcedisplay=forcedisplay, limit=200)

    def build_item_ticket_ranking_query(
        self,
        inicio: str,
        fim: str,
        session_token: Optional[str] = None,
        date_field_name: Optional[str] = None,
    ) -> GLPIQuery:
        """Constroi uma busca de Item_Ticket para ranking de carregadores com filtro por período.
        Filtra por `Item_Ticket.itemtype == PluginGenericobjectCarregador` e por data no campo escolhido
        (ex.: `date_creation` ou `date_mod`).
        """
        # Defaults (literais), substituídos por IDs reais quando possível
        itemtype_id = "131"       # Item_Ticket.itemtype
        items_id_id = "13"        # Item_Ticket.items_id
        id_id = "1"               # Item_Ticket.id
        tickets_id_id = "3"       # Item_Ticket.tickets_id
        date_creation_id = "15"   # Item_Ticket.date_creation
        date_mod_id = "16"        # Item_Ticket.date_mod
        chosen_date_field = date_field_name or "date_creation"
        chosen_date_field_id: str = chosen_date_field

        if session_token:
            try:
                itemtype_id = self.get_search_option_id("Item_Ticket", "itemtype", session_token) or itemtype_id
                items_id_id = self.get_search_option_id("Item_Ticket", "items_id", session_token) or items_id_id
                id_id = self.get_search_option_id("Item_Ticket", "id", session_token) or id_id
                tickets_id_id = self.get_search_option_id("Item_Ticket", "tickets_id", session_token) or tickets_id_id
                date_creation_id = self.get_search_option_id("Item_Ticket", "date_creation", session_token) or date_creation_id
                date_mod_id = self.get_search_option_id("Item_Ticket", "date_mod", session_token) or date_mod_id
                # Campo de data escolhido
                chosen_date_field_id = self.get_search_option_id("Item_Ticket", chosen_date_field, session_token) or chosen_date_field
            except Exception:
                pass

        criteria = [
            GLPICriterion(field=itemtype_id, operator="equals", value=self.itemtype_carregador),
            GLPICriterion(field=chosen_date_field_id, operator="morethan", value=inicio, link="AND"),
            GLPICriterion(field=chosen_date_field_id, operator="lessthan", value=fim, link="AND"),
        ]
        forcedisplay = [
            id_id,
            tickets_id_id,
            items_id_id,
            date_creation_id,
            date_mod_id,
            "id",
            "tickets_id",
            "items_id",
            "date_creation",
            "date_mod",
        ]
        return GLPIQuery(resource="Item_Ticket", criteria=criteria, forcedisplay=forcedisplay, limit=2000)

    def build_tickets_por_periodo_meta_carregador_query(
        self,
        inicio: str,
        fim: str,
        session_token: Optional[str] = None,
        date_field_name: Optional[str] = None,
    ) -> GLPIQuery:
        """Constroi consulta em `Ticket` filtrando por período em um campo de data escolhido
        (ex.: `closedate`, `solvedate`, `date_mod`, `date`) e restringindo a Tickets que possuem
        vínculo com carregadores via meta `Item_Ticket.itemtype == PluginGenericobjectCarregador`.

        Observação: a consulta Ticket não retorna diretamente `items_id` do Item_Ticket; para mapear
        por carregador será necessário inspecionar os vínculos por ticket via sub-recurso.
        """
        # IDs padrão para campos de Ticket
        ticket_id_id = "2"        # Ticket.id
        status_id = "12"          # Ticket.status
        date_id = "15"            # Ticket.date
        date_mod_id = "16"        # Ticket.date_mod
        closedate_id = "17"       # Ticket.closedate
        solvedate_id = "19"       # Ticket.solvedate
        # Campos meta Item_Ticket
        itemtype_id_item_ticket = "131"  # Item_Ticket.itemtype
        items_id_id_item_ticket = "13"   # Item_Ticket.items_id

        chosen = (date_field_name or "date_mod").strip()
        chosen_id: str = chosen

        if session_token:
            try:
                # IDs Ticket
                ticket_id_id = self.get_search_option_id("Ticket", "id", session_token) or ticket_id_id
                status_id = self.get_search_option_id("Ticket", "status", session_token) or status_id
                date_id = self.get_search_option_id("Ticket", "date", session_token) or date_id
                date_mod_id = self.get_search_option_id("Ticket", "date_mod", session_token) or date_mod_id
                closedate_id = self.get_search_option_id("Ticket", "closedate", session_token) or closedate_id
                solvedate_id = self.get_search_option_id("Ticket", "solvedate", session_token) or solvedate_id
                # Campo escolhido
                chosen_id = (
                    self.get_search_option_id("Ticket", chosen, session_token)
                    or (closedate_id if chosen == "closedate" else solvedate_id if chosen == "solvedate" else date_mod_id if chosen == "date_mod" else date_id)
                )
                # IDs Item_Ticket
                itemtype_id_item_ticket = self.get_search_option_id("Item_Ticket", "itemtype", session_token) or itemtype_id_item_ticket
                items_id_id_item_ticket = self.get_search_option_id("Item_Ticket", "items_id", session_token) or items_id_id_item_ticket
            except Exception:
                pass

        criteria = [
            # Meta: Ticket vinculado a um carregador
            GLPICriterion(field=itemtype_id_item_ticket, operator="equals", value=self.itemtype_carregador, meta=True, itemtype="Item_Ticket"),
            # Período no campo escolhido
            GLPICriterion(field=chosen_id, operator="morethan", value=inicio, link="AND"),
            GLPICriterion(field=chosen_id, operator="lessthan", value=fim, link="AND"),
        ]

        forcedisplay = [
            ticket_id_id,
            status_id,
            date_id,
            date_mod_id,
            closedate_id,
            solvedate_id,
            "id",
            "status",
            "date",
            "date_mod",
            "closedate",
            "solvedate",
        ]

        return GLPIQuery(resource="Ticket", criteria=criteria, forcedisplay=forcedisplay, limit=1000)


    def build_tickets_ativos_meta_por_carregador_query(self, carregador_id: Union[str, int], session_token: Optional[str] = None) -> GLPIQuery:
        """Busca tickets ativos associados ao Carregador via meta Item_Ticket.items_id.
        Status considerados vêm de GLPI_OCCUPIED_STATUS.
        """
        itemtype_id_item_ticket = "131"  # Item_Ticket.itemtype
        items_id_id_item_ticket = "13"    # Item_Ticket.items_id
        status_id = "12"                  # Ticket.status
        ticket_id_id = "2"               # Ticket.id
        name_id = "1"                    # Ticket.name
        date_id = "15"                   # Ticket.date
        date_mod_id = "16"               # Ticket.date_mod
        actiontime_id = "30"             # Ticket.actiontime (se existir)
        if session_token:
            itemtype_id_item_ticket = self.get_search_option_id("Item_Ticket", "itemtype", session_token) or itemtype_id_item_ticket
            items_id_id_item_ticket = self.get_search_option_id("Item_Ticket", "items_id", session_token) or items_id_id_item_ticket
            status_id = self.get_search_option_id("Ticket", "status", session_token) or status_id
            ticket_id_id = self.get_search_option_id("Ticket", "id", session_token) or ticket_id_id
            name_id = self.get_search_option_id("Ticket", "name", session_token) or name_id
            date_id = self.get_search_option_id("Ticket", "date", session_token) or date_id
            date_mod_id = self.get_search_option_id("Ticket", "date_mod", session_token) or date_mod_id
            actiontime_id = self.get_search_option_id("Ticket", "actiontime", session_token) or actiontime_id

        # Status ocupados via ambiente: equals <s0> AND (OR equals <s1> OR ...)
        occ_status = self.occupied_status_values()
        criteria = [
            GLPICriterion(field=itemtype_id_item_ticket, operator="equals", value=self.itemtype_carregador, meta=True, itemtype="Item_Ticket"),
            GLPICriterion(field=items_id_id_item_ticket, operator="equals", value=str(carregador_id), link="AND", meta=True, itemtype="Item_Ticket"),
        ]
        if occ_status:
            # primeiro com AND, demais com OR
            criteria.append(GLPICriterion(field=status_id, operator="equals", value=occ_status[0], link="AND"))
            for s in occ_status[1:]:
                criteria.append(GLPICriterion(field=status_id, operator="equals", value=s, link="OR"))
        forcedisplay = [
            ticket_id_id,
            name_id,
            status_id,
            date_id,
            date_mod_id,
            actiontime_id,
            # Literais para compatibilidade
            "id",
            "name",
            "status",
            "date",
            "date_mod",
            "actiontime",
        ]
        return GLPIQuery(resource="Ticket", criteria=criteria, forcedisplay=forcedisplay, limit=999)


    # Removido: buscas por campo custom Carregador. Fonte oficial passa a ser apenas Item_Ticket.

    # Removido: filtro direto por campo custom.
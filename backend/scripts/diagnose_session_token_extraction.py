import sys
from typing import Any, Dict


def main() -> None:
    # Importar módulos do projeto
    from backend.utils.glpi_client import GLPIClient
    from backend.logic import carregadores_logic as logic
    _start_session = logic._start_session
    get_carregadores = logic.get_carregadores
    get_carregadores_ranking = logic.get_carregadores_ranking

    # Guardar originais para restaurar depois
    orig_init = GLPIClient.init_session
    orig_get_all_items = GLPIClient.get_all_items
    orig_search = getattr(GLPIClient, "search", None)

    # Evitar chamadas reais de rede em get_all_items e search
    def fake_get_all_items(self: GLPIClient, itemtype: str, range_param: str, only_id: bool, session_token: str) -> Any:
        # Retorna um carregador sintético para não depender do GLPI
        return {"data": [{"id": 1, "name": "Dummy Charger", "locations_id": 1, "entities_id": 1}]}

    def fake_search(self: GLPIClient, query: Any, session_token: str) -> Any:
        # Retorna vazio sem erro para qualquer consulta
        return {"data": [], "totalcount": 0}

    GLPIClient.get_all_items = fake_get_all_items  # type: ignore
    if orig_search is not None:
        GLPIClient.search = fake_search  # type: ignore

    # Evitar chamadas reais em helpers de logic
    orig_get_loc_label = logic._get_location_label
    logic._get_location_label = lambda client, token, loc_id: "Loc Teste"  # type: ignore
    orig_get_tickets_with_session = getattr(logic, "get_carregador_tickets_with_session", None)
    logic.get_carregador_tickets_with_session = lambda client, token, cid: []  # type: ignore

    # Variante 1: initSession retorna token na raiz (session_token)
    def init_session_variant1(self: GLPIClient, get_full_session: bool = False) -> Dict[str, Any]:
        return {"session_token": "ABC123"}

    # Variante 2: initSession retorna token aninhado (session.token)
    def init_session_variant2(self: GLPIClient, get_full_session: bool = False) -> Dict[str, Any]:
        return {"session": {"token": "ABC123"}}

    # Teste da Variante 1
    GLPIClient.init_session = init_session_variant1  # type: ignore
    s1 = _start_session()
    print("=== Variante 1: session_token na raiz ===")
    print("token extraído:", s1.get("token"))
    try:
        lista1 = get_carregadores()
        print("get_carregadores.itens (v1):", len(lista1.itens))
        # Evitar chamadas adicionais: não executar ranking nesta variante para manter rápido
    except Exception as e:
        print("Erro ao executar get_carregadores (v1):", e)

    # Teste da Variante 2
    GLPIClient.init_session = init_session_variant2  # type: ignore
    s2 = _start_session()
    print("\n=== Variante 2: token em session.token ===")
    print("token extraído:", s2.get("token"))
    try:
        lista2 = get_carregadores()
        print("get_carregadores.itens (v2):", len(lista2.itens))
        # Evitar chamadas adicionais: não executar ranking nesta variante para manter rápido
    except Exception as e:
        print("Erro ao executar get_carregadores (v2):", e)

    # Restaurar originais
    GLPIClient.init_session = orig_init  # type: ignore
    GLPIClient.get_all_items = orig_get_all_items  # type: ignore
    if orig_search is not None:
        GLPIClient.search = orig_search  # type: ignore
    logic._get_location_label = orig_get_loc_label  # type: ignore
    if orig_get_tickets_with_session is not None:
        logic.get_carregador_tickets_with_session = orig_get_tickets_with_session  # type: ignore


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Falha no diagnóstico:", e)
        sys.exit(1)
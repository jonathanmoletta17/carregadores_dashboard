import argparse
from backend.utils.glpi_client import GLPIClient


def main():
    parser = argparse.ArgumentParser(description="Imprime requisições GLPI para lista de carregadores e tickets ativos")
    args = parser.parse_args()

    client = GLPIClient()
    print("# 1) Iniciar sessão")
    print(client.build_init_session_curl())
    print()

    print("# 2) Descobrir campos (listSearchOptions) do itemtype de Carregador")
    print(client.build_list_search_options_curl(session_token="<SESSION_TOKEN>"))
    print()

    print("# 3) Listar todos os carregadores (GET all items)")
    print(client.build_get_all_items_curl(session_token="<SESSION_TOKEN>"))
    print("# use range=0-999 e only_id=1 quando desejar apenas ids")
    print()

    print("# 4) Buscar carregadores por nome (search/:itemtype)")
    print("# Exemplo: nome contém 'João' e retornar colunas id, name")
    q_search = client.build_lista_carregadores_query()
    q_search.criteria = [
        # Verifique o ID do campo 'name' via listSearchOptions; aqui usamos campo 2 como exemplo.
        # Se preferir, substitua por '2' -> name.
        GLPICriterion(field="2", operator="contains", value="João"),
    ]
    q_search.forcedisplay = ["1", "2"]
    print(q_search.to_curl(client.base_url, session_token="<SESSION_TOKEN>"))
    print()

    print("# 5) Ler associações de carregadores aos chamados (Item_Ticket)")
    print("# Exemplo para items_id=123 (substituir pelo id real):")
    q_item_ticket = client.build_item_ticket_por_carregador_query(item_id=123)
    print(q_item_ticket.to_curl(client.base_url, session_token="<SESSION_TOKEN>"))
    print("# forcedisplay: id(1), tickets_id(2), date_creation(15)")
    print()

    print("# 6) Identificar status 'ocupado' usando busca em Ticket com meta filtro para Carregador")
    print("# Tickets com status != solved ligados a Carregador (meta Item_Ticket)")
    q_tickets_meta = client.build_tickets_abertos_meta_carregador_query()
    print(q_tickets_meta.to_curl(client.base_url, session_token="<SESSION_TOKEN>"))
    print("# forcedisplay: tickets_id(2), date_creation(15)")
    print()

    print("# Transformação para saída do endpoint /lista:")
    print("- status = 'ocupado' se existir ticket ativo; caso contrário 'disponivel'")
    print("- tempo_atribuido = minutos desde 'date_creation' do vínculo até agora")
    print("- ticket_id = 'GLPI-<id>' se houver")
    print("- categoria = nome resolvido de itilcategories_id")
    print("- localizacao = nome resolvido de locations_id")


if __name__ == "__main__":
    main()
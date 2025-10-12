from backend.utils.glpi_client import GLPIClient


def main():
    client = GLPIClient()
    print("# 1) Iniciar sessão")
    print(client.build_init_session_curl())
    print()

    print("# 2) Buscar inventário de Carregadores (para n_total)")
    print(client.build_get_all_items_curl(session_token="<SESSION_TOKEN>"))
    print()

    print("# 3) Identificar ocupados: Tickets abertos ligados a Carregador (meta Item_Ticket)")
    q_tickets_meta = client.build_tickets_abertos_meta_carregador_query()
    print(q_tickets_meta.to_curl(client.base_url, session_token="<SESSION_TOKEN>"))
    print("# Combine com Item_Ticket por items_id para contar carregadores ocupados")
    q_item_ticket = client.build_item_ticket_por_carregador_query(item_id=123)
    print("# Exemplo Item_Ticket para um carregador específico (troque o id):")
    print(q_item_ticket.to_curl(client.base_url, session_token="<SESSION_TOKEN>"))
    print()

    print("# 4) Cálculos das métricas:")
    print("- ocupacao_atual = (n_ocupados / n_total) * 100")
    print("- tempo_medio_ocupado = média(tempo desde date_creation do vínculo)")
    print("- tempo_medio_disponivel = média(intervalos sem ticket por item)")


if __name__ == "__main__":
    main()
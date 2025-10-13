import argparse
from datetime import date, timedelta
from backend.utils.glpi_client import GLPIClient


def default_range_last_30_days():
    end = date.today()
    start = end - timedelta(days=30)
    return start.isoformat(), end.isoformat()


def main():
    parser = argparse.ArgumentParser(description="Imprime requisições GLPI para ranking de carregadores")
    parser.add_argument("--range", type=str, default="0-500", help="Range de paginação para listar carregadores")
    parser.add_argument("--amostra", type=int, default=5, help="Quantidade de carregadores para amostra de vínculos")
    args = parser.parse_args()

    client = GLPIClient()
    print("# 1) Iniciar sessão")
    print(client.build_init_session_curl())
    print()

    print("# 2) Listar carregadores com paginação")
    print(client.build_get_all_items_curl(range_param=args.range, session_token="<SESSION_TOKEN>"))
    print()

    print("# 3) Para cada carregador da amostra, listar vínculos Item_Ticket")
    print("# Exemplo de query para Item_Ticket por carregador (substituir <ID>)")
    example_q = client.build_item_ticket_por_carregador_query(item_id=123, session_token="<SESSION_TOKEN>")
    print(example_q.to_curl(client.base_url, session_token="<SESSION_TOKEN>").replace("123", "<ID>"))
    print()

    print("# Estratégia de ranking:")
    print("- Contar vínculos Item_Ticket por carregador → tickets_atribuidos")
    print("- Ordenar por tickets_atribuidos desc e nome asc (empate)")


if __name__ == "__main__":
    main()
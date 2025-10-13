# GLPIClient Builders (Contrato)

Este documento descreve brevemente os builders mantidos no `GLPIClient`
e suas responsabilidades/assinaturas, para referência da equipe.

## Builders mantidos

- build_item_ticket_por_carregador_query(item_id, session_token=None)
  - Recurso: `Item_Ticket`
  - Critérios: `itemtype == PluginGenericobjectCarregador`, `items_id == item_id`
  - Campos: forcedisplay inclui `id`, `tickets_id`, `items_id`, `date_creation`, `date_mod` (IDs reais resolvidos via listSearchOptions)
  - Uso: listar vínculos `Item_Ticket` de um Carregador específico.

- build_tickets_por_periodo_meta_carregador_query(inicio, fim, session_token=None, date_field_name=None)
  - Recurso: `Ticket`
  - Critérios: meta `Item_Ticket.itemtype == PluginGenericobjectCarregador`, período aplicado em `date_field_name` (`closedate|solvedate|date_mod|date`)
  - Campos: forcedisplay inclui `id`, `status`, `date`, `date_mod`, `closedate`, `solvedate`
  - Uso: buscar tickets por período relacionados a carregadores; para mapear por carregador, ler sub-recurso `Ticket/<id>/Item_Ticket`.

- build_tickets_ativos_meta_por_carregador_query(carregador_id, session_token=None)
  - Recurso: `Ticket`
  - Critérios: meta `Item_Ticket.itemtype == PluginGenericobjectCarregador`, `Item_Ticket.items_id == carregador_id`, status considerados em `GLPI_OCCUPIED_STATUS`
  - Campos: forcedisplay inclui `id`, `name`, `status`, `date`, `date_mod`, `actiontime` (se existir)
  - Uso: identificar tickets “ativos”/que caracterizam ocupação para um carregador.

## Resolução de campos e validação

- Todos os builders usam literais de campos que são resolvidos para IDs reais via `listSearchOptions`.
- A chamada `search(...)` valida os campos com `validate_query_fields` antes do HTTP, evitando erros 400.
- A saída de `search(...)` é consistente: lista ou dict com chave `data`; em caso de validação inválida, retorna `{ data: [], validation_error: ... }`.

## Observabilidade

- `GLPIClient.search(...)` e `list_item_tickets_for_ticket(...)` registram (DEBUG) latência em ms e tamanho da resposta; em erros registram (WARNING) status e exceção.

## Convenções

- `itemtype_carregador` é configurável via `GLPI_ITEMTYPE_CARREGADOR` (padrão: `PluginGenericobjectCarregador`).
- Subentidades (`withsubentities`) habilitadas por padrão via `GLPI_SEARCH_WITH_SUBENTITIES=1`.
- Status “ocupado” configuráveis via `GLPI_OCCUPIED_STATUS` (padrão: `2,3,4`).
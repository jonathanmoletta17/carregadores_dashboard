# Inconsistências Recorrentes — Carregadores Dashboard

Este documento registra erros e comportamentos recorrentes observados ao integrar com a API do GLPI para listar Carregadores e derivar ocupação/ranking.

## Sintomas Observados

- Lista de Carregadores vazia apesar de existir objetos no GLPI.
- `ranking` vazio (`[]`) mesmo com período amplo.
- `qtd_vinculos` igual a `0` e todos os Carregadores marcados como `ocupado=false`.
- Endpoint `/health` retorna `active_entities` diferente do `FORCE_ENTITY_ID` definido.
- Respostas intermitentes ou lentas; timeouts em `/health` e latências altas (ex.: `tempo_consulta_ms` > 10s).

## Causas Raiz Identificadas

1. **Troca de entidade ativa não aplicada no GLPI**
   - O backend tenta alterar a entidade ativa via `changeActiveEntities`, usando `FORCE_ENTITY_ID` quando `GLPI_CHANGE_ENTITY=1`.
   - Em ambientes com permissões restritas, a API não aplica a troca, permanecendo na entidade padrão (ex.: `28`).
   - Quando havia filtro por entidade ativa no código, os Carregadores pertencentes à outra entidade eram descartados e a lista ficava vazia.

2. **Filtro por entidade ativa no backend**
   - Implementação anterior filtrava `entities_id` dos Carregadores contra `getActiveEntities`.
   - Se a sessão do GLPI não estava na entidade correta, o backend descartava itens válidos.
   - Correção: o filtro foi desativado por padrão e pode ser reativado via `FILTER_BY_ACTIVE_ENTITY=1`.

3. **ItemType incorreto para Carregadores**
   - Mudar `GLPI_ITEMTYPE_CARREGADOR` para `Computer` resultou em `403 Forbidden` na API (
     `/apirest.php/Computer?range=...`).
   - O tipo correto é `PluginGenericobjectCarregador` (objeto de plugin GenericObject).

4. **Ranking vazio por ausência de vínculos `Item_Ticket`**
   - O ranking conta vínculos via meta-busca em `Ticket` e inspeção de `Item_Ticket`.
   - Em ambientes sem tickets vinculados aos Carregadores no período consultado, o ranking fica vazio.
   - Também depende de permissões para ler `Item_Ticket` e de `GLPI_SEARCH_WITH_SUBENTITIES=1` para buscar em subentidades.

5. **Latência e timeouts**
   - A listagem faz várias chamadas por item (ex.: rótulo de `Location`, vínculos em `Item_Ticket`, leitura de `Ticket`).
   - Em ambientes com API lenta, isso causa `tempo_consulta_ms` alto e eventuais timeouts nos clientes.

## Pontos do Código Relacionados

- `backend/logic/carregadores_logic.py`
  - `_start_session`: tenta aplicar `changeActiveEntities` quando `GLPI_CHANGE_ENTITY=1` e `FORCE_ENTITY_ID` definido.
  - `get_carregadores`: listagem direta via `GET /<itemtype>`; filtro por entidade ativa está agora opcional via `FILTER_BY_ACTIVE_ENTITY=1`.
  - `get_carregador_tickets_with_session`: deriva ocupação usando `Ticket` + `Item_Ticket` e `GLPI_OCCUPIED_STATUS`.
  - `get_carregadores_ranking`: usa meta-busca em `Ticket` dentro de um período, lendo vínculos via `Item_Ticket`.

- `backend/utils/glpi_client.py`
  - `itemtype_carregador`: obtido de `GLPI_ITEMTYPE_CARREGADOR` (padrão: `PluginGenericobjectCarregador`).
  - `search`: inclui `withsubentities=1` quando `GLPI_SEARCH_WITH_SUBENTITIES=1` (padrão ativado).
  - Builders de query para `Item_Ticket` e `Ticket` com resolução dinâmica de IDs via `listSearchOptions`.

## Configuração Recomendada

- `GLPI_ITEMTYPE_CARREGADOR=PluginGenericobjectCarregador`
- `GLPI_CHANGE_ENTITY=1` e `FORCE_ENTITY_ID=<entidade onde os Carregadores existem>`
- `FILTER_BY_ACTIVE_ENTITY=0` (padrão) para não descartar itens caso a troca de entidade não seja aplicada.
- `GLPI_SEARCH_WITH_SUBENTITIES=1` para que buscas alcancem subentidades.
- `GLPI_OCCUPIED_STATUS=1,2,3,4` se “Novo” também contar como ocupado; caso contrário, use `2,3,4`.

## Procedimento de Diagnóstico

1. Validar sessões e entidades ativas:
   - `GET /health` → conferir `active_entities`, `qtd_carregadores`, `glpi_itemtype_carregador`.
2. Validar listagem direta de Carregadores:
   - `GET /carregadores/` → confirmar que itens aparecem e latência está aceitável.
3. Validar ranking com período amplo:
   - `GET /carregadores/ranking?inicio=2020-01-01&fim=2025-12-31&date_field_name=date_mod`.
4. Diagnóstico GLPI (scripts):
   - `scripts/run_glpi_validation.py` com envs (`API_URL`, `APP_TOKEN`, `USER_TOKEN`, `GLPI_ITEMTYPE_CARREGADOR`, `FORCE_ENTITY_ID`, `GLPI_CHANGE_ENTITY`).
   - Verificar “Total vínculos” e permissões.

## Ações Corretivas e Workarounds

- Desativar filtro por entidades (`FILTER_BY_ACTIVE_ENTITY=0`) quando a troca de entidade ativa não funcionar.
- Manter `GLPI_ITEMTYPE_CARREGADOR` como `PluginGenericobjectCarregador` para evitar `403`.
- Aumentar `TimeoutSec` do cliente (frontend/diagnóstico) quando `tempo_consulta_ms` for alto.
- Se o ranking precisa aparecer, criar/validar vínculos `Item_Ticket` para os Carregadores no período desejado.

## Observações de Performance

- O cálculo de ocupação faz múltiplas chamadas por item; considerar cache leve de rótulos e vínculos quando necessário.
- Latência típica observada: `tempo_consulta_ms` entre 2–15s dependendo do ambiente.

---

Última atualização: registrada após reproduzir ambiente com `active_entities=[28,28]`, `FORCE_ENTITY_ID=1`, itemtype `PluginGenericobjectCarregador`, listagem com 5 itens e `ranking=[]`.
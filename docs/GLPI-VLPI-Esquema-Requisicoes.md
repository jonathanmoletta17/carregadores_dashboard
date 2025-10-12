# Dashboard de Carregadores — Esquema de Requisições (GLPI)

Este documento consolida as métricas, endpoints e o mapeamento de dados necessários para alimentar o Dashboard de Carregadores a partir do GLPI, servindo de referência para integrações, script-tests e demais IAs envolvidas no projeto (incluindo o Dashboard de Manutenção).

## Visão Geral
- Base do backend: `/api/v1`.
- Endpoints do domínio `carregadores`:
  - `GET /api/v1/carregadores/stats`
  - `GET /api/v1/carregadores/ranking?inicio=YYYY-MM-DD&fim=YYYY-MM-DD`
  - `GET /api/v1/carregadores/lista`
- Foco de dados: GLPI (o termo "VLPI" mencionado no contexto se refere ao GLPI). Não há menções a PAS no código atual.

## Tipos e Modelos Esperados
```ts
// ChargerStats
{
  ocupacao_atual: number;              // percentual
  tempo_medio_ocupado: number;         // minutos
  tempo_medio_disponivel: number;      // minutos
}

// TechnicianRankingItem
{
  tecnico: string;                     // nome do técnico
  tickets_atribuidos: number;          // quantidade de tickets no período
}

// ChargerItem
{
  nome: string;                        // nome do carregador
  status: 'ocupado' | 'disponivel';    // estado atual
  localizacao: string;                 // nome da localização
  tempo_atribuido: number | null;      // minutos desde atribuição do ticket
  ticket_id: string | null;            // id legível do ticket (ex.: GLPI-123)
  categoria: string | null;            // nome da categoria do ticket
}
```

## Endpoints (Backend)
### `GET /api/v1/carregadores/stats`
- Sem parâmetros.
- Retorna: `ChargerStats`.

### `GET /api/v1/carregadores/ranking?inicio&fim`
- Parâmetros: `inicio`, `fim` (`YYYY-MM-DD`).
- Retorna: `TechnicianRankingItem[]`.

### `GET /api/v1/carregadores/lista`
- Sem parâmetros.
- Retorna: `ChargerItem[]`.

## Mapeamento para GLPI
### Autenticação
- `GET /apirest.php/initSession` usando cabeçalhos `Authorization: user_token <token>` e `App-Token: <app_token>`.
- Usar `Session-Token` nos headers das requisições seguintes.

### Itemtype Carregador
- Itemtype oficial: `PluginGenericobjectCarregador`.
- Descobrir campos pesquisáveis: `GET /apirest.php/listSearchOptions/PluginGenericobjectCarregador`.
- Listar todos os itens: `GET /apirest.php/PluginGenericobjectCarregador?range=0-999[&only_id=1]`.

### Recursos relevantes
- `Ticket`: fonte para ranking, ocupação e tempos de carregadores.
- `Location`: resolver `locations_id` em nome de localização.
- Entidade de inventário do Carregador (pode ser um tipo custom ou um item padrão no GLPI): lista base de carregadores (`id`, `name`, `locations_id`).

### Ranking de Técnicos
1. `GET /apirest.php/search/Ticket` com critérios:
   - Data no período `[inicio, fim]` (usar campo de abertura ou de atribuição conforme regra local).
   - Status: abertos/fechados conforme regra de negócio.
   - Categorias relevantes à manutenção dos carregadores (ex.: “Manutenção”, “Atendimento”, “Transporte”, “Movimentação”).
2. `forcedisplay`: `id`, `users_id_assign`, `name`, `itilcategories_id`, `date`, `closedate`.
3. Agregar por `users_id_assign` e contar → `tickets_atribuidos`.
4. Resolver `users_id_assign` → nome do técnico (`GET /apirest.php/User/<id>` ou incluir nome no `search`).

### Lista de Carregadores
1. Inventário: `GET /apirest.php/PluginGenericobjectCarregador?range=0-999` para obter `id`, `name`, `locations_id`.
2. Para filtros: `GET /apirest.php/search/PluginGenericobjectCarregador?criteria[...]=...&forcedisplay[0]=1&forcedisplay[1]=2`.
3. Para cada carregador:
   - Preferencial: se existir campo custom em `Ticket` para Carregador (via plugin fields), filtrar diretamente por esse campo (`equals <carregador_id>`), e `STATUS != solved`.
   - Alternativo: ler vínculos em `Item_Ticket` filtrando `itemtype=PluginGenericobjectCarregador` e `items_id=<ID>`; usar meta em `Ticket` quando aplicável.
   - Se existir ticket aberto vinculado:
     - `status = 'ocupado'`
     - `ticket_id` = id legível (ex.: prefixo `GLPI-<id>`)
     - `categoria` = nome de `itilcategories_id`
     - `tempo_atribuido` = minutos desde `date_creation` do vínculo até agora
   - Se não existir:
     - `status = 'disponivel'`
     - `ticket_id = null`, `categoria = null`, `tempo_atribuido = null`
4. Resolver localização: `GET /apirest.php/Location/<id>` ou via `forcedisplay`.

### Estatísticas de Carregadores
- `ocupacao_atual = (n_ocupados / n_total) * 100`.
- `tempo_medio_ocupado = média(tempo_atribuido | carregadores ocupados)`.
- `tempo_medio_disponivel = média(intervalos sem ticket por carregador)` — usar histórico de `Ticket` (ex.: diferença entre `closedate` e próxima `date`).

## Transformações e Convenções
- Datas de entrada: `inicio`/`fim` em `YYYY-MM-DD`; converter para ISO com limites do dia (`T00:00:00Z` e `T23:59:59Z`).
- Técnicos: retornar nome completo; o frontend já formata nome curto.
- IDs de tickets: retornar legível (`GLPI-<id>`), manter id bruto internamente para joins.
- Categorias e localizações: resolver IDs para nomes.
- Status:
  - `ocupado` → existe ticket ativo vinculado ao item.
  - `disponivel` → nenhum ticket ativo vinculado.

## Exemplos de Payload
### Stats
```json
{ "ocupacao_atual": 67, "tempo_medio_ocupado": 42, "tempo_medio_disponivel": 18 }
```

### Ranking
```json
[
  { "tecnico": "Ana Paula Souza", "tickets_atribuidos": 24 },
  { "tecnico": "Bruno Lima", "tickets_atribuidos": 19 }
]
```

### Lista de Carregadores
```json
[
  {
    "nome": "Carregador A1",
    "status": "ocupado",
    "localizacao": "Garagem 1",
    "tempo_atribuido": 35,
    "ticket_id": "GLPI-10234",
    "categoria": "Manutenção"
  },
  {
    "nome": "Carregador B1",
    "status": "disponivel",
    "localizacao": "Garagem 2",
    "tempo_atribuido": null,
    "ticket_id": null,
    "categoria": null
  }
]
```

## Plano de Script-Tests (Backend)
### Stats
- Simular inventário com `N` carregadores e `M` tickets ativos; validar `ocupacao_atual = M/N*100`.
- Validar `tempo_medio_ocupado` e `tempo_medio_disponivel` com cenários de borda (sem tickets; todos ativos).

### Ranking
- Injetar tickets com `users_id_assign` e datas no período; validar agregação por técnico.
- Garantir que técnicos sem tickets no período não apareçam.

### Lista
- Validar resolução de `localizacao`, `categoria` e `status` via relacionamento com tickets.
- Validar `tempo_atribuido` como diferença em minutos entre `now` e `assign_date`/`date` do ticket.

## Observações e Restrições
- Performance: preferir `search` com `forcedisplay` para reduzir joins e latência.
- Consistência: usar sempre os mesmos campos de datas para cálculos (para disponibilidade, usar `date_creation` do `Item_Ticket`).
- Ambiente:
  - Frontend usa `VITE_API_BASE_URL` (default `http://localhost:8000`).
  - Backend expõe `/api/v1` e tem CORS para `localhost:5001` e `localhost:5173`.

## Próximos Passos
- Implementar cliente GLPI no backend (sessão, busca, resoluções de ID→nome).
- Escrever script-tests cobrindo ranking, lista e stats com dados sintéticos.
- Definir claramente qual entidade no GLPI representa “Carregador” e seus campos.

## Como executar os scripts-tests
- Pré-requisitos: Python 3.11+, variáveis de ambiente opcionais para GLPI (`GLPI_BASE_URL`, `GLPI_APP_TOKEN`, `GLPI_USER_TOKEN`, `GLPI_ITEMTYPE_CARREGADOR`).
- Comandos:
  - `python backend/scripts/test_ranking_queries.py --inicio 2025-09-01 --fim 2025-09-30`
  - `python backend/scripts/test_lista_queries.py`
  - `python backend/scripts/test_stats_queries.py`
- O output mostra cURLs e estrutura de consultas que devem ser feitas ao GLPI. Substitua `<SESSION_TOKEN>` após iniciar sessão com o cURL de `initSession`.

## Roteiro de Validação e Evidências
- Preparar ambiente
  - Confirmar API ativada e itemtype `PluginGenericobjectCarregador` criado.
  - Ajustar `backend/.env.local` (especialmente `GLPI_ITEMTYPE_CARREGADOR`).
  - Garantir `App-Token` e `User-Token` válidos.
- Iniciar sessão
  - Rodar um script de teste (ex.: `python backend/scripts/test_ranking_queries.py --inicio 2025-09-01 --fim 2025-09-30`).
  - Copiar e executar o cURL de `initSession`; armazenar `Session-Token`.
  - Substituir `<SESSION_TOKEN>` nas demais requisições.
- Verificar `listSearchOptions`
  - Executar `GET /apirest.php/listSearchOptions/PluginGenericobjectCarregador`.
  - Anotar IDs de campos (ex.: `id`, `name`, `itemtype`, `items_id`).
  - Documentar os IDs e como cada campo é usado nas buscas.
- Validar listagem de Carregadores
  - `GET /apirest.php/PluginGenericobjectCarregador?range=0-999`.
  - Verificar se registros correspondem aos carregadores cadastrados.
  - Repetir com `&only_id=1`; documentar a diferença.
- Testar busca por nome
  - `GET /apirest.php/search/PluginGenericobjectCarregador` com `criteria[0][field]=<ID_NAME>`, `searchtype=contains`, `value=<termo>`.
  - Documentar critérios e `forcedisplay` usados.
- Consultar vínculos `Item_Ticket`
  - `GET /apirest.php/search/Item_Ticket` filtrando `itemtype=PluginGenericobjectCarregador` e `items_id=<ID>`.
  - Confirmar colunas como `date_creation` (início da ocupação).
  - Descrever como medir tempo ocupado e identificar status.
- Testar meta-consultas em `Ticket`
  - `GET /apirest.php/search/Ticket` com `criteria[][meta]=true`, `criteria[][itemtype]=Item_Ticket`, `STATUS != solved`.
  - Verificar que lista inclui apenas tickets abertos vinculados a carregadores; observar `tickets_id` e `date_creation`.
  - Testar outros status (pendente, resolvido) e documentar filtros.
- Documentar descobertas
  - Para cada execução, registrar:
    - Endpoint chamado (com parâmetros).
    - Campos e IDs utilizados (conforme `listSearchOptions`).
    - Exemplo de resposta (trecho JSON ou colunas relevantes).
    - Comportamento observado (paginações, erros, latência).
  - Atualizar este arquivo com exemplos e quando usar critérios simples vs meta.
  - Incluir seção com a lógica de ocupação e cálculo de média.

### Critérios Simples vs Meta
- Simples (`search/:itemtype`):
  - Útil para filtros diretos sobre o próprio item (ex.: nome, localização).
  - Menos custo de processamento, ideal para listagens e buscas específicas do itemtype.
- Meta (`search/Ticket` com `criteria[][meta]=true` e `itemtype=Item_Ticket`):
  - Necessário para relacionar tickets aos carregadores sem resolver manualmente joins.
  - Útil para disponibilidade (tickets abertos), tempos de ocupação e relatórios.

### Disponibilidade e Ocupação
- `ocupado`:
  - Existe ticket aberto vinculado ao carregador.
  - Tempo atribuído: diferença em minutos entre `now` e `date_creation` do vínculo em `Item_Ticket`.
- `disponivel`:
  - Nenhum ticket aberto vinculado ao carregador.
- `ocupacao_atual`:
  - Fórmula: `(n_ocupados / n_total) * 100`.
  - `n_total`: total de registros de `PluginGenericobjectCarregador`.
  - `n_ocupados`: número de carregadores com ticket aberto identificado via meta-consulta.
- Tempo médio:
  - `tempo_medio_ocupado`: média dos tempos atribuídos dos ocupados.
  - `tempo_medio_disponivel`: média dos intervalos sem ticket por item (usar histórico de `Ticket` se necessário).

### Paginação
- Usar `range=offset-limit` em GET e `search`.
- Iterar `range` (ex.: `0-99`, `100-199`, ...) para coleções grandes.
- Quando possível, usar `forcedisplay` para retornar apenas colunas necessárias.

## Próximos Passos
- Integrar as requisições ao frontend com o cliente GLPI.
- Criar utilitários no cliente para facilitar paginação e meta-consultas.
- Revisar permissões no GLPI para garantir acesso de leitura aos objetos Carregador e Tickets.
### Recuperar campo “Carregador” no Ticket (plugin fields)
- Descobrir o ID do campo: `GET /apirest.php/listSearchOptions/Ticket` e procurar por `table=glpi_plugin_fields_ticketcarregadors` e `field=plugin_genericobject_carregadors_id_carregadorfield`.
- Consultar tickets ligados a um carregador específico:
  - `GET /apirest.php/search/Ticket?criteria[0][field]=<ID_CAMPO_CUSTOM>&criteria[0][searchtype]=equals&criteria[0][value]=<CARREGADOR_ID>&criteria[1][field]=12&criteria[1][searchtype]=notequals&criteria[1][value]=solved&forcedisplay[0]=2&forcedisplay[1]=1&forcedisplay[2]=<ID_CAMPO_CUSTOM>&forcedisplay[3]=12`
  - Substituir `<ID_CAMPO_CUSTOM>` pelo valor encontrado no `listSearchOptions` (ex.: `76668`).
  - `forcedisplay`: incluir pelo menos `id (2)`, `name (1)`, `status (12)` e o campo custom.

Observação: se o campo custom estiver ausente ou vazio, use o caminho alternativo via `Item_Ticket` ou `meta` em `Ticket`.
# Evidências GLPI — Carregadores

Gerado em: 2025-10-10T21:39:37.821565

## Ambiente
```json
{
  "base_url": "http://10.72.30.39/sis/apirest.php",
  "itemtype_carregador": "PluginGenericobjectCarregador"
}
```

## Sessão
```json
{
  "session_token": "<redactado>"
}
```

## listSearchOptions (Carregador)
```json
{
  "1": {
    "name": "Nome",
    "table": "glpi_plugin_genericobject_carregadors",
    "field": "name",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "PluginGenericobjectCarregador.name"
  },
  "2": {
    "name": "ID",
    "table": "glpi_plugin_genericobject_carregadors",
    "field": "id",
    "datatype": "integer",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals"
    ],
    "uid": "PluginGenericobjectCarregador.id"
  },
  "3": {
    "name": "Localização",
    "table": "glpi_locations",
    "field": "completename",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "PluginGenericobjectCarregador.Location.completename"
  },
  "16": {
    "name": "Comentários",
    "table": "glpi_plugin_genericobject_carregadors",
    "field": "comment",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.comment"
  },
  "17": {
    "name": "Associável a um chamado",
    "table": "glpi_plugin_genericobject_carregadors",
    "field": "is_helpdesk_visible",
    "datatype": "bool",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.is_helpdesk_visible"
  },
  "19": {
    "name": "Última atualização",
    "table": "glpi_plugin_genericobject_carregadors",
    "field": "date_mod",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.date_mod"
  },
  "80": {
    "name": "Entidade",
    "table": "glpi_entities",
    "field": "completename",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "PluginGenericobjectCarregador.Entity.completename"
  },
  "86": {
    "name": "Entidades filhas",
    "table": "glpi_plugin_genericobject_carregadors",
    "field": "is_recursive",
    "datatype": "bool",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.is_recursive"
  },
  "91": {
    "name": "Número do prédio",
    "table": "glpi_locations",
    "field": "building",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.building"
  },
  "92": {
    "name": "Número da sala",
    "table": "glpi_locations",
    "field": "room",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.room"
  },
  "93": {
    "name": "Comentários da localização",
    "table": "glpi_locations",
    "field": "comment",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.comment"
  },
  "101": {
    "name": "Endereço",
    "table": "glpi_locations",
    "field": "address",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.address"
  },
  "102": {
    "name": "Código postal",
    "table": "glpi_locations",
    "field": "postcode",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.postcode"
  },
  "103": {
    "name": "Cidade",
    "table": "glpi_locations",
    "field": "town",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.town"
  },
  "104": {
    "name": "Estado",
    "table": "glpi_locations",
    "field": "state",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.state"
  },
  "105": {
    "name": "País",
    "table": "glpi_locations",
    "field": "country",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.country"
  },
  "121": {
    "name": "Data de criação",
    "table": "glpi_plugin_genericobject_carregadors",
    "field": "date_creation",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.date_creation"
  },
  "122": {
    "name": "Localização de item",
    "table": "glpi_locations",
    "field": "completename",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "PluginGenericobjectCarregador.Location.completename"
  },
  "123": {
    "name": "Usuário",
    "table": "glpi_users",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "PluginGenericobjectCarregador.User.name"
  },
  "124": {
    "name": "TCO",
    "table": "glpi_plugin_genericobject_carregadors",
    "field": "ticket_tco",
    "datatype": "decimal(20,4)",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.ticket_tco"
  },
  "998": {
    "name": "Latitude",
    "table": "glpi_locations",
    "field": "latitude",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.latitude"
  },
  "999": {
    "name": "Longitude",
    "table": "glpi_locations",
    "field": "longitude",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Location.longitude"
  },
  "common": {
    "name": "Características"
  },
  "tracking": "Assistência",
  "60": {
    "name": "Número de chamados",
    "table": "glpi_tickets",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Item_Ticket.Ticket.id"
  },
  "140": {
    "name": "Número de problemas",
    "table": "glpi_problems",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "PluginGenericobjectCarregador.Item_Problem.Problem.id"
  }
}
```

## Mapeamento de Campos
```json
{}
```

## GET Itens (amostra)
```json
[
  {
    "id": 1,
    "is_deleted": 0,
    "entities_id": 1,
    "is_recursive": 1,
    "name": "Carregador 1",
    "comment": "",
    "is_helpdesk_visible": 1,
    "date_mod": "2025-09-16 14:36:04",
    "date_creation": "2025-09-16 14:36:04",
    "locations_id": 37,
    "users_id": 0,
    "ticket_tco": "0.0000",
    "links": [
      {
        "rel": "Entity",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/Entity/1"
      },
      {
        "rel": "Location",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/Location/37"
      },
      {
        "rel": "ReservationItem",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/PluginGenericobjectCarregador/1/ReservationItem/"
      },
      {
        "rel": "Item_Ticket",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/PluginGenericobjectCarregador/1/Item_Ticket/"
      },
      {
        "rel": "Item_Project",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/PluginGenericobjectCarregador/1/Item_Project/"
      }
    ]
  },
  {
    "id": 2,
    "is_deleted": 0,
    "entities_id": 1,
    "is_recursive": 1,
    "name": "Carregador 2",
    "comment": "",
    "is_helpdesk_visible": 1,
    "date_mod": "2025-09-16 14:36:26",
    "date_creation": "2025-09-16 14:36:26",
    "locations_id": 37,
    "users_id": 0,
    "ticket_tco": "0.0000",
    "links": [
      {
        "rel": "Entity",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/Entity/1"
      },
      {
        "rel": "Location",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/Location/37"
      },
      {
        "rel": "ReservationItem",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/PluginGenericobjectCarregador/2/ReservationItem/"
      },
      {
        "rel": "Item_Ticket",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/PluginGenericobjectCarregador/2/Item_Ticket/"
      },
      {
        "rel": "Item_Project",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/PluginGenericobjectCarregador/2/Item_Project/"
      }
    ]
  },
  {
    "id": 3,
    "is_deleted": 0,
    "entities_id": 1,
    "is_recursive": 1,
    "name": "Carregador 3",
    "comment": "",
    "is_helpdesk_visible": 1,
    "date_mod": "2025-09-16 14:36:52",
    "date_creation": "2025-09-16 14:36:52",
    "locations_id": 37,
    "users_id": 0,
    "ticket_tco": "0.0000",
    "links": [
      {
        "rel": "Entity",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/Entity/1"
      },
      {
        "rel": "Location",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/Location/37"
      },
      {
        "rel": "ReservationItem",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/PluginGenericobjectCarregador/3/ReservationItem/"
      },
      {
        "rel": "Item_Ticket",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/PluginGenericobjectCarregador/3/Item_Ticket/"
      },
      {
        "rel": "Item_Project",
        "href": "http://cau.ppiratini.intra.rs.gov.br/sis/front/apirest.php/PluginGenericobjectCarregador/3/Item_Project/"
      }
    ]
  }
]
```

## listSearchOptions (Item_Ticket)
```json
{
  "3": {
    "name": "Chamado",
    "table": "glpi_items_tickets",
    "field": "tickets_id",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Item_Ticket.tickets_id"
  },
  "13": {
    "name": "Elementos associados",
    "table": "glpi_items_tickets",
    "field": "items_id",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Item_Ticket.items_id"
  },
  "131": {
    "name": "Tipos de itens associados",
    "table": "glpi_items_tickets",
    "field": "itemtype",
    "datatype": "itemtypename",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals"
    ],
    "uid": "Item_Ticket.itemtype"
  }
}
```

## listSearchOptions (Ticket)
```json
{
  "common": {
    "name": "Características"
  },
  "1": {
    "name": "Título",
    "table": "glpi_tickets",
    "field": "name",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.name"
  },
  "21": {
    "name": "Descrição",
    "table": "glpi_tickets",
    "field": "content",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.content"
  },
  "2": {
    "name": "ID",
    "table": "glpi_tickets",
    "field": "id",
    "datatype": "number",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.id"
  },
  "12": {
    "name": "Status",
    "table": "glpi_tickets",
    "field": "status",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.status"
  },
  "10": {
    "name": "Urgência",
    "table": "glpi_tickets",
    "field": "urgency",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.urgency"
  },
  "11": {
    "name": "Impacto",
    "table": "glpi_tickets",
    "field": "impact",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.impact"
  },
  "3": {
    "name": "Prioridade",
    "table": "glpi_tickets",
    "field": "priority",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.priority"
  },
  "15": {
    "name": "Data de abertura",
    "table": "glpi_tickets",
    "field": "date",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.date"
  },
  "16": {
    "name": "Data de fechamento",
    "table": "glpi_tickets",
    "field": "closedate",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.closedate"
  },
  "18": {
    "name": "Tempo para solução",
    "table": "glpi_tickets",
    "field": "time_to_resolve",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.time_to_resolve"
  },
  "151": {
    "name": "Tempo para solução + Progresso",
    "table": "glpi_tickets",
    "field": "time_to_resolve",
    "datatype": "",
    "nosearch": true,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.time_to_resolve"
  },
  "82": {
    "name": "Tempo para resolver excedido",
    "table": "glpi_tickets",
    "field": "is_late",
    "datatype": "bool",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.is_late"
  },
  "17": {
    "name": "Data da solução",
    "table": "glpi_tickets",
    "field": "solvedate",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.solvedate"
  },
  "19": {
    "name": "Última atualização",
    "table": "glpi_tickets",
    "field": "date_mod",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.date_mod"
  },
  "7": {
    "name": "Categoria",
    "table": "glpi_itilcategories",
    "field": "completename",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "Ticket.ITILCategory.completename"
  },
  "80": {
    "name": "Entidade",
    "table": "glpi_entities",
    "field": "completename",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "Ticket.Entity.completename"
  },
  "45": {
    "name": "Duração total",
    "table": "glpi_tickets",
    "field": "actiontime",
    "datatype": "timestamp",
    "nosearch": true,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.actiontime"
  },
  "64": {
    "name": "Última edição por",
    "table": "glpi_users",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.users_id_lastupdater.User.name"
  },
  "142": {
    "name": "Documentos",
    "table": "glpi_documents",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": true,
    "nodisplay": true,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.Document_Item.Document.name"
  },
  "400": {
    "name": "Motivo de pendência",
    "table": "glpi_pendingreasons",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals"
    ],
    "uid": "Ticket.PendingReason_Item.PendingReason.name"
  },
  "155": {
    "name": "Tempo para atendimento",
    "table": "glpi_tickets",
    "field": "time_to_own",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.time_to_own"
  },
  "158": {
    "name": "Tempo para atendimento + Progresso",
    "table": "glpi_tickets",
    "field": "time_to_own",
    "datatype": "",
    "nosearch": true,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.time_to_own"
  },
  "159": {
    "name": "Tempo para adquirir excedido",
    "table": "glpi_tickets",
    "field": "is_late",
    "datatype": "bool",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.is_late"
  },
  "180": {
    "name": "Tempo interno para solução",
    "table": "glpi_tickets",
    "field": "internal_time_to_resolve",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.internal_time_to_resolve"
  },
  "181": {
    "name": "Tempo interno para solução + Progresso",
    "table": "glpi_tickets",
    "field": "internal_time_to_resolve",
    "datatype": "",
    "nosearch": true,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.internal_time_to_resolve"
  },
  "182": {
    "name": "Tempo interno para resolver excedido",
    "table": "glpi_tickets",
    "field": "is_late",
    "datatype": "bool",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.is_late"
  },
  "185": {
    "name": "Tempo interno para atendimento",
    "table": "glpi_tickets",
    "field": "internal_time_to_own",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.internal_time_to_own"
  },
  "186": {
    "name": "Tempo interno para atendimento + Progresso",
    "table": "glpi_tickets",
    "field": "internal_time_to_own",
    "datatype": "",
    "nosearch": true,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.internal_time_to_own"
  },
  "187": {
    "name": "Tempo interno para possuir excedido",
    "table": "glpi_tickets",
    "field": "is_late",
    "datatype": "bool",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.is_late"
  },
  "188": {
    "name": "Próximo nível de escalonamento",
    "table": "glpi_tickets",
    "field": "next_escalation_level",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.next_escalation_level"
  },
  "14": {
    "name": "Tipo",
    "table": "glpi_tickets",
    "field": "type",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.type"
  },
  "13": {
    "name": "Elementos associados",
    "table": "glpi_items_tickets",
    "field": "items_id",
    "datatype": "specific",
    "nosearch": true,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Item_Ticket.items_id"
  },
  "131": {
    "name": "Tipos de itens associados",
    "table": "glpi_items_tickets",
    "field": "itemtype",
    "datatype": "itemtypename",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals"
    ],
    "uid": "Ticket.Item_Ticket.itemtype"
  },
  "9": {
    "name": "Origem da requisição",
    "table": "glpi_requesttypes",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.RequestType.name"
  },
  "83": {
    "name": "Localização",
    "table": "glpi_locations",
    "field": "completename",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "Ticket.Location.completename"
  },
  "101": {
    "name": "Endereço",
    "table": "glpi_locations",
    "field": "address",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.address"
  },
  "102": {
    "name": "Código postal",
    "table": "glpi_locations",
    "field": "postcode",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.postcode"
  },
  "103": {
    "name": "Cidade",
    "table": "glpi_locations",
    "field": "town",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.town"
  },
  "104": {
    "name": "Estado",
    "table": "glpi_locations",
    "field": "state",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.state"
  },
  "105": {
    "name": "País",
    "table": "glpi_locations",
    "field": "country",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.country"
  },
  "84": {
    "name": "Número do prédio",
    "table": "glpi_locations",
    "field": "building",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.building"
  },
  "85": {
    "name": "Número da sala",
    "table": "glpi_locations",
    "field": "room",
    "datatype": "string",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.room"
  },
  "86": {
    "name": "Comentários da localização",
    "table": "glpi_locations",
    "field": "comment",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.comment"
  },
  "998": {
    "name": "Latitude",
    "table": "glpi_locations",
    "field": "latitude",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.latitude"
  },
  "999": {
    "name": "Longitude",
    "table": "glpi_locations",
    "field": "longitude",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Location.longitude"
  },
  "requester": {
    "name": "Requerente"
  },
  "4": {
    "name": "Requerente",
    "table": "glpi_users",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.Ticket_User.User.name"
  },
  "71": {
    "name": "Grupo requerente",
    "table": "glpi_groups",
    "field": "completename",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "Ticket.Group_Ticket.Group.completename"
  },
  "22": {
    "name": "Autor",
    "table": "glpi_users",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.users_id_recipient.User.name"
  },
  "observer": {
    "name": "Observador"
  },
  "66": {
    "name": "Observador",
    "table": "glpi_users",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.Ticket_User.User.name"
  },
  "65": {
    "name": "Grupo observador",
    "table": "glpi_groups",
    "field": "completename",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "Ticket.Group_Ticket.Group.completename"
  },
  "assign": {
    "name": "Atribuído"
  },
  "5": {
    "name": "Técnico",
    "table": "glpi_users",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.Ticket_User.User.name"
  },
  "6": {
    "name": "Atribuído a um fornecedor",
    "table": "glpi_suppliers",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.Supplier_Ticket.Supplier.name"
  },
  "8": {
    "name": "Grupo técnico",
    "table": "glpi_groups",
    "field": "completename",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "Ticket.Group_Ticket.Group.completename"
  },
  "notification": {
    "name": "Notificações"
  },
  "35": {
    "name": "Acompanhamento por e-mail",
    "table": "glpi_tickets_users",
    "field": "use_notification",
    "datatype": "bool",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Ticket_User.use_notification"
  },
  "34": {
    "name": "E-mail para o acompanhamento",
    "table": "glpi_tickets_users",
    "field": "alternative_email",
    "datatype": "email",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Ticket_User.alternative_email"
  },
  "sla": {
    "name": "SLAs"
  },
  "37": {
    "name": "SLAs&nbsp;Tempo para atendimento",
    "table": "glpi_slas",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.SLA.name"
  },
  "30": {
    "name": "SLAs&nbsp;Tempo para solução",
    "table": "glpi_slas",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.SLA.name"
  },
  "32": {
    "name": "SLAs&nbsp;Nível de escalação",
    "table": "glpi_slalevels",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.SlaLevel_Ticket.SlaLevel.name"
  },
  "ola": {
    "name": "OLA"
  },
  "190": {
    "name": "OLA&nbsp;Tempo interno para atendimento",
    "table": "glpi_olas",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.OLA.name"
  },
  "191": {
    "name": "OLA&nbsp;Tempo interno para solução",
    "table": "glpi_olas",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.OLA.name"
  },
  "192": {
    "name": "OLA&nbsp;Nível de escalação",
    "table": "glpi_olalevels",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.OlaLevel_Ticket.OlaLevel.name"
  },
  "validation": {
    "name": "Aprovação"
  },
  "51": {
    "name": "Um mínimo de validação é necessária",
    "table": "glpi_tickets",
    "field": "validation_percent",
    "datatype": "number",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.validation_percent"
  },
  "52": {
    "name": "Aprovação",
    "table": "glpi_tickets",
    "field": "global_validation",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.global_validation"
  },
  "53": {
    "name": "Comentários da requisição",
    "table": "glpi_ticketvalidations",
    "field": "comment_submission",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketValidation.comment_submission"
  },
  "54": {
    "name": "Comentários da validação",
    "table": "glpi_ticketvalidations",
    "field": "comment_validation",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketValidation.comment_validation"
  },
  "55": {
    "name": "Status de aprovação",
    "table": "glpi_ticketvalidations",
    "field": "status",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.TicketValidation.status"
  },
  "56": {
    "name": "Data da requisição",
    "table": "glpi_ticketvalidations",
    "field": "submission_date",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketValidation.submission_date"
  },
  "57": {
    "name": "Data da validação",
    "table": "glpi_ticketvalidations",
    "field": "validation_date",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketValidation.validation_date"
  },
  "58": {
    "name": "Requerente",
    "table": "glpi_users",
    "field": "name",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.TicketValidation.User.name"
  },
  "59": {
    "name": "Aprovador",
    "table": "glpi_users",
    "field": "name",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.users_id_validate.TicketValidation.User.name"
  },
  "satisfaction": {
    "name": "Pesquisa de satisfação"
  },
  "31": {
    "name": "Tipo",
    "table": "glpi_ticketsatisfactions",
    "field": "type",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals"
    ],
    "uid": "Ticket.TicketSatisfaction.type"
  },
  "60": {
    "name": "Data de criação",
    "table": "glpi_ticketsatisfactions",
    "field": "date_begin",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketSatisfaction.date_begin"
  },
  "61": {
    "name": "Data de resposta",
    "table": "glpi_ticketsatisfactions",
    "field": "date_answered",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketSatisfaction.date_answered"
  },
  "62": {
    "name": "Satisfação",
    "table": "glpi_ticketsatisfactions",
    "field": "satisfaction",
    "datatype": "number",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketSatisfaction.satisfaction"
  },
  "63": {
    "name": "Comentários",
    "table": "glpi_ticketsatisfactions",
    "field": "comment",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketSatisfaction.comment"
  },
  "followup": {
    "name": "Acompanhamentos"
  },
  "25": {
    "name": "Descrição",
    "table": "glpi_itilfollowups",
    "field": "content",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.ITILFollowup.content"
  },
  "36": {
    "name": "Data",
    "table": "glpi_itilfollowups",
    "field": "date",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.ITILFollowup.date"
  },
  "27": {
    "name": "Número de acompanhamentos",
    "table": "glpi_itilfollowups",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.ITILFollowup.id"
  },
  "29": {
    "name": "Origem da requisição",
    "table": "glpi_requesttypes",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.ITILFollowup.RequestType.name"
  },
  "91": {
    "name": "Acompanhamento privado",
    "table": "glpi_itilfollowups",
    "field": "is_private",
    "datatype": "bool",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.ITILFollowup.is_private"
  },
  "93": {
    "name": "Autor",
    "table": "glpi_users",
    "field": "name",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.ITILFollowup.User.name"
  },
  "task": {
    "name": "Tarefas"
  },
  "26": {
    "name": "Descrição",
    "table": "glpi_tickettasks",
    "field": "content",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketTask.content"
  },
  "28": {
    "name": "Número de tarefas",
    "table": "glpi_tickettasks",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketTask.id"
  },
  "20": {
    "name": "Categoria",
    "table": "glpi_taskcategories",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "Ticket.TicketTask.TaskCategory.name"
  },
  "92": {
    "name": "Chamado privado",
    "table": "glpi_tickettasks",
    "field": "is_private",
    "datatype": "bool",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketTask.is_private"
  },
  "94": {
    "name": "Autor",
    "table": "glpi_users",
    "field": "name",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.TicketTask.User.name"
  },
  "95": {
    "name": "Técnico encarregado",
    "table": "glpi_users",
    "field": "name",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.users_id_tech.TicketTask.User.name"
  },
  "112": {
    "name": "Grupo encarregado",
    "table": "glpi_groups",
    "field": "completename",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals",
      "under",
      "notunder"
    ],
    "uid": "Ticket.groups_id_tech.TicketTask.Group.completename"
  },
  "96": {
    "name": "Duração",
    "table": "glpi_tickettasks",
    "field": "actiontime",
    "datatype": "timestamp",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketTask.actiontime"
  },
  "97": {
    "name": "Data",
    "table": "glpi_tickettasks",
    "field": "date",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketTask.date"
  },
  "33": {
    "name": "Status",
    "table": "glpi_tickettasks",
    "field": "state",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.TicketTask.state"
  },
  "173": {
    "name": "Data inicial",
    "table": "glpi_tickettasks",
    "field": "begin",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketTask.begin"
  },
  "174": {
    "name": "Data final",
    "table": "glpi_tickettasks",
    "field": "end",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketTask.end"
  },
  "175": {
    "name": "Modelo de tarefa",
    "table": "glpi_tasktemplates",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.TicketTask.TaskTemplate.name"
  },
  "stats": {
    "name": "Estatísticas"
  },
  "154": {
    "name": "Tempo de solução",
    "table": "glpi_tickets",
    "field": "solve_delay_stat",
    "datatype": "timestamp",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.solve_delay_stat"
  },
  "152": {
    "name": "Hora de fechamento",
    "table": "glpi_tickets",
    "field": "close_delay_stat",
    "datatype": "timestamp",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.close_delay_stat"
  },
  "153": {
    "name": "Tempo de espera",
    "table": "glpi_tickets",
    "field": "waiting_duration",
    "datatype": "timestamp",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.waiting_duration"
  },
  "150": {
    "name": "Leve em conta o tempo",
    "table": "glpi_tickets",
    "field": "takeintoaccount_delay_stat",
    "datatype": "timestamp",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.takeintoaccount_delay_stat"
  },
  "linktickets": {
    "name": "Chamados relacionados"
  },
  "40": {
    "name": "Todos chamados relacionados",
    "table": "glpi_tickets_tickets",
    "field": "tickets_id_1",
    "datatype": "",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.Ticket_Ticket.tickets_id_1"
  },
  "47": {
    "name": "Chamados duplicados",
    "table": "glpi_tickets_tickets",
    "field": "tickets_id_1",
    "datatype": "",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.Ticket_Ticket.tickets_id_1"
  },
  "41": {
    "name": "Número de todos chamados relacionados",
    "table": "glpi_tickets_tickets",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Ticket_Ticket.id"
  },
  "46": {
    "name": "Número de chamados duplicados",
    "table": "glpi_tickets_tickets",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Ticket_Ticket.id"
  },
  "50": {
    "name": "Chamados pai",
    "table": "glpi_tickets",
    "field": "id",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.tickets_id_2.Ticket_Ticket.Ticket.id"
  },
  "67": {
    "name": "Chamados filhos",
    "table": "glpi_tickets",
    "field": "id",
    "datatype": "itemlink",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.tickets_id_1.Ticket_Ticket.Ticket.id"
  },
  "68": {
    "name": "Número de chamados filho",
    "table": "glpi_tickets_tickets",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Ticket_Ticket.id"
  },
  "69": {
    "name": "Número de chamados pai",
    "table": "glpi_tickets_tickets",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Ticket_Ticket.id"
  },
  "solution": {
    "name": "Solução"
  },
  "23": {
    "name": "Tipo de solução",
    "table": "glpi_solutiontypes",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.ITILSolution.SolutionType.name"
  },
  "24": {
    "name": "Solução",
    "table": "glpi_itilsolutions",
    "field": "content",
    "datatype": "text",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.ITILSolution.content"
  },
  "38": {
    "name": "Qualquer status da solução",
    "table": "glpi_itilsolutions",
    "field": "status",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals"
    ],
    "uid": "Ticket.ITILSolution.status"
  },
  "39": {
    "name": "Último status da solução",
    "table": "glpi_itilsolutions",
    "field": "status",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals"
    ],
    "uid": "Ticket.ITILSolution.status"
  },
  "cost": {
    "name": "Custo"
  },
  "48": {
    "name": "Custo total",
    "table": "glpi_ticketcosts",
    "field": "totalcost",
    "datatype": "decimal",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketCost.totalcost"
  },
  "42": {
    "name": "Custo de tempo",
    "table": "glpi_ticketcosts",
    "field": "cost_time",
    "datatype": "decimal",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketCost.cost_time"
  },
  "49": {
    "name": "Custo - Duração",
    "table": "glpi_ticketcosts",
    "field": "actiontime",
    "datatype": "timestamp",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketCost.actiontime"
  },
  "43": {
    "name": "Custo fixo",
    "table": "glpi_ticketcosts",
    "field": "cost_fixed",
    "datatype": "decimal",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketCost.cost_fixed"
  },
  "44": {
    "name": "Custo de material",
    "table": "glpi_ticketcosts",
    "field": "cost_material",
    "datatype": "decimal",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.TicketCost.cost_material"
  },
  "problem": {
    "name": "Problemas"
  },
  "200": {
    "name": "Número de problemas",
    "table": "glpi_problems_tickets",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Problem_Ticket.id"
  },
  "201": {
    "name": "Problema",
    "table": "glpi_problems",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains",
      "equals",
      "notequals"
    ],
    "uid": "Ticket.Problem_Ticket.Problem.name"
  },
  "202": {
    "name": "Status",
    "table": "glpi_problems",
    "field": "status",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals"
    ],
    "uid": "Ticket.Problem_Ticket.Problem.status"
  },
  "203": {
    "name": "Data da solução",
    "table": "glpi_problems",
    "field": "solvedate",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Problem_Ticket.Problem.solvedate"
  },
  "204": {
    "name": "Data de abertura",
    "table": "glpi_problems",
    "field": "date",
    "datatype": "datetime",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals",
      "lessthan",
      "morethan",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Problem_Ticket.Problem.date"
  },
  "tools": {
    "name": "Ferramentas"
  },
  "193": {
    "name": "Contract",
    "table": "glpi_contracts",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Ticket_Contract.Contract.name"
  },
  "194": {
    "name": "Tipo de contrato",
    "table": "glpi_contracttypes",
    "field": "name",
    "datatype": "dropdown",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Ticket_Contract.Contract.ContractType.name"
  },
  "document": {
    "name": "Documentos"
  },
  "119": {
    "name": "Número de documentos",
    "table": "glpi_documents_items",
    "field": "id",
    "datatype": "count",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "contains",
      "notcontains"
    ],
    "uid": "Ticket.Document_Item.id"
  },
  "plugins": "Plug-ins",
  "76668": {
    "name": "Carregador - Carregador",
    "table": "glpi_plugin_fields_ticketcarregadors",
    "field": "plugin_genericobject_carregadors_id_carregadorfield",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals"
    ],
    "uid": "Ticket.PluginFieldsTicketcarregador.plugin_genericobject_carregadors_id_carregadorfield"
  },
  "76670": {
    "name": "Carregador - Servente",
    "table": "glpi_plugin_fields_ticketcarregadors",
    "field": "plugin_genericobject_serventes_id_serventefield",
    "datatype": "specific",
    "nosearch": false,
    "nodisplay": false,
    "available_searchtypes": [
      "equals",
      "notequals"
    ],
    "uid": "Ticket.PluginFieldsTicketcarregador.plugin_genericobject_serventes_id_serventefield"
  }
}
```

## Item_Ticket por Carregador (amostra)
```json
{
  "totalcount": 0,
  "count": 0,
  "sort": [
    "1"
  ],
  "order": [
    "ASC"
  ],
  "content-range": "0--1/0"
}
```

## Tickets abertos (meta)
```json
{
  "totalcount": 0,
  "count": 0,
  "sort": [
    "1"
  ],
  "order": [
    "ASC"
  ],
  "content-range": "0--1/0"
}
```

## Tickets abertos (custom field)
```json
{
  "totalcount": 84,
  "count": 84,
  "sort": [
    "1"
  ],
  "order": [
    "ASC"
  ],
  "data": [
    {
      "2": 3025,
      "1": "13:45 Mudança ATS - CAFF &#62; PRÉDIO 951",
      "76668": null,
      "12": 6
    },
    {
      "2": 3650,
      "1": "2 novos pontos logicos na sala DTIC",
      "76668": null,
      "12": 6
    },
    {
      "2": 3180,
      "1": "Ajustar suporte",
      "76668": null,
      "12": 6
    },
    {
      "2": 2868,
      "1": "Apoio Técnico",
      "76668": null,
      "12": 6
    },
    {
      "2": 4143,
      "1": "Apoio Técnico",
      "76668": null,
      "12": 2
    },
    {
      "2": 3651,
      "1": "Armário    ",
      "76668": null,
      "12": 6
    },
    {
      "2": 3574,
      "1": "Auxiliar na descarga de equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 2788,
      "1": "Confecção Extensão Elétrica",
      "76668": null,
      "12": 6
    },
    {
      "2": 3130,
      "1": "Confeccionar e instalar ",
      "76668": null,
      "12": 6
    },
    {
      "2": 2961,
      "1": "Conserto Apoio de Pés",
      "76668": null,
      "12": 6
    },
    {
      "2": 2890,
      "1": "Conserto de Ponto",
      "76668": null,
      "12": 6
    },
    {
      "2": 1354,
      "1": "Conservação &#62; Carregadores &#62; Movimentação de Insumos",
      "76668": null,
      "12": 6
    },
    {
      "2": 136,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 275,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 393,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 781,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 1104,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 1115,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 1154,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 1199,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 1211,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 1809,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 2019,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 337,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Mobiliário",
      "76668": null,
      "12": 6
    },
    {
      "2": 1083,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Mobiliário",
      "76668": null,
      "12": 6
    },
    {
      "2": 1116,
      "1": "Conservação &#62; Carregadores &#62; Movimentação Mobiliário",
      "76668": null,
      "12": 6
    },
    {
      "2": 154,
      "1": "Conservação &#62; Carregadores &#62; Recolhimento COMPUTADORES",
      "76668": null,
      "12": 6
    },
    {
      "2": 283,
      "1": "Conservação &#62; Limpeza &#62; Outras Atividades",
      "76668": null,
      "12": 6
    },
    {
      "2": 1001,
      "1": "Conservação &#62; Limpeza &#62; Recolher materiais recicláveis",
      "76668": null,
      "12": 6
    },
    {
      "2": 1044,
      "1": "Conservação &#62; Limpeza &#62; Recolher materiais recicláveis",
      "76668": null,
      "12": 6
    },
    {
      "2": 461,
      "1": "Conservação &#62; Mensageria &#62; Movimentação Documentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 396,
      "1": "Conservação &#62; Mensageria &#62; Movimentação Insumos até 5Kg",
      "76668": null,
      "12": 6
    },
    {
      "2": 631,
      "1": "Conservação &#62; Mensageria &#62; Movimentação Insumos até 5Kg",
      "76668": null,
      "12": 6
    },
    {
      "2": 334,
      "1": "Conservação &#62; Mensageria &#62; Movimentação Materiais até 5Kg",
      "76668": null,
      "12": 6
    },
    {
      "2": 720,
      "1": "Conservação &#62; Mensageria &#62; Outras entregas e Movimentações até 5Kg",
      "76668": null,
      "12": 6
    },
    {
      "2": 2886,
      "1": "Dois carregadores para movimentar um televisor",
      "76668": null,
      "12": 6
    },
    {
      "2": 2854,
      "1": "entrega de chave ",
      "76668": null,
      "12": 6
    },
    {
      "2": 2613,
      "1": "IMPRESSORA",
      "76668": null,
      "12": 6
    },
    {
      "2": 2808,
      "1": "IMPRESSORA",
      "76668": null,
      "12": 6
    },
    {
      "2": 2597,
      "1": "Instalação de impressora",
      "76668": null,
      "12": 6
    },
    {
      "2": 2976,
      "1": "Instalar Dispositivos de rede -Casa Branca e Casa de Apoio Expointer ",
      "76668": null,
      "12": 6
    },
    {
      "2": 2792,
      "1": "Instalar Infra de rede na mesa na sala - Sec Paulo",
      "76668": null,
      "12": 6
    },
    {
      "2": 2365,
      "1": "Limpeza",
      "76668": null,
      "12": 6
    },
    {
      "2": 3211,
      "1": "Limpeza Sala do Rack",
      "76668": null,
      "12": 6
    },
    {
      "2": 1029,
      "1": "Manutenção &#62; Marcenaria &#62; Conserto de Mobiliário",
      "76668": null,
      "12": 6
    },
    {
      "2": 964,
      "1": "Manutenção &#62; Marcenaria &#62; Outras Atividades",
      "76668": null,
      "12": 6
    },
    {
      "2": 1404,
      "1": "Manutenção &#62; Rede Computadores &#62; Conserto Rede Lógica ",
      "76668": null,
      "12": 6
    },
    {
      "2": 1514,
      "1": "Manutenção &#62; Rede Computadores &#62; Conserto Rede Lógica ",
      "76668": null,
      "12": 6
    },
    {
      "2": 1967,
      "1": "Manutenção &#62; Rede Computadores &#62; Conserto Rede Lógica ",
      "76668": null,
      "12": 6
    },
    {
      "2": 1075,
      "1": "Manutenção &#62; Rede Computadores &#62; Instalação de Rede Lógica ",
      "76668": null,
      "12": 6
    },
    {
      "2": 1704,
      "1": "Manutenção &#62; Rede Computadores &#62; Instalação de Rede Lógica ",
      "76668": null,
      "12": 6
    },
    {
      "2": 1968,
      "1": "Manutenção &#62; Rede Computadores &#62; Instalação de Rede Lógica ",
      "76668": null,
      "12": 6
    },
    {
      "2": 2202,
      "1": "Manutenção &#62; Rede Computadores &#62; Instalação de Rede Lógica ",
      "76668": null,
      "12": 6
    },
    {
      "2": 188,
      "1": "Manutenção &#62; Rede Computadores &#62; Readequação Rede Lógica ",
      "76668": null,
      "12": 6
    },
    {
      "2": 2128,
      "1": "Manutenção &#62; Rede Computadores &#62; Readequação Rede Lógica ",
      "76668": null,
      "12": 6
    },
    {
      "2": 1342,
      "1": "Manutenção &#62; Vidraçaria &#62; Outros - Instalação - ##answer_362## ##answer_363## ##answer_364##  ##answer_360##",
      "76668": null,
      "12": 6
    },
    {
      "2": 2401,
      "1": "material",
      "76668": null,
      "12": 6
    },
    {
      "2": 3952,
      "1": "Movimentação de Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 4044,
      "1": "Movimentação de Equipamentos",
      "76668": null,
      "12": 6
    },
    {
      "2": 4042,
      "1": "Movimentação de Rack + Switch",
      "76668": null,
      "12": 6
    },
    {
      "2": 3433,
      "1": "Movimentar Impressora para sala do Secretario SECOM",
      "76668": null,
      "12": 6
    },
    {
      "2": 3649,
      "1": "mudança de local tomada",
      "76668": null,
      "12": 6
    },
    {
      "2": 2951,
      "1": "Mudança Sub-Juridica",
      "76668": null,
      "12": 6
    },
    {
      "2": 2749,
      "1": "Organização Cabeamento",
      "76668": null,
      "12": 6
    },
    {
      "2": 2345,
      "1": "para Defesa Civil",
      "76668": null,
      "12": 6
    },
    {
      "2": 3098,
      "1": "Passagem de Cabeamento",
      "76668": null,
      "12": 6
    },
    {
      "2": 3656,
      "1": "Pontos de força",
      "76668": null,
      "12": 6
    },
    {
      "2": 3450,
      "1": "Realizar troca ponteira",
      "76668": null,
      "12": 6
    },
    {
      "2": 2903,
      "1": "Recolher caixas de papelão",
      "76668": null,
      "12": 6
    },
    {
      "2": 3383,
      "1": "Rede elétrica e de rede ",
      "76668": null,
      "12": 6
    },
    {
      "2": 4150,
      "1": "Solicitação - Defesa Civil",
      "76668": null,
      "12": 2
    },
    {
      "2": 3395,
      "1": "Solicitação de apoio técnico",
      "76668": null,
      "12": 6
    },
    {
      "2": 804,
      "1": "Solicito agendamento de funcionários da manutenção para as 14:30 afim ",
      "76668": null,
      "12": 6
    },
    {
      "2": 82,
      "1": "TI ALEXANDRO",
      "76668": null,
      "12": 6
    },
    {
      "2": 651,
      "1": "Tomada Impressora",
      "76668": null,
      "12": 6
    },
    {
      "2": 2359,
      "1": "transporte de 2 computadores",
      "76668": null,
      "12": 6
    },
    {
      "2": 2759,
      "1": "transporte de geladeira não patrimoniada",
      "76668": null,
      "12": 6
    },
    {
      "2": 2734,
      "1": "Transporte de impressora",
      "76668": null,
      "12": 6
    },
    {
      "2": 2561,
      "1": "Transporte Impressora",
      "76668": null,
      "12": 6
    },
    {
      "2": 4064,
      "1": "Transporte Impressora",
      "76668": null,
      "12": 6
    },
    {
      "2": 3107,
      "1": "Transporte Impressora -  (27/08) - 09h:15min.",
      "76668": null,
      "12": 6
    },
    {
      "2": 2502,
      "1": "Vaso entupido - WC Masculino",
      "76668": null,
      "12": 6
    },
    {
      "2": 4062,
      "1": "Verificação de Ponto Lógico",
      "76668": null,
      "12": 2
    },
    {
      "2": 728,
      "1": "Webbex na sala R3",
      "76668": null,
      "12": 6
    }
  ],
  "content-range": "0-83/84"
}
```

## Tickets por Carregador (custom field)
```json
{
  "totalcount": 0,
  "count": 0,
  "sort": [
    "1"
  ],
  "order": [
    "ASC"
  ],
  "content-range": "0--1/0"
}
```

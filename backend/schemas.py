from pydantic import BaseModel
from typing import Optional, List

# Nova regra e modelos, alinhados ao plano: fonte oficial = Item_Ticket

class CarregadorItem(BaseModel):
    id: int
    nome: str
    location: Optional[str]
    ocupado: bool
    desde: Optional[str]
    ticket_id: Optional[int]
    # Referência para disponíveis: último ticket fechado/solucionado
    ref_date: Optional[str]
    ref_ticket_id: Optional[int]
    tempo_disponivel_min: Optional[int]

class CarregadorTicket(BaseModel):
    id: int
    status: int
    name: Optional[str]
    date: Optional[str]
    time_spent: Optional[int]

class CarregadorListaResponse(BaseModel):
    itens: List[CarregadorItem]
    qtd_vinculos: int
    tempo_consulta_ms: int
    p95_ms: Optional[int]

class CarregadorRankingItem(BaseModel):
    id: int
    nome: str
    tickets_atribuidos: int

class TechnicianRankingItem(BaseModel):
    tecnico: str
    tickets_atribuidos: int

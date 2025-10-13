# Carregadores - Projeto Ãšnico

## Desenvolvimento (sem Docker)
1. Backend
   - Python 3.11+
   - cd backend
   - python -m venv .venv && .\.venv\Scripts\activate
   - pip install -r requirements.txt
   - python -m uvicorn backend.main:app --reload --port 8010
2. Frontend
   - Node 20+
   - cd frontend
   - 
pm install
   - 
pm run dev

Acesse: http://localhost:5173 (frontend) e http://localhost:8010/health (backend)

## Desenvolvimento com Docker
- docker compose up --build
- Frontend: http://localhost:5173
- Backend: http://localhost:8010

## Endpoints
- `GET /carregadores/` — lista de carregadores consumida pela UI.
- `GET /carregadores/ranking` — ranking com filtros de período e campo de data.
  - Query params: `inicio=YYYY-MM-DD`, `fim=YYYY-MM-DD`, `date_field` (`date_creation` | `date_mod` | `closedate`).

## VariÃ¡veis
- Frontend: VITE_API_BASE_URL (default: http://localhost:8010)
- Backend: CORS ajustado para localhost:5001 e localhost:5173

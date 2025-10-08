# Carregadores - Projeto Ãšnico

## Desenvolvimento (sem Docker)
1. Backend
   - Python 3.11+
   - cd backend
   - python -m venv .venv && .\.venv\Scripts\activate
   - pip install -r requirements.txt
   - python -m uvicorn backend.main:app --reload --port 8000
2. Frontend
   - Node 20+
   - cd frontend
   - 
pm install
   - 
pm run dev

Acesse: http://localhost:5173 (frontend) e http://localhost:8000/health (backend)

## Desenvolvimento com Docker
- docker compose up --build
- Frontend: http://localhost:5173
- Backend: http://localhost:8000

## VariÃ¡veis
- Frontend: VITE_API_BASE_URL (default: http://localhost:8000)
- Backend: CORS ajustado para localhost:5001 e localhost:5173

# Dashboard de Carregadores

Dashboard em tempo real para monitoramento de carregadores.

## Estrutura

- **Frontend**: React + Vite + TypeScript
- **Backend**: FastAPI + Python

## Métricas Disponíveis

### Estatísticas Gerais
- Ocupação Atual (%)
- Tempo Médio Ocupados
- Tempo Médio Disponíveis

### Ranking de Técnicos
- Ranking filtrado por período
- Mostra tickets atribuídos por técnico

### Lista de Carregadores
Tabela com informações em tempo real:
- Nome do carregador
- Status (Ocupado/Disponível)
- Localização (prédio)
- Tempo atribuído ao ticket
- ID do ticket
- Categoria do problema

## Executar Localmente

### Backend
```bash
cd apps/carregadores/backend
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8001
```

### Frontend
```bash
cd apps/carregadores/frontend
npm install
npm run dev
```

O frontend estará disponível em `http://localhost:5001/`

## Padrão Visual

Segue o mesmo padrão dos dashboards DTIC e Manutenção:
- Header azul (#0E4C8C)
- Cards de métricas em azul (#5A9BD4)
- Layout responsivo com Tailwind CSS
- Componentes Radix UI para interface

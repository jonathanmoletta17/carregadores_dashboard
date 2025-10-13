"""
Pacote de scripts de diagnóstico e testes para GLPI.

Este pacote contém utilitários de linha de comando e scripts de análise
que não são usados diretamente pelos endpoints de produção do backend.

Observação: alguns scripts podem referenciar helpers removidos do GLPIClient
(ex.: to_curl, build_*_curl). Caso necessário, adapte os scripts para usar
os métodos mantidos (search, list_item_tickets_for_ticket, etc.).
"""
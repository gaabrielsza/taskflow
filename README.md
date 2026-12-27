# TaskFlow

Minha lista de tarefas na web, feita com Flask e SQLite. Dá para criar, concluir, excluir e filtrar por prioridade.

## Rodando

    pip install -r requirements.txt
    flask --app app run

Para os testes: `pytest`

## No Render

Build: `pip install -r requirements.txt`
Start: `gunicorn app:app`

Ainda não tem login, então a lista é a mesma para todo mundo. No plano gratuito o banco é apagado quando o serviço reinicia.

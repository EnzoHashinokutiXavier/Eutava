#  os três arquivos de rota vão precisar das mesmas fixtures. Elas ficariam aqui, compartilhadas por todos os testes:

# client usando o app real de main.py, com app.config["WTF_CSRF_ENABLED"] = False. Sem isso, todo POST falha por causa do CSRFProtect.
# user_id e course_id, movidas de test_models.py para cá.
# um helper login(client, user_id) parecido com o de test_decorators.py.

# uso de ia : este arquivo foi recomendado para centralizar fixtures e helpers que são usados em vários arquivos de teste. Isso evita duplicação de código e facilita a manutenção dos testes.
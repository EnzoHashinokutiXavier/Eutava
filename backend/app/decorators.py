from functools import wraps
from flask import session, flash, redirect, url_for


# Decorator para rotas que exigem login, se não estiver logado redireciona para pagina de login
def login_required(view):
    @wraps(view) # mantém o nome original da função. Senão as rotas protegidas ficam com o nome wrapped_view gerando conflito no Flask e quebrando no url_for
    def wrapped_view(*args, **kwargs): # envolve a view original e recebe os mesmos argumentos dela
        if "user_id" not in session: 
            flash("You're not logged in!", "info")
            return redirect(url_for("login"))
        return view(*args, **kwargs) # chama a view original com os mesmos argumentos
    return wrapped_view # retorna a função que envolve a view original, que será chamada no lugar dela


# uso de ia : inicialmente haviamos implementado em cada função uma lógica para verificar se o usuário estava logado, mas isso gerava muita repetição de código. Ao perguntar para ia como resolver este problema, foi recomendado o uso de decorador. centralizamos neste arquivo a lógica aplicável para todas as rotas que exigem login. A IA também sugeriu o uso do @wraps para evitar conflitos no flask 
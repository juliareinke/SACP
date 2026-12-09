from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect, CSRFError
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.middleware.proxy_fix import ProxyFix


db = SQLAlchemy()
csrf = CSRFProtect()
migrate = Migrate()
login_manager = LoginManager()
limiter = Limiter(key_func=get_remote_address)

login_manager.login_view = "auth.login"
login_manager.login_message = "Faça login para acessar esta página."
login_manager.login_message_category = "info"


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object("config.Config")
    
    if app.config.get("PRODUCAO"):
        app.wsgi_app = ProxyFix(
            app.wsgi_app,
            x_for=1,
            x_proto=1,
        )

    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    limiter.init_app(app)

    from app import models
    from app.models import Usuario

    @login_manager.user_loader
    def load_user(user_id):
        try:
            id_texto, versao_texto = user_id.split(":", 1)

            usuario_id = int(id_texto)
            versao = int(versao_texto)

        except (ValueError, TypeError, AttributeError):
            return None

        usuario = db.session.get(Usuario, usuario_id)

        if usuario is None or not usuario.ativo:
            return None

        if usuario.versao_sessao != versao:
            return None

        return usuario

    from app.routes import main_bp
    from app.routes.pessoas import pessoas_bp
    from app.routes.acompanhamentos import acompanhamentos_bp
    from app.routes.auth import auth_bp
    from app.routes.tarefas import tarefas_bp
    from app.routes.usuarios import usuarios_bp
    from app.routes.pequenos_grupos import pequenos_grupos_bp
    from app.routes.discipulados import discipulados_bp
    from app.routes.ebd import ebd_bp
    from app.routes.pedidos_oracao import pedidos_oracao_bp
    from app.routes.relatorios import relatorios_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(pessoas_bp)
    app.register_blueprint(acompanhamentos_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(tarefas_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(pequenos_grupos_bp)
    app.register_blueprint(discipulados_bp)
    app.register_blueprint(ebd_bp)
    app.register_blueprint(pedidos_oracao_bp)
    app.register_blueprint(relatorios_bp)

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(CSRFError)
    def handle_csrf(error):
        return render_template("errors/csrf.html"), 400
    
    @app.errorhandler(429)
    def handle_rate_limit(error):
        response = error.get_response()
        response.set_data(
            render_template("errors/429.html")
        )
        response.content_type = "text/html; charset=utf-8"
        return response

    return app

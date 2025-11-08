from flask import Flask, request, session, redirect
from config import config
from extensions import db, mail, login_manager, socketio
from flask_babel import Babel


# Инициализация Babel (многоязычность)
babel = Babel()


def create_app(config_name="dev"):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Инициализация расширений
    db.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)
    socketio.init_app(app)
    login_manager.login_view = "auth.login"

    # Доступные языки
    app.config['LANGUAGES'] = ['ru', 'en', 'es', 'de']

    # --- Настройка выбора языка ---
    def get_locale():
        # Проверяем выбранный пользователем язык
        if 'lang' in session:
            return session['lang']
        # Автоматический выбор по языку браузера
        return request.accept_languages.best_match(app.config['LANGUAGES'])

    # Передаем функцию выбора языка в Babel
    babel.init_app(app, locale_selector=get_locale)
    def inject_locale():
        return {'get_locale': get_locale}

    # --- Импорт и регистрация Blueprint'ов ---
    from routes.auth import auth_bp
    from routes.game import game_bp
    from routes.main import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(game_bp)
    app.register_blueprint(main_bp)

    # --- Маршрут для смены языка ---
    @app.route('/set_language/<lang>')
    def set_language(lang):
        """Позволяет пользователю переключать язык интерфейса"""
        if lang in app.config['LANGUAGES']:
            session['lang'] = lang
        return redirect(request.referrer or '/')

    return app


# --- Точка входа ---
if __name__ == "__main__":
    app = create_app("dev")
    socketio.run(app, debug=True, host="127.0.0.1", port=5001)


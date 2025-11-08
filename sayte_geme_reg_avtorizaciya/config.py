class BaseConfig:
    SECRET_KEY = "Lp37JpyAMvKPucFXjn8D"
    SQLALCHEMY_DATABASE_URI = "sqlite:///users.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    MAIL_SERVER = "smtp.mail.ru"
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = "HTGBY.BDFY.1998@mail.ru"
    MAIL_PASSWORD = "Lp37JpyAMvKPucFXjn8D"
    MAIL_DEFAULT_SENDER = ("Игра", "HTGBY.BDFY.1998@mail.ru")

class DevConfig(BaseConfig):
    DEBUG = True

config = {
    "dev": DevConfig
}

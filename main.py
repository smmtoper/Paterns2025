import connexion
from flask import Flask
from Src.start_manager import start_manager
from Src.settings_manager import settings_manager
from Src.Logics.reference_service import reference_service
from Src.routes import *

app = connexion.FlaskApp(__name__)

service = start_manager()
service.start()

ref_service = reference_service()

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8080)
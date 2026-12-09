"""
EWS MealyBug IKT - PT Great Giant Pineapple (PG 1 s.d. PG 4)
WSGI / Development Entry Point
"""
import os
from app import create_app

app = create_app()

if __name__ == "__main__":
    host = os.environ.get("EWS_HOST", "127.0.0.1")
    port = int(os.environ.get("EWS_PORT", "5050"))
    debug = os.environ.get("EWS_DEBUG", "0") == "1"
    app.run(host=host, port=port, debug=debug)

# wsgi.py
# Production entry point - used by Gunicorn on Render
# Run locally: gunicorn wsgi:app

from app import app

if __name__ == "__main__":
    app.run()

"""
Root application entrypoint alias for Vercel deployment.
"""

from api.index import app

if __name__ == "__main__":
    app.run()

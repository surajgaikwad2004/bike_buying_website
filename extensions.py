# extensions.py
# Holds Flask extensions to avoid circular imports

from flask_pymongo import PyMongo

mongo = PyMongo()

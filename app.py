from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Configure the SQL database URI
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database', 'users.db')

# Set a secret key for session management
app.config['SECRET_KEY'] = 'your_secret_key'

db = SQLAlchemy(app)  # Initialize SQLAlchemy for database operations

UPLOAD_FOLDER = 'static/uploads'  # Set the upload folder path
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

from routes import *
from apiroute import*

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)


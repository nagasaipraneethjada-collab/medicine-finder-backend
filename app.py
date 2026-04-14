from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from auth import auth
from search import search
from orders import orders
from admin import admin

app = Flask(__name__)
CORS(app)
app.config['JWT_SECRET_KEY'] = 'medicine_finder_secret_2026'
jwt = JWTManager(app)

app.register_blueprint(auth)
app.register_blueprint(search)
app.register_blueprint(orders)
app.register_blueprint(admin)

@app.route('/')
def home():
    return "Medicine Finder API is running!"

if __name__ == '__main__':
    app.run(debug=True)

import os 
from flask import Flask
from flask import render_template
from routes.admin import admin_bp
from routes.faculty import faculty_bp
from dotenv import load_dotenv

load_dotenv() # Reads SECRET_KEY from .env

# app definaition 
app = Flask(__name__)

#SECRET KEY UPDATE 
# PLACE HERE: right after Flask(__name__), before register_blueprint phase
app.secret_key = os.getenv("SECRET_KEY", "sdsf-exam-cell-dev-secret-key-2026")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# registering all the blueprints 
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(faculty_bp, url_prefix='/faculty')


@app.route('/')
def home():
    return render_template('landing_page.html')

if __name__ == '__main__':
    app.run(port=int(os.getenv("PORT", 5000)), debug=True)

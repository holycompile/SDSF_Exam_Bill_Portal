from flask import Flask
from flask import render_template
from routes.admin import admin_bp

app = Flask(__name__)

# registering all the blueprints 
app.register_blueprint(admin_bp, url_prefix='/admin')


@app.route('/')
def home():
    return render_template('landing_page.html')

if __name__ == '__main__':
    app.run(debug=True)

from flask import Flask
from flask import render_template

app = Flask(__name__)

@app.route('/')
def home():
    return "I am in Home"

if __name__ == '__main__':
    app.run(debug=True)

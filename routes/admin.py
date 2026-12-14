from flask import Blueprint, render_template

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/login')
def admin_login():
    return render_template('templates/login.html')
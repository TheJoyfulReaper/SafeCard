from flask import Blueprint, render_template, current_app
from flask_login import login_required, current_user

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    return render_template('dashboard/index.html',
                           free_limit=current_app.config['FREE_PROFILE_LIMIT'])

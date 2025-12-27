from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Rental
from app.utils.decorators import confirmed_required

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')


@profile_bp.route('/')
@login_required
@confirmed_required
def user_profile():
    rentals = Rental.query.filter_by(user_id=current_user.id).order_by(Rental.created_at.desc()).all()
    return render_template('profile/profile.html', rentals=rentals)
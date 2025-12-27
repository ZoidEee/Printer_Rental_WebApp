from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Printer, Rental
from app.forms import ContactForm
from app.utils.decorators import confirmed_required
from datetime import datetime, date
from sqlalchemy import or_

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    return render_template('main/index.html')


@main_bp.route('/book/<int:printer_id>', methods=['GET', 'POST'])
@login_required
@confirmed_required
def book_printer(printer_id):
    printer = Printer.query.get_or_404(printer_id)

    if not printer.is_available:
        flash('This printer model is currently inactive.', 'warning')
        return redirect(url_for('main.printer_rental'))

    if request.method == 'POST':
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')

        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid date format.', 'danger')
            return redirect(url_for('main.book_printer', printer_id=printer_id))

        # Validate dates
        if start_date < date.today():
            flash('Start date cannot be in the past.', 'danger')
            return redirect(url_for('main.book_printer', printer_id=printer_id))

        if end_date < start_date:
            flash('End date must be after start date.', 'danger')
            return redirect(url_for('main.book_printer', printer_id=printer_id))

        # Check availability based on quantity
        overlapping_rentals_count = Rental.query.filter(
            Rental.printer_id == printer_id,
            Rental.status == 'active',
            or_(
                Rental.start_date <= end_date,
                Rental.end_date >= start_date
            )
        ).count()

        if overlapping_rentals_count >= printer.quantity:
            flash('All units of this printer are booked for the selected dates.', 'danger')
            return redirect(url_for('main.book_printer', printer_id=printer_id))

        # Calculate price
        rental = Rental(
            printer_id=printer_id,
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date
        )
        rental.total_price = rental.calculate_price(printer.rental_rate_per_day)

        db.session.add(rental)
        db.session.commit()

        flash(f'Printer booked successfully! Total: ${rental.total_price:.2f}', 'success')
        return redirect(url_for('profile.user_profile'))

    # Calculate default dates (tomorrow to day after tomorrow)
    default_start = date.today()
    default_end = date.today()

    return render_template('main/book.html', printer=printer,
                           default_start=default_start,
                           default_end=default_end)


@main_bp.route('/services/printer-rental')
def printer_rental():
    # Only show printers that are marked as active (is_available=True)
    printers = Printer.query.filter_by(is_available=True).all()
    return render_template('main/printer_rental.html', printers=printers)


@main_bp.route('/services/printer-maintenance')
def printer_maintenance():
    return render_template('main/printer_maintenance.html')


@main_bp.route('/services/toner-ink-refill')
def toner_ink_refill():
    return render_template('main/toner_ink_refill.html')


@main_bp.route('/about')
def about():
    return render_template('main/about.html')


@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        # Here you would typically send an email
        flash('Thank you for your message. We will get back to you shortly.', 'success')
        return redirect(url_for('main.index'))
    return render_template('main/contact.html', form=form)
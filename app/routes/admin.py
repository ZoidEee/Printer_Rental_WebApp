from flask import Blueprint, render_template, redirect, url_for, flash, current_app, request
from flask_login import login_required
from werkzeug.utils import secure_filename
import os
from app import db
from app.models import Printer, Rental, User
from app.forms import PrinterForm
from app.utils.decorators import admin_required, confirmed_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/')
@login_required
@confirmed_required
@admin_required
def admin_dashboard():
    total_printers = Printer.query.count()
    available_printers = Printer.query.filter_by(is_available=True).count()
    total_rentals = Rental.query.count()
    active_rentals = Rental.query.filter_by(status='active').count()
    total_users = User.query.count()

    recent_rentals = Rental.query.order_by(Rental.created_at.desc()).limit(5).all()

    return render_template('admin/admin.html',
                           total_printers=total_printers,
                           available_printers=available_printers,
                           total_rentals=total_rentals,
                           active_rentals=active_rentals,
                           total_users=total_users,
                           recent_rentals=recent_rentals)


@admin_bp.route('/add-printer', methods=['GET', 'POST'])
@login_required
@confirmed_required
@admin_required
def add_printer():
    form = PrinterForm()
    if form.validate_on_submit():
        filename = None
        if form.image.data:
            file = form.image.data
            filename = secure_filename(file.filename)
            
            # Ensure upload directory exists
            upload_dir = current_app.config['UPLOAD_FOLDER']
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
                
            file.save(os.path.join(upload_dir, filename))

        printer = Printer(
            brand=form.brand.data,
            model=form.model.data,
            description=form.description.data,
            features=form.features.data,
            rental_rate_per_month=form.monthly_rate.data,
            quantity=form.quantity.data,
            image_filename=filename
        )
        db.session.add(printer)
        db.session.commit()
        flash('Printer added successfully!', 'success')
        return redirect(url_for('admin.manage_printers'))
    return render_template('admin/add_printer.html', form=form)


@admin_bp.route('/edit-printer/<int:printer_id>', methods=['GET', 'POST'])
@login_required
@confirmed_required
@admin_required
def edit_printer(printer_id):
    printer = Printer.query.get_or_404(printer_id)
    form = PrinterForm(obj=printer)
    # Pre-populate the monthly_rate field since the model field name changed
    if request.method == 'GET':
        form.monthly_rate.data = printer.rental_rate_per_month

    if form.validate_on_submit():
        printer.brand = form.brand.data
        printer.model = form.model.data
        printer.description = form.description.data
        printer.features = form.features.data
        printer.rental_rate_per_month = form.monthly_rate.data
        printer.quantity = form.quantity.data

        if form.image.data:
            file = form.image.data
            filename = secure_filename(file.filename)
            upload_dir = current_app.config['UPLOAD_FOLDER']
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
            file.save(os.path.join(upload_dir, filename))
            printer.image_filename = filename

        db.session.commit()
        flash('Printer updated successfully!', 'success')
        return redirect(url_for('admin.manage_printers'))
    return render_template('admin/edit_printer.html', form=form, printer=printer)


@admin_bp.route('/delete-printer/<int:printer_id>', methods=['POST'])
@login_required
@confirmed_required
@admin_required
def delete_printer(printer_id):
    printer = Printer.query.get_or_404(printer_id)
    db.session.delete(printer)
    db.session.commit()
    flash('Printer deleted successfully!', 'success')
    return redirect(url_for('admin.manage_printers'))


@admin_bp.route('/manage-printers')
@login_required
@confirmed_required
@admin_required
def manage_printers():
    printers = Printer.query.all()
    return render_template('admin/manage_printers.html', printers=printers)


@admin_bp.route('/manage-rentals')
@login_required
@confirmed_required
@admin_required
def manage_rentals():
    rentals = Rental.query.order_by(Rental.created_at.desc()).all()
    return render_template('admin/manage_rentals.html', rentals=rentals)
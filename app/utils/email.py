from flask import render_template
from flask_mail import Message
from ..extensions import mail


def send_confirmation_email(user_email, token):
    confirm_url = f"http://localhost:5000/auth/confirm/{token}"

    # Create the email
    msg = Message(
        subject='Confirm Your Email - Printer Rental Service',
        recipients=[user_email],
        sender='noreply@printerrental.com'
    )

    # Add HTML and text versions
    msg.html = render_template('emails/confirm_email.html', confirm_url=confirm_url)
    msg.body = render_template('emails/confirm_email.txt', confirm_url=confirm_url)

    # Send the email
    try:
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False
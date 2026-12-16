from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string


def send_verification_mail(user, otp):
    subject ="Your verification code"
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [user.email]

    context = {
        "username" : user.first_name,
        "otp" : otp
    }

    html_content = render_to_string("emails/verification.html", context)

    email = EmailMultiAlternatives(
        subject=subject,
        body="Please viw this email in a html format",
        from_email=from_email,
        to=to_email,
    )
    email.attach_alternative(html_content, "text/html")
    email.send()

def send_forget_password_mail(user, otp):
    subject='Your Password Reset Mail'
    from_email=settings.DEFAULT_FROM_EMAIL
    to_email=[user.email]

    context = {
        "username" : user.first_name,
        "otp" : otp,
    }

    html_content = render_to_string("emails/forget_password.html", context=context)
    email = EmailMultiAlternatives(
        subject=subject,
        body="Please view this email in a html format",
        from_email=from_email,
        to=to_email
    )
    email.attach_alternative(html_content, 'text/html')
    email.send()

def send_change_password_message(user):
    subject="Change Password Success"
    from_email=settings.DEFAULT_FROM_SETTINGS
    to_email = [user.email]

    context = {
        'username' : user.first_name
    }

    html_content = render_to_string("emails/change_password.html", context=context)

    email = EmailMultiAlternatives(
        subject=subject,
        body="Please vie this email in a html format",
        from_email=from_email,
        to_email = to_email
    )

    email.attach_alternative(html_content, 'text/html')
    email.send()
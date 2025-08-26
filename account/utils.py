from django.core.mail import EmailMultiAlternatives # type: ignore
from django.template.loader import render_to_string # type: ignore
from django.utils.html import strip_tags # type: ignore
from django.conf import settings # type: ignore
import threading

class SendEmailThread(threading.Thread):
    def __init__(self, email):
        self.email = email
        threading.Thread.__init__(self)

    def run(self):
        self.email.send()

def send_activation_email(recipient_email, activation_url):
    subject = "Activate your account on " + settings.SITE_NAME
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [recipient_email]

    # Load the HTML template
    html_content = render_to_string(
        'account/activation_email.html', {'activation_url': activation_url})
    text_content = strip_tags(html_content)

    email = EmailMultiAlternatives(subject, text_content, from_email, to_email)
    email.attach_alternative(html_content, 'text/html')
    SendEmailThread(email).start()

def send_reset_password_email(recipient_email, reset_url):
    subject = 'Reset Your Password on '+settings.SITE_NAME
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [recipient_email]

    # Load the HTML template
    html_content = render_to_string(
        'account/reset_password_email.html', {'reset_url': reset_url})

    # Create the email body with both HTML and plain text versions
    text_content = strip_tags(html_content)
    email = EmailMultiAlternatives(subject, text_content, from_email, to_email)
    email.attach_alternative(html_content, "text/html")
    SendEmailThread(email).start()

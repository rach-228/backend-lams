import random
from django.core.mail import send_mail
from django.conf import settings
from .models import EmailOTP


def generate_otp():
    return str(random.randint(100000, 999999))


def send_otp_email(user):
    code = generate_otp()

    EmailOTP.objects.create(
        user=user,
        code=code
    )

    send_mail(
        subject="Votre code de vérification (2FA)",
        message=f"Votre code de connexion est : {code}\nIl expire dans 5 minutes.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False
    )

"""
Sistem de notificări email pentru licitații.
Trimite email-uri asincron folosind threading (ușor, fără Celery/Redis).
La producție, se poate migra pe Celery.
"""
import threading
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags


def _send_async(subject, html_message, recipient_list):
    """Trimite email într-un thread separat ca să nu blocheze request-ul."""
    plain = strip_tags(html_message)
    try:
        send_mail(
            subject=subject,
            message=plain,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            html_message=html_message,
            fail_silently=True,
        )
    except Exception:
        pass  # Logging se poate adăuga mai târziu


def notifica_outbid(licitatie, bidder_anterior, suma_noua, bidder_nou):
    """
    Trimite notificare email fostului lider al licitației
    că a fost supralicitat.
    """
    if not bidder_anterior or not bidder_anterior.email:
        return
    if bidder_anterior == bidder_nou:
        return

    subject = f'Ai fost supralicitat! Licitație #{licitatie.pk} – {licitatie.porumbel.serie_inel}'
    html_message = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: #1a7a7a; color: white; padding: 24px; text-align: center; border-radius: 12px 12px 0 0;">
            <h1 style="margin: 0; font-size: 22px;">Bursa Voiajorilor</h1>
        </div>
        <div style="background: white; padding: 24px; border: 1px solid #e5e7eb; border-top: none;">
            <p style="color: #374151;">Bună, <strong>{bidder_anterior.first_name or bidder_anterior.username}</strong>!</p>
            <p style="color: #374151;">
                Cineva a plasat o ofertă mai mare decât a ta la licitația pentru
                <strong>{licitatie.porumbel.serie_inel}</strong>.
            </p>
            <div style="background: #fef3c7; border: 1px solid #fcd34d; border-radius: 8px; padding: 16px; margin: 20px 0; text-align: center;">
                <p style="margin: 0; color: #92400e; font-size: 14px;">Noul preț curent</p>
                <p style="margin: 4px 0 0; font-size: 28px; font-weight: bold; color: #92400e;">{suma_noua} RON</p>
            </div>
            <p style="color: #6b7280; font-size: 14px;">
                Nu lăsa porumbelul să-ți scape! Intră în platformă și plasează o ofertă mai bună.
            </p>
            <div style="text-align: center; margin: 24px 0;">
                <a href="https://bursavoiajorilor.ro/licitatii/{licitatie.pk}/"
                   style="display: inline-block; background: #1a7a7a; color: white; padding: 12px 32px; border-radius: 8px; text-decoration: none; font-weight: bold;">
                    Vezi Licitația
                </a>
            </div>
        </div>
        <div style="text-align: center; padding: 16px; color: #9ca3af; font-size: 12px;">
            Nu mai dorești aceste notificări? Poți elimina licitația din lista de urmărire.
        </div>
    </div>
    """

    thread = threading.Thread(
        target=_send_async,
        args=(subject, html_message, [bidder_anterior.email]),
        daemon=True,
    )
    thread.start()


def notifica_castigator(licitatie):
    """
    Trimite notificare email câștigătorului licitației.
    """
    castigator = licitatie.castigator
    if not castigator or not castigator.email:
        return

    subject = f'Felicitări! Ai câștigat licitația #{licitatie.pk} – {licitatie.porumbel.serie_inel}'
    html_message = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: #1a7a7a; color: white; padding: 24px; text-align: center; border-radius: 12px 12px 0 0;">
            <h1 style="margin: 0; font-size: 22px;">Bursa Voiajorilor</h1>
        </div>
        <div style="background: white; padding: 24px; border: 1px solid #e5e7eb; border-top: none;">
            <p style="color: #374151;">Bună, <strong>{castigator.first_name or castigator.username}</strong>!</p>
            <div style="background: #d1fae5; border: 1px solid #6ee7b7; border-radius: 8px; padding: 16px; margin: 20px 0; text-align: center;">
                <p style="margin: 0; color: #065f46; font-size: 18px; font-weight: bold;">
                    Ai câștigat porumbelul {licitatie.porumbel.serie_inel}!
                </p>
                <p style="margin: 8px 0 0; font-size: 24px; font-weight: bold; color: #065f46;">{licitatie.pret_curent} RON</p>
            </div>
            <p style="color: #374151;">
                Vânzătorul <strong>{licitatie.vanzator.username}</strong> te va contacta în curând
                pentru detaliile tranzacției.
            </p>
        </div>
    </div>
    """

    thread = threading.Thread(
        target=_send_async,
        args=(subject, html_message, [castigator.email]),
        daemon=True,
    )
    thread.start()

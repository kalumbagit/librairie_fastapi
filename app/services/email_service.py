"""
app/services/email_service.py
==============================
Service d'envoi d'emails transactionnels.

Architecture :
    - Séparation des responsabilités : uniquement l'envoi d'emails
    - Templates HTML pour emails professionnels
    - Gestion robuste des erreurs SMTP
    - Support multi-provider (Gmail, SendGrid, etc.)

Responsabilités :
    - Envoi d'emails de vérification
    - Envoi d'emails de réinitialisation de mot de passe
    - Envoi de notifications système

Usage :
    email_service = EmailService()
    email_service.send_verification_email(user, token)
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from app.core.config import settings
from app.core.constants import SessionConstants
from app.core.exceptions import EmailDeliveryException
from app.core.logging_config import get_logger
from app.repositories.models import User

# Logger pour tracer les envois d'emails
logger = get_logger(__name__)


class EmailService:
    """
    Service d'envoi d'emails transactionnels.
    
    Gère l'envoi d'emails via SMTP (Gmail par défaut) avec templates HTML
    professionnels et gestion robuste des erreurs.
    
    Attributes:
        smtp_host: Serveur SMTP (ex: smtp.gmail.com)
        smtp_port: Port SMTP (587 pour TLS)
        smtp_user: Identifiant SMTP
        smtp_password: Mot de passe ou App Password
    """
    
    def __init__(self) -> None:
        """Initialise le service avec la configuration SMTP."""
        self.smtp_host = "smtp.gmail.com"
        self.smtp_port = 587
        self.smtp_user = settings.email.gmail_user
        self.smtp_password = settings.email.gmail_app_password
        
        # Validation de la configuration
        if not self.smtp_user or not self.smtp_password:
            logger.warning(
                "⚠️  Configuration email incomplète. "
                "Les emails ne pourront pas être envoyés. "
                "Configurez GMAIL_USER et GMAIL_APP_PASSWORD dans .env"
            )

    # ==========================================================================
    # MÉTHODES PRIVÉES - ENVOI SMTP
    # ==========================================================================

    def _send_email(
        self,
        recipient: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
    ) -> None:
        """
        Envoie un email via SMTP.
        
        Args:
            recipient: Adresse email du destinataire
            subject: Sujet de l'email
            html_content: Contenu HTML de l'email
            text_content: Contenu texte brut (fallback)
        
        Raises:
            EmailDeliveryException: Si l'envoi échoue
        """
        logger.info(f"Envoi email à {recipient}: {subject}")
        
        # Validation de la configuration
        if not self.smtp_user or not self.smtp_password:
            raise EmailDeliveryException(
                recipient=recipient,
                reason="Configuration SMTP manquante",
            )
        
        try:
            # Construction du message MIME
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{settings.branding.brand_name} <{self.smtp_user}>"
            msg["To"] = recipient
            
            # Ajout du contenu texte (fallback)
            if text_content:
                msg.attach(MIMEText(text_content, "plain"))
            
            # Ajout du contenu HTML
            msg.attach(MIMEText(html_content, "html"))
            
            # Connexion et envoi
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()  # Activation TLS
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"✓ Email envoyé avec succès à {recipient}")
        
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"❌ Erreur authentification SMTP: {e}")
            logger.error(f"   Email: {self.smtp_user}")
            logger.error(f"   Vérifiez que :")
            logger.error(f"   1. La validation en 2 étapes est activée sur Gmail")
            logger.error(f"   2. Vous utilisez un 'App Password' (pas le mot de passe Gmail)")
            logger.error(f"   3. Le App Password est correct (16 caractères)")
            raise EmailDeliveryException(
                recipient=recipient,
                reason="Authentification SMTP échouée - Vérifiez vos identifiants Gmail",
            )
        
        except smtplib.SMTPException as e:
            logger.error(f"❌ Erreur SMTP: {e}")
            logger.error(f"   Cela peut être dû à :")
            logger.error(f"   1. Gmail bloque l'accès (connexion suspecte)")
            logger.error(f"   2. Limite d'envoi atteinte")
            logger.error(f"   3. Problème de connexion réseau")
            raise EmailDeliveryException(
                recipient=recipient,
                reason=f"Erreur SMTP: {str(e)}",
            )
        
        except Exception as e:
            logger.error(f"Erreur inattendue lors de l'envoi d'email: {e}")
            raise EmailDeliveryException(
                recipient=recipient,
                reason=f"Erreur inattendue: {str(e)}",
            )

    # ==========================================================================
    # TEMPLATES HTML
    # ==========================================================================

    def _get_base_template(self, title: str, content: str) -> str:
        """
        Template HTML de base pour tous les emails.
        
        Args:
            title: Titre de l'email
            content: Contenu HTML à insérer
        
        Returns:
            HTML complet avec styles inline
        """
        return f"""
        <!DOCTYPE html>
        <html lang="fr">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
        </head>
        <body style="
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background-color: #f5f5f5;
        ">
            <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f5f5f5; padding: 40px 0;">
                <tr>
                    <td align="center">
                        <table width="600" cellpadding="0" cellspacing="0" style="
                            background-color: #ffffff;
                            border-radius: 8px;
                            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                        ">
                            <!-- Header -->
                            <tr>
                                <td style="
                                    background: linear-gradient(135deg, {settings.colors.primary} 0%, {settings.colors.primary_light} 100%);
                                    padding: 30px;
                                    text-align: center;
                                    border-radius: 8px 8px 0 0;
                                ">
                                    <h1 style="
                                        color: #ffffff;
                                        margin: 0;
                                        font-size: 28px;
                                        font-weight: 600;
                                    ">
                                        {settings.branding.brand_logo_emoji} {settings.branding.brand_name}
                                    </h1>
                                </td>
                            </tr>
                            
                            <!-- Content -->
                            <tr>
                                <td style="padding: 40px 30px;">
                                    {content}
                                </td>
                            </tr>
                            
                            <!-- Footer -->
                            <tr>
                                <td style="
                                    background-color: #f8f9fa;
                                    padding: 20px 30px;
                                    text-align: center;
                                    border-radius: 0 0 8px 8px;
                                    border-top: 1px solid #e5e7eb;
                                ">
                                    <p style="
                                        margin: 0;
                                        font-size: 12px;
                                        color: #6b7280;
                                    ">
                                        {settings.branding.footer_copyright}
                                    </p>
                                </td>
                            </tr>
                        </table>
                    </td>
                </tr>
            </table>
        </body>
        </html>
        """

    # ==========================================================================
    # EMAILS TRANSACTIONNELS
    # ==========================================================================

    def send_verification_email(self, user: User, token: str) -> None:
        """
        Envoie un email de vérification d'adresse email.
        
        L'email contient un lien avec un token JWT permettant de confirmer
        l'adresse email et d'activer le compte.
        
        Args:
            user: Utilisateur destinataire
            token: Token JWT de vérification
        
        Raises:
            EmailDeliveryException: Si l'envoi échoue
        """
        logger.info(f"Préparation email de vérification pour {user.email}")
        
        # Construction de l'URL de vérification
        base_url = getattr(settings, "base_url", "http://localhost:8000")
        verify_url = f"{base_url}/set-password?token={token}"
        
        # Contenu de l'email
        content = f"""
        <h2 style="color: #1f2937; margin-top: 0;">Bienvenue !</h2>
        
        <p style="color: #4b5563; font-size: 16px; line-height: 1.6;">
            Merci de vous être inscrit sur <strong>{settings.branding.brand_name}</strong>.
            Pour activer votre compte et définir votre mot de passe, veuillez cliquer sur le bouton ci-dessous :
        </p>
        
        <table width="100%" cellpadding="0" cellspacing="0" style="margin: 30px 0;">
            <tr>
                <td align="center">
                    <a href="{verify_url}" style="
                        display: inline-block;
                        background-color: {settings.colors.primary};
                        color: #ffffff;
                        padding: 14px 32px;
                        text-decoration: none;
                        border-radius: 6px;
                        font-weight: 600;
                        font-size: 16px;
                    ">
                        Activer mon compte
                    </a>
                </td>
            </tr>
        </table>
        
        <p style="color: #6b7280; font-size: 14px; line-height: 1.6;">
            Si le bouton ne fonctionne pas, copiez et collez ce lien dans votre navigateur :<br>
            <a href="{verify_url}" style="color: {settings.colors.primary}; word-break: break-all;">
                {verify_url}
            </a>
        </p>
        
        <div style="
            background-color: #fef3c7;
            border-left: 4px solid #f59e0b;
            padding: 12px 16px;
            margin: 20px 0;
            border-radius: 4px;
        ">
            <p style="margin: 0; color: #92400e; font-size: 14px;">
                ⏱️ Ce lien expirera dans <strong>{SessionConstants.EMAIL_VERIFICATION_TTL_HOURS} heures</strong>.
            </p>
        </div>
        
        <p style="color: #9ca3af; font-size: 13px; margin-top: 30px;">
            Si vous n'êtes pas à l'origine de cette demande, ignorez simplement cet email.
        </p>
        """
        
        html = self._get_base_template(
            title="Vérification de votre adresse email",
            content=content,
        )
        
        self._send_email(
            recipient=user.email,
            subject="Vérification de votre adresse email",
            html_content=html,
        )

    def send_password_reset_email(self, user: User, token: str) -> None:
        """
        Envoie un email de réinitialisation de mot de passe.
        
        Args:
            user: Utilisateur destinataire
            token: Token JWT de réinitialisation
        
        Raises:
            EmailDeliveryException: Si l'envoi échoue
        """
        logger.info(f"Préparation email de reset password pour {user.email}")
        
        base_url = getattr(settings, "base_url", "http://localhost:8000")
        reset_url = f"{base_url}/reset-password?token={token}"
        
        content = f"""
        <h2 style="color: #1f2937; margin-top: 0;">Réinitialisation de mot de passe</h2>
        
        <p style="color: #4b5563; font-size: 16px; line-height: 1.6;">
            Vous avez demandé à réinitialiser votre mot de passe.
            Cliquez sur le bouton ci-dessous pour définir un nouveau mot de passe :
        </p>
        
        <table width="100%" cellpadding="0" cellspacing="0" style="margin: 30px 0;">
            <tr>
                <td align="center">
                    <a href="{reset_url}" style="
                        display: inline-block;
                        background-color: {settings.colors.primary};
                        color: #ffffff;
                        padding: 14px 32px;
                        text-decoration: none;
                        border-radius: 6px;
                        font-weight: 600;
                        font-size: 16px;
                    ">
                        Réinitialiser mon mot de passe
                    </a>
                </td>
            </tr>
        </table>
        
        <div style="
            background-color: #fee2e2;
            border-left: 4px solid #ef4444;
            padding: 12px 16px;
            margin: 20px 0;
            border-radius: 4px;
        ">
            <p style="margin: 0; color: #991b1b; font-size: 14px;">
                🔒 Ce lien expirera dans <strong>{SessionConstants.PASSWORD_RESET_TTL_HOURS} heure(s)</strong>.
            </p>
        </div>
        
        <p style="color: #9ca3af; font-size: 13px; margin-top: 30px;">
            Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.
            Votre mot de passe actuel reste inchangé.
        </p>
        """
        
        html = self._get_base_template(
            title="Réinitialisation de mot de passe",
            content=content,
        )
        
        self._send_email(
            recipient=user.email,
            subject="Réinitialisation de votre mot de passe",
            html_content=html,
        )

    def send_welcome_email(self, user: User) -> None:
        """
        Envoie un email de bienvenue après activation du compte.
        
        Args:
            user: Utilisateur destinataire
        
        Raises:
            EmailDeliveryException: Si l'envoi échoue
        """
        logger.info(f"Préparation email de bienvenue pour {user.email}")
        
        content = f"""
        <h2 style="color: #1f2937; margin-top: 0;">Bienvenue sur {settings.branding.brand_name} ! 🎉</h2>
        
        <p style="color: #4b5563; font-size: 16px; line-height: 1.6;">
            Votre compte est maintenant actif. Vous pouvez dès à présent explorer notre catalogue
            et profiter de toutes les fonctionnalités de la plateforme.
        </p>
        
        <p style="color: #4b5563; font-size: 16px; line-height: 1.6;">
            Bonne découverte !
        </p>
        """
        
        html = self._get_base_template(
            title="Bienvenue",
            content=content,
        )
        
        self._send_email(
            recipient=user.email,
            subject=f"Bienvenue sur {settings.branding.brand_name}",
            html_content=html,
        )

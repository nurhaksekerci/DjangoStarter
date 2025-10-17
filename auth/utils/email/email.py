

from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def send_verification_email(user_email, verification_link):
    """
    E-posta doğrulama linki gönderir
    """
    try:
        subject = 'E-posta Adresinizi Doğrulayın'
        
        # HTML içeriği oluştur
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #007bff;">E-posta Doğrulama</h2>
                <p>Merhaba,</p>
                <p>Hesabınızı aktifleştirmek için aşağıdaki bağlantıya tıklayın:</p>
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{verification_link}" 
                       style="background-color: #007bff; color: white; padding: 12px 30px; 
                              text-decoration: none; border-radius: 5px; display: inline-block;">
                        E-posta Adresimi Doğrula
                    </a>
                </div>
                <p>Bu bağlantı 24 saat geçerlidir.</p>
                <p>Eğer bu talebi siz yapmadıysanız, bu e-postayı görmezden gelebilirsiniz.</p>
                <hr style="margin: 20px 0; border: none; border-top: 1px solid #eee;">
                <p style="font-size: 12px; color: #666;">
                    Bu otomatik bir e-postadır, lütfen yanıtlamayın.
                </p>
            </div>
        </body>
        </html>
        """
        
        # Düz metin versiyonu
        text_content = f"""
        E-posta Doğrulama
        
        Merhaba,
        
        Hesabınızı aktifleştirmek için aşağıdaki bağlantıya tıklayın:
        {verification_link}
        
        Bu bağlantı 24 saat geçerlidir.
        
        Eğer bu talebi siz yapmadıysanız, bu e-postayı görmezden gelebilirsiniz.
        """
        
        # E-posta gönder
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        
        logger.info(f"Verification email sent to: {user_email}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending verification email to {user_email}: {str(e)}")
        return False


def send_password_reset_email(user_email, reset_link):
    """
    Şifre sıfırlama linki gönderir
    """
    try:
        subject = 'Şifre Sıfırlama Talebi'
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #dc3545;">Şifre Sıfırlama</h2>
                <p>Merhaba,</p>
                <p>Şifrenizi sıfırlamak için bir talepte bulundunuz. Aşağıdaki bağlantıya tıklayarak yeni şifrenizi belirleyebilirsiniz:</p>
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{reset_link}" 
                       style="background-color: #dc3545; color: white; padding: 12px 30px; 
                              text-decoration: none; border-radius: 5px; display: inline-block;">
                        Şifremi Sıfırla
                    </a>
                </div>
                <p>Bu bağlantı 1 saat geçerlidir.</p>
                <p><strong>Güvenlik uyarısı:</strong> Eğer bu talebi siz yapmadıysanız, hesabınızın güvenliği için derhal bizimle iletişime geçin.</p>
                <hr style="margin: 20px 0; border: none; border-top: 1px solid #eee;">
                <p style="font-size: 12px; color: #666;">
                    Bu otomatik bir e-postadır, lütfen yanıtlamayın.
                </p>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        Şifre Sıfırlama
        
        Merhaba,
        
        Şifrenizi sıfırlamak için bir talepte bulundunuz. Aşağıdaki bağlantıya tıklayarak yeni şifrenizi belirleyebilirsiniz:
        {reset_link}
        
        Bu bağlantı 1 saat geçerlidir.
        
        Güvenlik uyarısı: Eğer bu talebi siz yapmadıysanız, hesabınızın güvenliği için derhal bizimle iletişime geçin.
        """
        
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        
        logger.info(f"Password reset email sent to: {user_email}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending password reset email to {user_email}: {str(e)}")
        return False


def send_welcome_email(user_email, user_name=None):
    """
    Hoş geldin e-postası gönderir
    """
    try:
        subject = 'Hoş Geldiniz! 🎉'
        
        name_part = f" {user_name}" if user_name else ""
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #28a745;">Hoş Geldiniz{name_part}! 🎉</h2>
                <p>Aramıza katıldığınız için teşekkür ederiz!</p>
                <p>Hesabınız başarıyla oluşturuldu ve e-posta adresiniz doğrulandı. Artık tüm özelliklerimizi kullanmaya başlayabilirsiniz.</p>
                
                <div style="background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0;">
                    <h3 style="color: #495057; margin-top: 0;">İlk adımlar:</h3>
                    <ul style="color: #666;">
                        <li>Profil bilgilerinizi tamamlayın</li>
                        <li>Güvenlik ayarlarınızı gözden geçirin</li>
                        <li>İki faktörlü kimlik doğrulamayı etkinleştirin</li>
                    </ul>
                </div>
                
                <p>Herhangi bir sorunuz varsa, destek ekibimiz size yardımcı olmaktan memnuniyet duyar.</p>
                
                <hr style="margin: 20px 0; border: none; border-top: 1px solid #eee;">
                <p style="font-size: 12px; color: #666;">
                    Bu otomatik bir e-postadır, lütfen yanıtlamayın.
                </p>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        Hoş Geldiniz{name_part}! 🎉
        
        Aramıza katıldığınız için teşekkür ederiz!
        
        Hesabınız başarıyla oluşturuldu ve e-posta adresiniz doğrulandı. Artık tüm özelliklerimizi kullanmaya başlayabilirsiniz.
        
        İlk adımlar:
        - Profil bilgilerinizi tamamlayın
        - Güvenlik ayarlarınızı gözden geçirin
        - İki faktörlü kimlik doğrulamayı etkinleştirin
        
        Herhangi bir sorunuz varsa, destek ekibimiz size yardımcı olmaktan memnuniyet duyar.
        """
        
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        
        logger.info(f"Welcome email sent to: {user_email}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending welcome email to {user_email}: {str(e)}")
        return False


def send_account_deletion_email(user_email, user_name=None):
    """
    Hesap silme onay e-postası gönderir
    """
    try:
        subject = 'Hesap Silme Onayı'
        
        name_part = f" {user_name}" if user_name else ""
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #dc3545;">Hesap Silme Onayı</h2>
                <p>Merhaba{name_part},</p>
                <p>Hesabınız talebiniz doğrultusunda kalıcı olarak silinmiştir.</p>
                
                <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 0; color: #856404;">
                        <strong>Önemli:</strong> Bu işlem geri alınamaz. Tüm verileriniz kalıcı olarak silinmiştir.
                    </p>
                </div>
                
                <p>Bizimle geçirdiğiniz süre için teşekkür ederiz. Gelecekte tekrar aramıza katılmak isterseniz, yeni bir hesap oluşturabilirsiniz.</p>
                
                <hr style="margin: 20px 0; border: none; border-top: 1px solid #eee;">
                <p style="font-size: 12px; color: #666;">
                    Bu otomatik bir e-postadır, lütfen yanıtlamayın.
                </p>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        Hesap Silme Onayı
        
        Merhaba{name_part},
        
        Hesabınız talebiniz doğrultusunda kalıcı olarak silinmiştir.
        
        Önemli: Bu işlem geri alınamaz. Tüm verileriniz kalıcı olarak silinmiştir.
        
        Bizimle geçirdiğiniz süre için teşekkür ederiz. Gelecekte tekrar aramıza katılmak isterseniz, yeni bir hesap oluşturabilirsiniz.
        """
        
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        
        logger.info(f"Account deletion email sent to: {user_email}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending account deletion email to {user_email}: {str(e)}")
        return False


def send_notification_email(user_email, subject, message, is_html=False):
    """
    Genel bildirim e-postası gönderir
    """
    try:
        if is_html:
            # HTML e-posta
            text_content = strip_tags(message)
            msg = EmailMultiAlternatives(
                subject,
                text_content,
                settings.DEFAULT_FROM_EMAIL,
                [user_email]
            )
            msg.attach_alternative(message, "text/html")
            msg.send()
        else:
            # Düz metin e-posta
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [user_email],
                fail_silently=False,
            )
        
        logger.info(f"Notification email sent to: {user_email}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending notification email to {user_email}: {str(e)}")
        return False


def send_security_alert_email(user_email, alert_type, details=None):
    """
    Güvenlik uyarısı e-postası gönderir
    """
    try:
        subject = 'Güvenlik Uyarısı'
        
        alert_messages = {
            'suspicious_login': 'Hesabınızda şüpheli bir giriş tespit edildi.',
            'password_changed': 'Hesap şifreniz değiştirildi.',
            'account_locked': 'Hesabınız güvenlik nedeniyle kilitlendi.',
            'failed_login_attempts': 'Hesabınızda çoklu başarısız giriş denemeleri tespit edildi.',
        }
        
        alert_message = alert_messages.get(alert_type, 'Hesabınızla ilgili bir güvenlik uyarısı var.')
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #dc3545;">🔒 Güvenlik Uyarısı</h2>
                <p><strong>{alert_message}</strong></p>
                
                {f"<p><strong>Detaylar:</strong> {details}</p>" if details else ""}
                
                <div style="background-color: #f8d7da; border: 1px solid #f5c6cb; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 0; color: #721c24;">
                        <strong>Ne yapmalısınız:</strong><br>
                        • Eğer bu işlemi siz yaptıysanız, herhangi bir şey yapmanıza gerek yok<br>
                        • Eğer bu işlemi siz yapmadıysanız, derhal şifrenizi değiştirin<br>
                        • Şüpheli aktivite devam ederse bizimle iletişime geçin
                    </p>
                </div>
                
                <hr style="margin: 20px 0; border: none; border-top: 1px solid #eee;">
                <p style="font-size: 12px; color: #666;">
                    Bu otomatik bir güvenlik e-postasıdır, lütfen yanıtlamayın.
                </p>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        🔒 Güvenlik Uyarısı
        
        {alert_message}
        
        {f"Detaylar: {details}" if details else ""}
        
        Ne yapmalısınız:
        • Eğer bu işlemi siz yaptıysanız, herhangi bir şey yapmanıza gerek yok
        • Eğer bu işlemi siz yapmadıysanız, derhal şifrenizi değiştirin
        • Şüpheli aktivite devam ederse bizimle iletişime geçin
        """
        
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        
        logger.info(f"Security alert email sent to: {user_email}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending security alert email to {user_email}: {str(e)}")
        return False


def send_2fa_verification_email(user_email, verification_code, user_name=None):
    """
    2FA etkinleştirme için 6 haneli doğrulama kodu gönderir
    """
    try:
        subject = '2FA Etkinleştirme - Doğrulama Kodu'
        
        # HTML içeriği oluştur
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="text-align: center; margin-bottom: 30px;">
                    <h2 style="color: #28a745; margin-bottom: 10px;">🔐 İki Faktörlü Doğrulama</h2>
                    <p style="color: #666; margin: 0;">Hesap Güvenliği Etkinleştirme</p>
                </div>
                
                <div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; margin: 20px 0;">
                    <p>Merhaba{f" {user_name}" if user_name else ""},</p>
                    <p>İki faktörlü doğrulamayı etkinleştirmek için aşağıdaki 6 haneli kodu kullanın:</p>
                </div>
                
                <div style="text-align: center; margin: 30px 0; padding: 30px; background-color: #e8f5e8; border-radius: 15px; border: 2px dashed #28a745;">
                    <div style="font-size: 36px; font-weight: bold; font-family: 'Courier New', monospace; color: #28a745; letter-spacing: 8px; margin-bottom: 10px;">
                        {verification_code}
                    </div>
                    <p style="margin: 0; color: #666; font-size: 14px;">Doğrulama Kodu</p>
                </div>
                
                <div style="background-color: #fff3cd; padding: 15px; border-radius: 8px; border-left: 4px solid #ffc107; margin: 20px 0;">
                    <p style="margin: 0; color: #856404;"><strong>⚠️ Önemli Güvenlik Bilgisi:</strong></p>
                    <ul style="color: #856404; margin: 10px 0 0 20px; padding: 0;">
                        <li>Bu kod 10 dakika içinde geçerliliğini yitirecektir</li>
                        <li>Kodu kimseyle paylaşmayın</li>
                        <li>Bu isteği siz yapmadıysanız, derhal şifrenizi değiştirin</li>
                    </ul>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <p style="color: #666; font-size: 14px;">
                        2FA etkinleştirildikten sonra hesabınızın güvenliği %99.9 artacaktır.
                    </p>
                </div>
                
                <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
                <div style="text-align: center;">
                    <p style="font-size: 12px; color: #666; margin: 0;">
                        Bu otomatik bir e-postadır, lütfen yanıtlamayın.<br>
                        Django Starter - Güvenli Giriş Sistemi
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Düz metin versiyonu
        text_content = f"""
        İki Faktörlü Doğrulama - Doğrulama Kodu
        
        Merhaba{f" {user_name}" if user_name else ""},
        
        İki faktörlü doğrulamayı etkinleştirmek için aşağıdaki 6 haneli kodu kullanın:
        
        DOĞRULAMA KODU: {verification_code}
        
        ÖNEMLİ GÜVENLİK BİLGİSİ:
        • Bu kod 10 dakika içinde geçerliliğini yitirecektir
        • Kodu kimseyle paylaşmayın  
        • Bu isteği siz yapmadıysanız, derhal şifrenizi değiştirin
        
        2FA etkinleştirildikten sonra hesabınızın güvenliği %99.9 artacaktır.
        
        Bu otomatik bir e-postadır, lütfen yanıtlamayın.
        Django Starter - Güvenli Giriş Sistemi
        """
        
        # E-posta gönder
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        
        logger.info(f"2FA verification email sent to: {user_email}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending 2FA verification email to {user_email}: {str(e)}")
        return False


def send_2fa_login_email(user_email, verification_code, user_name=""):
    """
    2FA giriş doğrulama kodu e-postası gönderir
    """
    try:
        subject = '2FA Giriş Doğrulama Kodu'
        
        # HTML içeriği oluştur
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="text-align: center; margin-bottom: 30px;">
                    <h2 style="color: #28a745; margin: 0;">🔐 2FA Giriş Doğrulama</h2>
                </div>
                
                <p>Merhaba{' ' + user_name if user_name else ''},</p>
                
                <p>Hesabınıza giriş yapmak için aşağıdaki 6 haneli doğrulama kodunu kullanın:</p>
                
                <div style="text-align: center; margin: 30px 0;">
                    <div style="background-color: #f8f9fa; border: 2px solid #28a745; 
                                border-radius: 10px; padding: 20px; display: inline-block;">
                        <span style="font-size: 32px; font-weight: bold; color: #28a745; 
                                     letter-spacing: 5px; font-family: monospace;">
                            {verification_code}
                        </span>
                    </div>
                </div>
                
                <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; 
                            border-radius: 5px; padding: 15px; margin: 20px 0;">
                    <p style="margin: 0; font-size: 14px; color: #856404;">
                        <strong>⚠️ Güvenlik Uyarısı:</strong><br>
                        • Bu kod 10 dakika geçerlidir<br>
                        • Kodu kimseyle paylaşmayın<br>
                        • Bu giriş talebi siz değilseniz, şifrenizi değiştirin
                    </p>
                </div>
                
                <p style="font-size: 14px; color: #666;">
                    Giriş sayfasında bu kodu girerek hesabınıza erişebilirsiniz.
                </p>
                
                <hr style="margin: 20px 0; border: none; border-top: 1px solid #eee;">
                <p style="font-size: 12px; color: #666;">
                    Bu otomatik bir e-postadır, lütfen yanıtlamayın.
                </p>
            </div>
        </body>
        </html>
        """
        
        # Düz metin versiyonu
        text_content = f"""
        2FA Giriş Doğrulama Kodu
        
        Merhaba{' ' + user_name if user_name else ''},
        
        Hesabınıza giriş yapmak için aşağıdaki 6 haneli doğrulama kodunu kullanın:
        
        {verification_code}
        
        Güvenlik Uyarısı:
        • Bu kod 10 dakika geçerlidir
        • Kodu kimseyle paylaşmayın
        • Bu giriş talebi siz değilseniz, şifrenizi değiştirin
        
        Giriş sayfasında bu kodu girerek hesabınıza erişebilirsiniz.
        
        Bu otomatik bir e-postadır, lütfen yanıtlamayın.
        """
        
        # E-posta gönder
        msg = EmailMultiAlternatives(
            subject,
            text_content,
            settings.DEFAULT_FROM_EMAIL,
            [user_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        
        logger.info(f"2FA login email sent to: {user_email}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending 2FA login email to {user_email}: {str(e)}")
        return False
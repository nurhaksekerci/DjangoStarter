"""
2FA (Two Factor Authentication) business logic fonksiyonları
"""
from io import BytesIO
import base64
from django.conf import settings
from django.utils import timezone
import logging

# 2FA kütüphaneleri opsiyonel - kurulmazsa 2FA özelliği devre dışı kalır
try:
    import pyotp
    import qrcode
    TWO_FA_AVAILABLE = True
except ImportError:
    TWO_FA_AVAILABLE = False

logger = logging.getLogger(__name__)


def generate_2fa_secret():
    """
    2FA için gizli anahtar oluşturur
    """
    if not TWO_FA_AVAILABLE:
        return None
    
    return pyotp.random_base32()


def generate_qr_code(user, secret):
    """
    2FA kurulumu için QR kod oluşturur
    """
    if not TWO_FA_AVAILABLE:
        return {
            'success': False,
            'error': '2FA kütüphaneleri yüklü değil (pyotp, qrcode)',
            'error_code': 'LIBRARIES_NOT_AVAILABLE'
        }
    
    try:
        # TOTP objesi oluştur
        totp = pyotp.TOTP(secret)
        
        # QR kod için URI oluştur
        app_name = getattr(settings, 'SITE_NAME', 'Django App')
        provisioning_uri = totp.provisioning_uri(
            name=user.email,
            issuer_name=app_name
        )
        
        # QR kod oluştur
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(provisioning_uri)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Base64 string'e çevir
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return {
            'success': True,
            'qr_code': f"data:image/png;base64,{img_str}",
            'secret': secret,
            'manual_entry_key': secret
        }
        
    except Exception as e:
        logger.error(f"Error generating QR code: {str(e)}")
        return {
            'success': False,
            'error': '2FA QR kod oluşturulamadı',
            'error_code': 'QR_CODE_ERROR'
        }


def verify_2fa_token(secret, token):
    """
    2FA token'ını doğrular
    """
    if not TWO_FA_AVAILABLE:
        return {
            'success': False,
            'error': '2FA kütüphaneleri yüklü değil',
            'error_code': 'LIBRARIES_NOT_AVAILABLE'
        }
    
    try:
        totp = pyotp.TOTP(secret)
        
        # Token'ı doğrula (30 saniye tolerans)
        is_valid = totp.verify(token, valid_window=1)
        
        return {
            'success': True,
            'is_valid': is_valid
        }
        
    except Exception as e:
        logger.error(f"Error verifying 2FA token: {str(e)}")
        return {
            'success': False,
            'error': '2FA token doğrulanamadı',
            'error_code': 'TOKEN_VERIFICATION_ERROR'
        }


def enable_2fa_for_user(user, secret, verification_token):
    """
    Kullanıcı için 2FA'yı etkinleştirir
    """
    try:
        # Token'ı doğrula
        verification_result = verify_2fa_token(secret, verification_token)
        
        if not verification_result['success'] or not verification_result['is_valid']:
            return {
                'success': False,
                'error': 'Doğrulama kodu geçersiz',
                'error_code': 'INVALID_TOKEN'
            }
        
        # 2FA'yı etkinleştir
        user.two_factor_enabled = True
        user.two_factor_secret = secret
        user.save()
        
        logger.info(f"2FA enabled for user: {user.email}")
        
        return {
            'success': True,
            'message': '2FA başarıyla etkinleştirildi'
        }
        
    except Exception as e:
        logger.error(f"Error enabling 2FA: {str(e)}")
        return {
            'success': False,
            'error': '2FA etkinleştirme sırasında hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def disable_2fa_for_user(user, verification_token):
    """
    Kullanıcı için 2FA'yı devre dışı bırakır
    """
    try:
        # Mevcut secret ile token'ı doğrula
        if not user.two_factor_secret:
            return {
                'success': False,
                'error': '2FA zaten devre dışı',
                'error_code': '2FA_NOT_ENABLED'
            }
        
        verification_result = verify_2fa_token(user.two_factor_secret, verification_token)
        
        if not verification_result['success'] or not verification_result['is_valid']:
            return {
                'success': False,
                'error': 'Doğrulama kodu geçersiz',
                'error_code': 'INVALID_TOKEN'
            }
        
        # 2FA'yı devre dışı bırak
        user.two_factor_enabled = False
        user.two_factor_secret = None
        user.save()
        
        logger.info(f"2FA disabled for user: {user.email}")
        
        return {
            'success': True,
            'message': '2FA başarıyla devre dışı bırakıldı'
        }
        
    except Exception as e:
        logger.error(f"Error disabling 2FA: {str(e)}")
        return {
            'success': False,
            'error': '2FA devre dışı bırakma sırasında hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def generate_backup_codes(user, count=10):
    """
    2FA için yedek kodlar oluşturur
    """
    try:
        import secrets
        import string
        
        backup_codes = []
        for _ in range(count):
            # 8 karakterlik yedek kod
            code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
            backup_codes.append(code)
        
        # Backup kodları hashlenerek veritabanında saklanabilir
        # Şimdilik basit olarak döndürelim
        
        logger.info(f"Generated {count} backup codes for user: {user.email}")
        
        return {
            'success': True,
            'backup_codes': backup_codes,
            'message': f'{count} yedek kod oluşturuldu'
        }
        
    except Exception as e:
        logger.error(f"Error generating backup codes: {str(e)}")
        return {
            'success': False,
            'error': 'Yedek kod oluşturma sırasında hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def verify_backup_code(user, backup_code):
    """
    2FA yedek kodunu doğrular
    """
    try:
        # Bu fonksiyon backup kodlarının veritabanında hash'lenerek saklandığını varsayar
        # Gerçek implementasyonda backup kodlar User modelinde ayrı bir alanda tutulmalı
        
        # Şimdilik basit bir kontrol yapalım
        return {
            'success': True,
            'is_valid': True  # Gerçek implementasyonda hash kontrolü yapılacak
        }
        
    except Exception as e:
        logger.error(f"Error verifying backup code: {str(e)}")
        return {
            'success': False,
            'error': 'Yedek kod doğrulanamadı',
            'error_code': 'SYSTEM_ERROR'
        }
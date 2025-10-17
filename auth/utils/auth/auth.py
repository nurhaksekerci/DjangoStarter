
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


def login_user(request, email, password):
    """
    Kullanıcı giriş işlemini gerçekleştirir
    """
    try:
        from auth.models import User
        
        # E-posta ile kullanıcıyı bul
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return {
                'success': False,
                'error': 'Geçersiz e-posta adresi veya şifre',
                'error_code': 'INVALID_CREDENTIALS'
            }
        
        # Hesap kilitli mi kontrol et
        if user.is_locked:
            return {
                'success': False,
                'error': 'Hesabınız geçici olarak kilitlenmiştir',
                'error_code': 'ACCOUNT_LOCKED'
            }
        
        # Şifre doğrulama
        if not user.check_password(password):
            # Başarısız giriş sayısını artır
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.is_locked = True
                user.save()
                return {
                    'success': False,
                    'error': 'Çok fazla başarısız giriş. Hesabınız kilitlenmiştir',
                    'error_code': 'ACCOUNT_LOCKED'
                }
            user.save()
            return {
                'success': False,
                'error': 'Geçersiz e-posta adresi veya şifre',
                'error_code': 'INVALID_CREDENTIALS'
            }
        
        # E-posta doğrulanmış mı kontrol et
        if not user.email_verified:
            # Yeni doğrulama e-postası gönder
            from auth.utils.email.email import send_verification_email
            from django.conf import settings
            
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            verification_link = f"{settings.SITE_URL}/auth/verify-email/{uid}/{token}/"
            
            try:
                send_verification_email(user.email, verification_link)
                logger.info(f"New verification email sent to: {user.email}")
            except Exception as e:
                logger.error(f"Failed to send verification email: {str(e)}")
            
            return {
                'success': False,
                'error': 'E-posta adresinizi doğrulamanız gerekiyor. Yeni doğrulama linki e-posta adresinize gönderildi.',
                'error_code': 'EMAIL_NOT_VERIFIED'
            }
        
        # 2FA kontrol et
        if user.two_factor_enabled:
            from django.core.cache import cache
            import random
            
            # 6 haneli doğrulama kodu oluştur
            verification_code = f"{random.randint(100000, 999999)}"
            
            # Kodu cache'de sakla (10 dakika)
            cache_key = f"2fa_login_code_{user.id}"
            cache.set(cache_key, verification_code, 600)  # 10 dakika
            
            # E-posta ile kod gönder
            from auth.utils.email.email import send_2fa_login_email
            try:
                send_2fa_login_email(user.email, verification_code, user.first_name)
                logger.info(f"2FA login code sent to: {user.email}")
            except Exception as e:
                logger.error(f"Failed to send 2FA login email: {str(e)}")
            
            # Session'da kullanıcı bilgisini geçici olarak sakla
            request.session['pending_2fa_user_id'] = user.id
            request.session['pending_2fa_timestamp'] = timezone.now().timestamp()
            
            return {
                'success': False,
                'error': '2FA doğrulama kodu e-posta adresinize gönderildi.',
                'error_code': '2FA_REQUIRED',
                'redirect_url': '/auth/2fa/verify/',
                'user_email': user.email
            }
        
        # Başarılı giriş (2FA yok)
        login(request, user)
        
        # Giriş bilgilerini güncelle
        user.failed_login_attempts = 0
        user.is_locked = False
        user.login_count += 1
        user.last_login = timezone.now()
        
        # IP ve User Agent bilgilerini kaydet
        user.last_ip = get_client_ip(request)
        user.last_user_agent = request.META.get('HTTP_USER_AGENT', '')
        user.save()
        
        logger.info(f"Successful login for user: {user.email}")
        
        return {
            'success': True,
            'user': user,
            'message': 'Giriş başarılı'
        }
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return {
            'success': False,
            'error': 'Giriş sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def register_user(email, password, first_name, last_name, **extra_fields):
    """
    Yeni kullanıcı kaydı oluşturur
    """
    try:
        from auth.models import User
        from auth.utils.email.email import send_verification_email
        
        # E-posta zaten kayıtlı mı kontrol et
        if User.objects.filter(email=email).exists():
            return {
                'success': False,
                'error': 'Bu e-posta adresi zaten kayıtlı',
                'error_code': 'EMAIL_EXISTS'
            }
        
        # Kullanıcı oluştur
        user = User.objects.create_user(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            **extra_fields
        )
        
        # E-posta doğrulama token'ı oluştur
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        
        # Doğrulama e-postası gönder
        from django.conf import settings
        verification_link = f"{settings.SITE_URL}/auth/verify-email/{uid}/{token}/"
        send_verification_email(user.email, verification_link)
        
        logger.info(f"New user registered: {user.email}")
        
        return {
            'success': True,
            'user': user,
            'message': 'Kayıt başarılı. E-posta adresinizi doğrulayın.',
            'verification_token': token,
            'verification_uid': uid
        }
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return {
            'success': False,
            'error': 'Kayıt sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def verify_email(uid, token):
    """
    E-posta doğrulama işlemini gerçekleştirir
    """
    try:
        from auth.models import User
        
        # UID'den user ID'sini çöz
        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return {
                'success': False,
                'error': 'Geçersiz doğrulama linki',
                'error_code': 'INVALID_LINK'
            }
        
        # Token doğrula
        if not default_token_generator.check_token(user, token):
            return {
                'success': False,
                'error': 'Doğrulama linki geçersiz veya süresi dolmuş',
                'error_code': 'INVALID_TOKEN'
            }
        
        # E-posta zaten doğrulanmış mı?
        if user.email_verified:
            return {
                'success': False,
                'error': 'E-posta adresi zaten doğrulanmış',
                'error_code': 'ALREADY_VERIFIED'
            }
        
        # E-posta doğrulamasını tamamla
        user.email_verified = True
        user.save()
        
        logger.info(f"Email verified for user: {user.email}")
        
        return {
            'success': True,
            'user': user,
            'message': 'E-posta adresiniz başarıyla doğrulandı'
        }
        
    except Exception as e:
        logger.error(f"Email verification error: {str(e)}")
        return {
            'success': False,
            'error': 'Doğrulama sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def reset_password_request(email):
    """
    Şifre sıfırlama talebi oluşturur
    """
    try:
        from auth.models import User
        from auth.utils.email.email import send_password_reset_email
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # Güvenlik amacıyla kullanıcı bulunamasa bile başarılı mesajı ver
            return {
                'success': True,
                'message': 'Şifre sıfırlama linki e-posta adresinize gönderildi'
            }
        
        # Token oluştur
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        
        # Şifre sıfırlama e-postası gönder
        from django.conf import settings
        reset_link = f"{settings.SITE_URL}/auth/reset-password/{uid}/{token}/"
        send_password_reset_email(user.email, reset_link)
        
        logger.info(f"Password reset requested for user: {user.email}")
        
        return {
            'success': True,
            'message': 'Şifre sıfırlama linki e-posta adresinize gönderildi'
        }
        
    except Exception as e:
        logger.error(f"Password reset request error: {str(e)}")
        return {
            'success': False,
            'error': 'Şifre sıfırlama talebi sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def check_password_reset_token(uid, token):
    """
    Şifre sıfırlama token'ının geçerliliğini kontrol eder (token'ı tüketmez)
    """
    try:
        from auth.models import User
        
        # UID'den user ID'sini çöz
        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return {
                'success': False,
                'error': 'Geçersiz şifre sıfırlama linki',
                'error_code': 'INVALID_LINK'
            }
        
        # Token doğrula
        if not default_token_generator.check_token(user, token):
            return {
                'success': False,
                'error': 'Şifre sıfırlama linki geçersiz veya süresi dolmuş',
                'error_code': 'INVALID_TOKEN'
            }
        
        return {
            'success': True,
            'user': user
        }
        
    except Exception as e:
        logger.error(f"Token check error: {str(e)}")
        return {
            'success': False,
            'error': 'Token kontrolü sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def reset_password_confirm(uid, token, new_password):
    """
    Şifre sıfırlama işlemini tamamlar
    """
    try:
        from auth.models import User
        
        # Boş şifre ile çağrılıyorsa, sadece token kontrolü yap
        if not new_password:
            return check_password_reset_token(uid, token)
        
        # UID'den user ID'sini çöz
        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return {
                'success': False,
                'error': 'Geçersiz şifre sıfırlama linki',
                'error_code': 'INVALID_LINK'
            }
        
        # Token doğrula
        if not default_token_generator.check_token(user, token):
            return {
                'success': False,
                'error': 'Şifre sıfırlama linki geçersiz veya süresi dolmuş',
                'error_code': 'INVALID_TOKEN'
            }
        
        # Yeni şifreyi kaydet
        user.set_password(new_password)
        user.failed_login_attempts = 0
        user.is_locked = False
        user.save()
        
        logger.info(f"Password reset completed for user: {user.email}")
        
        return {
            'success': True,
            'user': user,
            'message': 'Şifreniz başarıyla değiştirildi'
        }
        
    except Exception as e:
        logger.error(f"Password reset confirm error: {str(e)}")
        return {
            'success': False,
            'error': 'Şifre sıfırlama sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def change_password(user, current_password, new_password):
    """
    Oturum açıkken şifre değiştirme
    """
    try:
        # Mevcut şifreyi doğrula
        if not user.check_password(current_password):
            return {
                'success': False,
                'error': 'Mevcut şifre yanlış',
                'error_code': 'INVALID_CURRENT_PASSWORD'
            }
        
        # Yeni şifreyi kaydet
        user.set_password(new_password)
        user.save()
        
        logger.info(f"Password changed for user: {user.email}")
        
        return {
            'success': True,
            'message': 'Şifreniz başarıyla değiştirildi'
        }
        
    except Exception as e:
        logger.error(f"Password change error: {str(e)}")
        return {
            'success': False,
            'error': 'Şifre değiştirme sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def validate_and_update_profile(user, form_data):
    """
    Form verilerini doğrular ve kullanıcı profilini günceller
    """
    try:
        from auth.validations import (
            validate_name, validate_phone_number, validate_bio
        )
        
        update_data = {}
        
        # Form verilerini al ve temizle
        first_name = form_data.get('first_name', '').strip()
        last_name = form_data.get('last_name', '').strip()
        phone_number = form_data.get('phone_number', '').strip()
        bio = form_data.get('bio', '').strip()
        language = form_data.get('language', 'tr')
        timezone = form_data.get('timezone', 'Europe/Istanbul')
        
        # Zorunlu alanları kontrol et
        if not first_name:
            return {
                'success': False,
                'error': 'Ad alanı zorunludur',
                'error_code': 'REQUIRED_FIELD_MISSING'
            }
        
        if not last_name:
            return {
                'success': False,
                'error': 'Soyad alanı zorunludur',
                'error_code': 'REQUIRED_FIELD_MISSING'
            }
        
        # Validasyonları yap
        try:
            update_data['first_name'] = validate_name(first_name, "Ad")
            update_data['last_name'] = validate_name(last_name, "Soyad")
            
            if phone_number:
                update_data['phone_number'] = validate_phone_number(phone_number)
            else:
                update_data['phone_number'] = None
                
            if bio:
                update_data['bio'] = validate_bio(bio)
            else:
                update_data['bio'] = None
                
            update_data['language'] = language
            update_data['timezone'] = timezone
            
        except Exception as validation_error:
            return {
                'success': False,
                'error': str(validation_error),
                'error_code': 'VALIDATION_ERROR'
            }
        
        # Profil güncelleme
        return update_profile(user, **update_data)
        
    except Exception as e:
        logger.error(f"Profile validation and update error: {str(e)}")
        return {
            'success': False,
            'error': f'Profil güncellenirken hata oluştu: {str(e)}',
            'error_code': 'SYSTEM_ERROR'
        }


def update_profile(user, **update_fields):
    """
    Kullanıcı profil bilgilerini günceller
    """
    try:
        # Güncellenebilir alanları filtrele
        allowed_fields = [
            'first_name', 'last_name', 'phone_number', 
            'bio', 'language', 'timezone', 'profile_image'
        ]
        
        for field, value in update_fields.items():
            if field in allowed_fields and hasattr(user, field):
                setattr(user, field, value)
        
        user.save()
        
        logger.info(f"Profile updated for user: {user.email}")
        
        return {
            'success': True,
            'user': user,
            'message': 'Profil bilgileriniz güncellendi'
        }
        
    except Exception as e:
        logger.error(f"Profile update error: {str(e)}")
        return {
            'success': False,
            'error': 'Profil güncelleme sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def deactivate_account(user):
    """
    Hesabı geçici olarak devre dışı bırakır
    """
    try:
        user.is_active = False
        user.save()
        
        logger.info(f"Account deactivated for user: {user.email}")
        
        return {
            'success': True,
            'message': 'Hesabınız devre dışı bırakıldı'
        }
        
    except Exception as e:
        logger.error(f"Account deactivation error: {str(e)}")
        return {
            'success': False,
            'error': 'Hesap deaktivasyonu sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def delete_account(user):
    """
    Hesabı kalıcı olarak siler
    """
    try:
        from auth.utils.email.email import send_account_deletion_email
        
        email = user.email
        send_account_deletion_email(email)
        user.delete()
        
        logger.info(f"Account deleted for user: {email}")
        
        return {
            'success': True,
            'message': 'Hesabınız kalıcı olarak silindi'
        }
        
    except Exception as e:
        logger.error(f"Account deletion error: {str(e)}")
        return {
            'success': False,
            'error': 'Hesap silme sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def get_client_ip(request):
    """
    İstemci IP adresini alır
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def verify_2fa_login(request, verification_code):
    """
    2FA giriş doğrulama kodunu kontrol eder ve giriş yapar
    """
    try:
        from auth.models import User
        from django.core.cache import cache
        
        # Session'dan pending user bilgisini al
        pending_user_id = request.session.get('pending_2fa_user_id')
        pending_timestamp = request.session.get('pending_2fa_timestamp')
        
        if not pending_user_id or not pending_timestamp:
            return {
                'success': False,
                'error': 'Geçersiz 2FA oturumu. Lütfen tekrar giriş yapın.',
                'error_code': 'INVALID_2FA_SESSION'
            }
        
        # 10 dakikalık timeout kontrolü
        import time
        if time.time() - pending_timestamp > 600:  # 10 dakika
            # Session temizle
            request.session.pop('pending_2fa_user_id', None)
            request.session.pop('pending_2fa_timestamp', None)
            return {
                'success': False,
                'error': '2FA oturumu süresi doldu. Lütfen tekrar giriş yapın.',
                'error_code': '2FA_SESSION_EXPIRED'
            }
        
        # Kullanıcıyı al
        try:
            user = User.objects.get(id=pending_user_id)
        except User.DoesNotExist:
            return {
                'success': False,
                'error': 'Kullanıcı bulunamadı.',
                'error_code': 'USER_NOT_FOUND'
            }
        
        # Cache'den doğrulama kodunu al
        cache_key = f"2fa_login_code_{user.id}"
        stored_code = cache.get(cache_key)
        
        if not stored_code:
            return {
                'success': False,
                'error': 'Doğrulama kodu süresi dolmuş. Lütfen tekrar giriş yapın.',
                'error_code': '2FA_CODE_EXPIRED'
            }
        
        # Kodu doğrula
        if str(verification_code).strip() != str(stored_code):
            return {
                'success': False,
                'error': 'Geçersiz doğrulama kodu.',
                'error_code': 'INVALID_2FA_CODE'
            }
        
        # Kod doğru - giriş yap
        login(request, user)
        
        # Cache ve session temizle
        cache.delete(cache_key)
        request.session.pop('pending_2fa_user_id', None)
        request.session.pop('pending_2fa_timestamp', None)
        
        # Giriş bilgilerini güncelle
        user.failed_login_attempts = 0
        user.is_locked = False
        user.login_count += 1
        user.last_login = timezone.now()
        
        # IP ve User Agent bilgilerini kaydet
        user.last_ip = get_client_ip(request)
        user.last_user_agent = request.META.get('HTTP_USER_AGENT', '')
        user.save()
        
        logger.info(f"Successful 2FA login for user: {user.email}")
        
        return {
            'success': True,
            'user': user,
            'message': '2FA doğrulaması başarılı. Giriş yapıldı.'
        }
        
    except Exception as e:
        logger.error(f"2FA verification error: {str(e)}")
        return {
            'success': False,
            'error': '2FA doğrulama sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def resend_2fa_login_code(request):
    """
    2FA giriş kodunu yeniden gönderir
    """
    try:
        from auth.models import User
        from django.core.cache import cache
        from django.utils import timezone
        import random
        
        # Session'dan pending user bilgisini al
        pending_user_id = request.session.get('pending_2fa_user_id')
        
        if not pending_user_id:
            return {
                'success': False,
                'error': 'Geçersiz 2FA oturumu. Lütfen tekrar giriş yapın.',
                'error_code': 'INVALID_2FA_SESSION'
            }
        
        # Kullanıcıyı al
        try:
            user = User.objects.get(id=pending_user_id)
        except User.DoesNotExist:
            return {
                'success': False,
                'error': 'Kullanıcı bulunamadı.',
                'error_code': 'USER_NOT_FOUND'
            }
        
        # Rate limiting kontrolü - 1 dakikada en fazla 1 resend
        rate_limit_key = f"2fa_resend_limit_{user.id}"
        last_resend = cache.get(rate_limit_key)
        
        if last_resend:
            return {
                'success': False,
                'error': 'Çok sık kod talep ediyorsunuz. Lütfen 1 dakika bekleyin.',
                'error_code': 'RATE_LIMIT_EXCEEDED'
            }
        
        # Rate limit cache'i ayarla (60 saniye)
        cache.set(rate_limit_key, timezone.now().timestamp(), 60)
        
        # Yeni 6 haneli kod oluştur
        verification_code = f"{random.randint(100000, 999999)}"
        
        # Kodu cache'de sakla (10 dakika)
        cache_key = f"2fa_login_code_{user.id}"
        cache.set(cache_key, verification_code, 600)  # 10 dakika
        
        # E-posta ile kod gönder
        from auth.utils.email.email import send_2fa_login_email
        try:
            send_2fa_login_email(user.email, verification_code, user.first_name)
            logger.info(f"2FA login code resent to: {user.email}")
        except Exception as e:
            logger.error(f"Failed to resend 2FA login email: {str(e)}")
            return {
                'success': False,
                'error': 'E-posta gönderilirken hata oluştu.',
                'error_code': 'EMAIL_SEND_ERROR'
            }
        
        # Session timestamp'ini güncelle
        request.session['pending_2fa_timestamp'] = timezone.now().timestamp()
        
        return {
            'success': True,
            'message': 'Yeni doğrulama kodu e-posta adresinize gönderildi.'
        }
        
    except Exception as e:
        logger.error(f"2FA code resend error: {str(e)}")
        return {
            'success': False,
            'error': 'Kod gönderme sırasında bir hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def validate_and_update_profile(user, form_data):
    """
    Kullanıcı profil bilgilerini doğrular ve günceller
    """
    try:
        # Güncellenecek alanları belirle
        updated_fields = []
        
        # Ad güncelleme
        if form_data.get('first_name') and form_data['first_name'] != user.first_name:
            user.first_name = form_data['first_name']
            updated_fields.append('Ad')
        
        # Soyad güncelleme
        if form_data.get('last_name') and form_data['last_name'] != user.last_name:
            user.last_name = form_data['last_name']
            updated_fields.append('Soyad')
        
        # Telefon güncelleme
        if form_data.get('phone_number') != user.phone_number:
            user.phone_number = form_data['phone_number'] or None
            updated_fields.append('Telefon')
        
        # Doğum tarihi güncelleme
        if form_data.get('date_of_birth') != user.date_of_birth:
            user.date_of_birth = form_data['date_of_birth']
            updated_fields.append('Doğum tarihi')
        
        # Bio güncelleme
        if form_data.get('bio') != user.bio:
            user.bio = form_data['bio'] or ''
            updated_fields.append('Biyografi')
        
        # Dil güncelleme
        if form_data.get('language') and form_data['language'] != user.language:
            user.language = form_data['language']
            updated_fields.append('Dil')
        
        # Saat dilimi güncelleme
        if form_data.get('timezone') and form_data['timezone'] != user.timezone:
            user.timezone = form_data['timezone']
            updated_fields.append('Saat dilimi')
        
        # Değişiklik yoksa
        if not updated_fields:
            return {
                'success': True,
                'message': 'Profil bilgileriniz zaten güncel.'
            }
        
        # Kullanıcıyı kaydet
        user.save()
        
        # Log güncelleme
        logger.info(f"User {user.email} updated profile fields: {', '.join(updated_fields)}")
        
        return {
            'success': True,
            'message': f'Profil bilgileriniz başarıyla güncellendi. Güncellenen: {", ".join(updated_fields)}'
        }
        
    except Exception as e:
        logger.error(f"Profile update error for user {user.email}: {str(e)}")
        return {
            'success': False,
            'error': f'Profil güncellenirken hata oluştu: {str(e)}'
        }
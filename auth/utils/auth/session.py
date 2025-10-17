"""
Session yönetimi için business logic fonksiyonları
"""
from django.contrib.sessions.models import Session
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


def get_user_active_sessions(user):
    """
    Kullanıcının aktif oturumlarını getirir
    """
    try:
        # Django session tablosundan kullanıcının oturumlarını al
        sessions = Session.objects.filter(expire_date__gte=timezone.now())
        user_sessions = []
        
        for session in sessions:
            session_data = session.get_decoded()
            if session_data.get('_auth_user_id') == str(user.id):
                user_sessions.append({
                    'session_key': session.session_key,
                    'expire_date': session.expire_date,
                    'last_activity': session_data.get('last_activity'),
                    'ip_address': session_data.get('ip_address'),
                    'user_agent': session_data.get('user_agent'),
                })
        
        return {
            'success': True,
            'sessions': user_sessions
        }
        
    except Exception as e:
        logger.error(f"Error getting user sessions: {str(e)}")
        return {
            'success': False,
            'error': 'Oturum bilgileri alınamadı',
            'error_code': 'SYSTEM_ERROR'
        }


def terminate_user_session(user, session_key):
    """
    Kullanıcının belirli bir oturumunu sonlandırır
    """
    try:
        session = Session.objects.get(session_key=session_key)
        session_data = session.get_decoded()
        
        # Oturumun kullanıcıya ait olduğunu kontrol et
        if session_data.get('_auth_user_id') != str(user.id):
            return {
                'success': False,
                'error': 'Bu oturumu sonlandırma yetkiniz yok',
                'error_code': 'PERMISSION_DENIED'
            }
        
        session.delete()
        
        logger.info(f"Session terminated for user {user.email}: {session_key}")
        
        return {
            'success': True,
            'message': 'Oturum başarıyla sonlandırıldı'
        }
        
    except Session.DoesNotExist:
        return {
            'success': False,
            'error': 'Oturum bulunamadı',
            'error_code': 'SESSION_NOT_FOUND'
        }
    except Exception as e:
        logger.error(f"Error terminating session: {str(e)}")
        return {
            'success': False,
            'error': 'Oturum sonlandırma sırasında hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def terminate_all_other_sessions(user, current_session_key):
    """
    Kullanıcının mevcut oturum dışındaki tüm oturumlarını sonlandırır
    """
    try:
        sessions = Session.objects.filter(expire_date__gte=timezone.now())
        terminated_count = 0
        
        for session in sessions:
            if session.session_key == current_session_key:
                continue
                
            session_data = session.get_decoded()
            if session_data.get('_auth_user_id') == str(user.id):
                session.delete()
                terminated_count += 1
        
        logger.info(f"Terminated {terminated_count} sessions for user {user.email}")
        
        return {
            'success': True,
            'message': f'{terminated_count} oturum sonlandırıldı',
            'terminated_count': terminated_count
        }
        
    except Exception as e:
        logger.error(f"Error terminating other sessions: {str(e)}")
        return {
            'success': False,
            'error': 'Oturumlar sonlandırma sırasında hata oluştu',
            'error_code': 'SYSTEM_ERROR'
        }


def clean_expired_sessions():
    """
    Süresi dolmuş oturumları temizler
    """
    try:
        expired_sessions = Session.objects.filter(expire_date__lt=timezone.now())
        count = expired_sessions.count()
        expired_sessions.delete()
        
        logger.info(f"Cleaned {count} expired sessions")
        
        return {
            'success': True,
            'cleaned_count': count
        }
        
    except Exception as e:
        logger.error(f"Error cleaning expired sessions: {str(e)}")
        return {
            'success': False,
            'error': 'Oturum temizleme sırasında hata oluştu'
        }


def update_session_info(request, user):
    """
    Oturum bilgilerini günceller (IP, User Agent, vs.)
    """
    try:
        if hasattr(request, 'session'):
            request.session['last_activity'] = timezone.now().isoformat()
            request.session['ip_address'] = get_client_ip(request)
            request.session['user_agent'] = request.META.get('HTTP_USER_AGENT', '')
            request.session.save()
        
        return True
        
    except Exception as e:
        logger.error(f"Error updating session info: {str(e)}")
        return False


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
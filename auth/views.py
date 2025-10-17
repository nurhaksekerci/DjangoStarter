from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.template.loader import render_to_string
import json
import os
import logging

logger = logging.getLogger(__name__)

from auth.utils.auth.auth import (
    login_user, register_user, verify_email, reset_password_request,
    reset_password_confirm, change_password, validate_and_update_profile,
    deactivate_account, delete_account, verify_2fa_login, resend_2fa_login_code
)
from auth.validations import (
    validate_email, validate_password, validate_name,
    validate_phone_number, validate_date_of_birth, validate_bio
)


# 🔐 TEMEL AUTHENTICATION
# Tamamlandı
def login_view(request):
    """
    Kullanıcı giriş sayfası ve işlemi
    """
    if request.user.is_authenticated:
        return redirect('auth:profile')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if not email or not password:
            messages.error(request, 'E-posta ve şifre gereklidir')
            return render(request, 'auth/login.html')
        
        try:
            # Validasyon
            email = validate_email(email)
            
            # Giriş işlemi
            result = login_user(request, email, password)
            
            if result['success']:
                messages.success(request, result['message'])
                next_url = request.GET.get('next', '/auth/profile/')
                return redirect(next_url)
            else:
                # 2FA gerekiyorsa doğrulama sayfasına yönlendir
                if result.get('error_code') == '2FA_REQUIRED':
                    messages.info(request, result['error'])
                    return redirect('auth:2fa_verify')
                else:
                    messages.error(request, result['error'])
                
        except Exception as e:
            messages.error(request, str(e))
    
    return render(request, 'auth/login.html')

# Tamamlandı
@login_required
def logout_view(request):
    """
    Kullanıcı çıkış işlemi
    """
    logout(request)
    messages.success(request, 'Başarıyla çıkış yaptınız')
    return redirect('auth:login')

# Tamamlandı
def register_view(request):
    """
    Kullanıcı kayıt sayfası ve işlemi
    """
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        try:
            # Validasyonlar
            email = validate_email(email)
            first_name = validate_name(first_name, "Ad")
            last_name = validate_name(last_name, "Soyad")
            
            # Şifre doğrulama
            if password != password_confirm:
                messages.error(request, 'Şifreler eşleşmiyor')
                return render(request, 'auth/register.html')
            
            validate_password(password)
            
            # Kayıt işlemi
            result = register_user(email, password, first_name, last_name)
            
            if result['success']:
                messages.success(request, result['message'])
                return redirect('auth:login')
            else:
                messages.error(request, result['error'])
                
        except Exception as e:
            messages.error(request, str(e))
    
    return render(request, 'auth/register.html')

# Tamamlandı
def verify_email_view(request, uidb64, token):
    """
    E-posta doğrulama işlemi
    """
    result = verify_email(uidb64, token)
    
    if result['success']:
        verification_status = 'success'
        messages.success(request, result['message'])
    else:
        if result['error_code'] == 'ALREADY_VERIFIED':
            verification_status = 'already_verified'
            messages.info(request, result['error'])
        elif result['error_code'] in ['INVALID_LINK', 'INVALID_TOKEN']:
            verification_status = 'invalid'
            messages.warning(request, result['error'])
        else:
            verification_status = 'error'
            messages.error(request, result['error'])
    
    return render(request, 'auth/verify_email.html', {
        'verification_status': verification_status
    })

# Tamamlandı
def email_verification_view(request, token):
    """
    E-posta doğrulama işlemi (farklı format)
    """
    # Bu view'i account_activation_view'e yönlendir
    return redirect('auth:account_activation', uidb64='', token=token)

# Tamamlandı
def resend_verification_view(request):
    """
    Doğrulama e-postasını tekrar gönderme
    """
    if request.method == 'POST':
        email = request.POST.get('email')
        
        if not email:
            messages.error(request, 'E-posta adresi gereklidir')
            return redirect(request.META.get('HTTP_REFERER', 'auth:login'))
        
        try:
            from auth.models import User
            from auth.utils.email.email import send_verification_email
            from django.contrib.auth.tokens import default_token_generator
            from django.utils.http import urlsafe_base64_encode
            from django.utils.encoding import force_bytes
            
            email = validate_email(email)
            
            try:
                user = User.objects.get(email=email)
                
                if user.email_verified:
                    messages.info(request, 'E-posta adresiniz zaten doğrulanmış')
                else:
                    # Yeni doğrulama token'ı oluştur
                    token = default_token_generator.make_token(user)
                    uid = urlsafe_base64_encode(force_bytes(user.pk))
                    from django.conf import settings
                    verification_link = f"{settings.SITE_URL}/auth/verify-email/{uid}/{token}/"
                    
                    # Doğrulama e-postası gönder
                    send_verification_email(user.email, verification_link)
                    messages.success(request, 'Yeni doğrulama linki e-posta adresinize gönderildi')
                    
            except User.DoesNotExist:
                # Güvenlik amacıyla kullanıcı bulunamasa bile başarılı mesajı ver
                messages.success(request, 'Eğer e-posta adresiniz kayıtlıysa, doğrulama linki gönderildi')
                
        except Exception as e:
            messages.error(request, f'Doğrulama e-postası gönderilirken hata oluştu: {str(e)}')
    
    return redirect(request.META.get('HTTP_REFERER', 'auth:login'))


# 🔁 ŞİFRE SIFIRLAMA SÜRECİ
# Tamamlandı
def password_reset_view(request):
    """
    Şifre sıfırlama talebi sayfası
    """
    if request.method == 'POST':
        email = request.POST.get('email')
        
        if not email:
            messages.error(request, 'E-posta adresi gereklidir')
            return render(request, 'auth/password_reset.html')
        
        try:
            email = validate_email(email)
            result = reset_password_request(email)
            
            if result['success']:
                messages.success(request, result['message'])
                # Başarılı işlem sonrası aynı sayfada kal, kullanıcı manuel olarak login'e gitsin
                return render(request, 'auth/password_reset.html', {
                    'success': True,
                    'email': email
                })
            else:
                messages.error(request, result['error'])
                
        except Exception as e:
            messages.error(request, f'Bir hata oluştu: {str(e)}')
    
    return render(request, 'auth/password_reset.html')

# Tamamlandı
def password_reset_confirm_view(request, uidb64, token):
    """
    Şifre sıfırlama onay sayfası
    """
    # İlk önce token geçerliliğini kontrol et
    from auth.utils.auth.auth import check_password_reset_token, reset_password_confirm
    from auth.validations import validate_password
    
    token_check = check_password_reset_token(uidb64, token)
    if not token_check['success']:
        messages.error(request, token_check['error'])
        return redirect('auth:password_reset')
    
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if not new_password or not confirm_password:
            messages.error(request, 'Lütfen tüm alanları doldurun')
            return render(request, 'auth/password_reset_confirm.html', {
                'uidb64': uidb64, 
                'token': token
            })
        
        try:
            if new_password != confirm_password:
                messages.error(request, 'Şifreler eşleşmiyor')
                return render(request, 'auth/password_reset_confirm.html', {
                    'uidb64': uidb64, 
                    'token': token
                })
            
            validate_password(new_password)
            result = reset_password_confirm(uidb64, token, new_password)
            
            if result['success']:
                messages.success(request, result['message'])
                return redirect('auth:login')
            else:
                messages.error(request, result['error'])
                
        except Exception as e:
            messages.error(request, f'Şifre sıfırlanırken hata oluştu: {str(e)}')
    
    return render(request, 'auth/password_reset_confirm.html', {
        'uidb64': uidb64, 
        'token': token
    })

# Tamamlandı
@login_required
def change_password_view(request):
    """
    Oturum açıkken şifre değiştirme
    """
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        try:
            if new_password != confirm_password:
                messages.error(request, 'Yeni şifreler eşleşmiyor')
                return render(request, 'auth/change_password.html')
            
            validate_password(new_password, request.user)
            result = change_password(request.user, current_password, new_password)
            
            if result['success']:
                messages.success(request, result['message'])
                return redirect('auth:profile')
            else:
                messages.error(request, result['error'])
                
        except Exception as e:
            messages.error(request, str(e))
    
    return render(request, 'auth/change_password.html')


# 👤 PROFİL VE HESAP YÖNETİMİ
# Tamamlandı
@login_required
def profile_view(request):
    """
    Kullanıcı profil görüntüleme
    """
    return render(request, 'auth/profile.html', {'user': request.user})

#Tamamlandı
@login_required
def upload_avatar_view(request):
    """
    HTMX ile avatar yükleme
    """
    print(f"Upload avatar view called - Method: {request.method}")
    print(f"Files in request: {list(request.FILES.keys())}")
    print(f"POST data: {list(request.POST.keys())}")
    
    if request.method == 'POST':
        try:
            avatar_file = request.FILES.get('profile_picture')
            print(f"Avatar file: {avatar_file}")
            
            if not avatar_file:
                print("No avatar file found!")
                return HttpResponse("""
                    <div id="avatarContainer">
                        <div class="alert alert-danger">
                            <i class="bi bi-exclamation-triangle me-2"></i>
                            Lütfen bir dosya seçin
                        </div>
                    </div>
                """, status=400)
            
            # Dosya boyutu kontrolü (5MB)
            if avatar_file.size > 5 * 1024 * 1024:
                return HttpResponse("""
                    <div id="avatarContainer">
                        <div class="alert alert-danger">
                            <i class="bi bi-exclamation-triangle me-2"></i>
                            Dosya boyutu 5MB'dan küçük olmalıdır
                        </div>
                    </div>
                """, status=400)
            
            # Dosya türü kontrolü
            allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif']
            if avatar_file.content_type not in allowed_types:
                return HttpResponse("""
                    <div id="avatarContainer">
                        <div class="alert alert-danger">
                            <i class="bi bi-exclamation-triangle me-2"></i>
                            Sadece JPG, PNG ve GIF dosyaları desteklenir
                        </div>
                    </div>
                """, status=400)
            
            # Eski avatar'ı sil (varsa)
            if request.user.profile_image:
                try:
                    old_avatar_path = request.user.profile_image.path
                    if os.path.exists(old_avatar_path):
                        os.remove(old_avatar_path)
                except:
                    pass  # Dosya silme hatası önemli değil
            
            # Yeni avatar'ı kaydet
            request.user.profile_image = avatar_file
            request.user.save()
            
            # Güncellenmiş avatar HTML'ini döndür
            return render(request, 'auth/partials/avatar.html', {
                'user': request.user,
                'success_message': 'Profil fotoğrafı başarıyla güncellendi!'
            })
            
        except Exception as e:
            print(f"Avatar upload error: {str(e)}")
            return HttpResponse(f"""
                <div id="avatarContainer">
                    <div class="alert alert-danger">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        Dosya yüklenirken hata oluştu: {str(e)}
                    </div>
                </div>
            """, status=500)
    
    # GET request için boş response
    return HttpResponse("Method not allowed", status=405)

#Tamamlandı
@login_required
def edit_profile_modal_view(request):
    """
    HTMX ile profile edit modal'ını getir
    """
    user = request.user
    
    # Dil seçenekleri
    language_choices = [
        ('tr', 'Türkçe'),
        ('en', 'English'),
        ('de', 'Deutsch'),
        ('fr', 'Français'),
        ('es', 'Español'),
    ]
    
    # Zaman dilimi seçenekleri
    timezone_choices = [
        ('Europe/Istanbul', 'İstanbul (UTC+3)'),
        ('Europe/London', 'Londra (UTC+0)'),
        ('Europe/Berlin', 'Berlin (UTC+1)'),
        ('Europe/Paris', 'Paris (UTC+1)'),
        ('America/New_York', 'New York (UTC-5)'),
        ('America/Los_Angeles', 'Los Angeles (UTC-8)'),
        ('Asia/Tokyo', 'Tokyo (UTC+9)'),
        ('Asia/Dubai', 'Dubai (UTC+4)'),
    ]
    
    context = {
        'user': user,
        'language_choices': language_choices,
        'timezone_choices': timezone_choices,
    }
    
    return render(request, 'auth/partials/edit_profile_modal.html', context)

#Tamamlandı
@login_required
def update_profile_view(request):
    """
    HTMX ile profile güncelleme
    """
    if request.method == 'POST':
        try:
            # Form verilerini al
            form_data = {
                'first_name': request.POST.get('first_name', '').strip(),
                'last_name': request.POST.get('last_name', '').strip(),
                'phone_number': request.POST.get('phone_number', '').strip(),
                'date_of_birth': request.POST.get('date_of_birth', '').strip(),
                'bio': request.POST.get('bio', '').strip(),
                'language': request.POST.get('language', 'tr'),
                'timezone': request.POST.get('timezone', 'Europe/Istanbul'),
            }
            
            # Validasyonlar
            from auth.validations import validate_name, validate_phone_number, validate_bio, validate_date_of_birth
            
            if form_data['first_name']:
                form_data['first_name'] = validate_name(form_data['first_name'], "Ad")
            
            if form_data['last_name']:
                form_data['last_name'] = validate_name(form_data['last_name'], "Soyad")
                
            if form_data['phone_number']:
                form_data['phone_number'] = validate_phone_number(form_data['phone_number'])
                
            if form_data['date_of_birth']:
                form_data['date_of_birth'] = validate_date_of_birth(form_data['date_of_birth'])
                
            if form_data['bio']:
                form_data['bio'] = validate_bio(form_data['bio'])
            
            # Business logic'i utils/auth/auth.py'deki fonksiyona devret
            from auth.utils.auth.auth import validate_and_update_profile
            result = validate_and_update_profile(request.user, form_data)
            
            if result['success']:
                if request.headers.get('HX-Request'):
                    # HTMX için başarılı response - sayfa yeniden yükle
                    return HttpResponse("""
                        <script>
                            // Modal'ı kapat
                            var modal = bootstrap.Modal.getInstance(document.getElementById('editProfileModal'));
                            if (modal) {
                                modal.hide();
                            }
                            // Sayfayı yeniden yükle
                            setTimeout(() => {
                                window.location.reload();
                            }, 300);
                        </script>
                    """)
                messages.success(request, result['message'])
                return redirect('auth:profile')
            else:
                error_message = result['error']
                if request.headers.get('HX-Request'):
                    return HttpResponse(f"""
                        <div class="alert alert-danger alert-dismissible fade show" role="alert">
                            <i class="bi bi-exclamation-triangle me-2"></i>
                            {error_message}
                            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                        </div>
                    """)
                messages.error(request, error_message)
                
        except Exception as e:
            error_message = f'Profil güncellenirken hata oluştu: {str(e)}'
            if request.headers.get('HX-Request'):
                return HttpResponse(f"""
                    <div class="alert alert-danger alert-dismissible fade show" role="alert">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        {error_message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                """)
            messages.error(request, error_message)
    
    return redirect('auth:profile')




#Tamamlandı
@login_required
def deactivate_account_view(request):
    """
    Hesap devre dışı bırakma - HTMX uyumlu
    """
    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_action = request.POST.get('confirm_action')
        
        # Validasyonlar
        if not password:
            if request.headers.get('HX-Request'):
                return HttpResponse("""
                    <div class="alert alert-danger alert-dismissible fade show">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        Şifre gereklidir
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                """)
            messages.error(request, 'Şifre gereklidir')
            return render(request, 'auth/deactivate_account.html')
        
        if not confirm_action:
            if request.headers.get('HX-Request'):
                return HttpResponse("""
                    <div class="alert alert-danger alert-dismissible fade show">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        Lütfen işlemi onayladığınızı belirtin
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                """)
            messages.error(request, 'Lütfen işlemi onayladığınızı belirtin')
            return render(request, 'auth/deactivate_account.html')
        
        if not request.user.check_password(password):
            if request.headers.get('HX-Request'):
                return HttpResponse("""
                    <div class="alert alert-danger alert-dismissible fade show">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        Şifre yanlış
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                """)
            messages.error(request, 'Şifre yanlış')
            return render(request, 'auth/deactivate_account.html')
        
        # Hesap deaktivasyonu
        result = deactivate_account(request.user)
        
        if result['success']:
            if request.headers.get('HX-Request'):
                # HTMX için başarılı response
                return HttpResponse(f"""
                    <div class="alert alert-success alert-dismissible fade show">
                        <i class="bi bi-check-circle me-2"></i>
                        {result['message']} - Çıkış yapılıyor...
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                    <script>
                        setTimeout(() => {{
                            window.location.href = "/auth/login/";
                        }}, 2000);
                    </script>
                """)
            logout(request)
            messages.success(request, result['message'])
            return redirect('auth:login')
        else:
            if request.headers.get('HX-Request'):
                return HttpResponse(f"""
                    <div class="alert alert-danger alert-dismissible fade show">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        {result['error']}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                """)
            messages.error(request, result['error'])
    
    return render(request, 'auth/deactivate_account.html')

#Tamamlandı
@login_required
def delete_account_view(request):
    """
    Hesap kalıcı silme - HTMX uyumlu
    """
    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_action = request.POST.get('confirm_action')
        
        # Validasyonlar
        if not password:
            if request.headers.get('HX-Request'):
                return HttpResponse("""
                    <div class="alert alert-danger alert-dismissible fade show">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        Şifre gereklidir
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                """)
            messages.error(request, 'Şifre gereklidir')
            return render(request, 'auth/delete_account.html')
        
        if not confirm_action:
            if request.headers.get('HX-Request'):
                return HttpResponse("""
                    <div class="alert alert-danger alert-dismissible fade show">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        Lütfen işlemi onayladığınızı belirtin
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                """)
            messages.error(request, 'Lütfen işlemi onayladığınızı belirtin')
            return render(request, 'auth/delete_account.html')
        
        if not request.user.check_password(password):
            if request.headers.get('HX-Request'):
                return HttpResponse("""
                    <div class="alert alert-danger alert-dismissible fade show">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        Şifre yanlış
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                """)
            messages.error(request, 'Şifre yanlış')
            return render(request, 'auth/delete_account.html')
        
        # Hesap silme
        result = delete_account(request.user)
        
        if result['success']:
            if request.headers.get('HX-Request'):
                # HTMX için başarılı response
                return HttpResponse(f"""
                    <div class="alert alert-success alert-dismissible fade show">
                        <i class="bi bi-check-circle me-2"></i>
                        {result['message']} - Ana sayfaya yönlendiriliyorsunuz...
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                    <script>
                        setTimeout(() => {{
                            window.location.href = "/auth/login/";
                        }}, 2000);
                    </script>
                """)
            messages.success(request, result['message'])
            return redirect('auth:login')
        else:
            if request.headers.get('HX-Request'):
                return HttpResponse(f"""
                    <div class="alert alert-danger alert-dismissible fade show">
                        <i class="bi bi-exclamation-triangle me-2"></i>
                        {result['error']}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                """)
            messages.error(request, result['error'])
    
    return render(request, 'auth/delete_account.html')



# 🔒 İKİ AŞAMALI DOĞRULAMA (2FA)
# Tamamlandı
def two_factor_auth_verify_view(request):
    """
    2FA giriş doğrulama sayfası
    """
    # Zaten giriş yapılmışsa profile'a yönlendir
    if request.user.is_authenticated:
        return redirect('auth:profile')
    
    # Pending 2FA session kontrolü
    pending_user_id = request.session.get('pending_2fa_user_id')
    if not pending_user_id:
        messages.error(request, 'Geçersiz 2FA oturumu. Lütfen tekrar giriş yapın.')
        return redirect('auth:login')
    
    # Kullanıcı bilgisini al (e-posta göstermek için)
    try:
        from auth.models import User
        user = User.objects.get(id=pending_user_id)
        user_email = user.email
        # E-posta adresini maskeleme
        if '@' in user_email:
            local_part, domain = user_email.split('@', 1)
            if len(local_part) > 2:
                masked_local = local_part[:2] + '*' * (len(local_part) - 2)
            else:
                masked_local = local_part[0] + '*'
            masked_email = f"{masked_local}@{domain}"
        else:
            masked_email = "***@***.com"
    except Exception as e:
        user_email = ""
        masked_email = "***@***.com"
        print(f"User lookup error: {e}")
    
    if request.method == 'POST':
        # Action parametresini al
        action = request.POST.get('action', '').strip()
        verification_code = request.POST.get('verification_code', '').strip()
        
        # Eğer action boşsa ama verification_code varsa verify action olarak kabul et
        if not action and verification_code:
            action = 'verify'
        
        if action == 'verify':
            
            if not verification_code:
                messages.error(request, 'Doğrulama kodu gereklidir.')
                return render(request, 'auth/2fa_verify.html', {
                    'user_email': masked_email
                })
            
            # 6 haneli kod kontrolü - sadece rakam
            if len(verification_code) != 6:
                messages.error(request, 'Doğrulama kodu 6 haneli olmalıdır.')
                return render(request, 'auth/2fa_verify.html', {
                    'user_email': masked_email
                })
                
            if not verification_code.isdigit():
                messages.error(request, 'Doğrulama kodu sadece rakamlardan oluşmalıdır.')
                return render(request, 'auth/2fa_verify.html', {
                    'user_email': masked_email
                })
            
            # 2FA doğrulama
            try:
                result = verify_2fa_login(request, verification_code)
                
                if result['success']:
                    messages.success(request, result['message'])
                    # Next URL'i güvenli şekilde al
                    next_url = request.GET.get('next')
                    if next_url and next_url.startswith('/'):
                        return redirect(next_url)
                    return redirect('auth:profile')
                else:
                    messages.error(request, result['error'])
                    
                    # Session süresi dolmuşsa login'e yönlendir
                    error_code = result.get('error_code', '')
                    if error_code in ['INVALID_2FA_SESSION', '2FA_SESSION_EXPIRED']:
                        return redirect('auth:login')
                        
            except Exception as e:
                messages.error(request, 'Doğrulama sırasında bir hata oluştu. Lütfen tekrar deneyin.')
        
        elif action == 'resend':
            # Kod tekrar gönder
            try:
                result = resend_2fa_login_code(request)
                
                if result['success']:
                    messages.success(request, f"Yeni doğrulama kodu {masked_email} adresine gönderildi.")
                    # Resend success flag ile template'i render et
                    context = {
                        'user_email': masked_email,
                        'resend_success': True
                    }
                    return render(request, 'auth/2fa_verify.html', context)
                else:
                    messages.error(request, result['error'])
                    
                    # Session süresi dolmuşsa login'e yönlendir
                    error_code = result.get('error_code', '')
                    if error_code == 'INVALID_2FA_SESSION':
                        return redirect('auth:login')
                        
            except Exception as e:
                messages.error(request, 'Kod gönderilirken bir hata oluştu. Lütfen tekrar deneyin.')
        
        else:
            messages.error(request, 'Geçersiz işlem.')
    
    # GET request veya hatalı POST sonrası template render
    context = {
        'user_email': masked_email
    }
    
    return render(request, 'auth/2fa_verify.html', context)


# Tamamlandı
def toggle_2fa_view(request):
    """
    HTMX ile 2FA durumunu toggle etme
    """
    if request.method == 'POST':
        try:
            # Kullanıcının mevcut 2FA durumunu tersine çevir
            current_status = request.user.two_factor_enabled
            new_status = not current_status
            
            # 2FA etkinleştiriyorsak secret key oluştur
            if new_status and not request.user.two_factor_secret:
                try:
                    import pyotp
                    request.user.two_factor_secret = pyotp.random_base32()
                except ImportError:
                    logger.error("pyotp library not installed for 2FA")
                    return HttpResponse(
                        '<div class="alert alert-danger">2FA kütüphaneleri yüklenmemiş. Lütfen yöneticiye başvurun.</div>',
                        status=500
                    )
            
            # Veritabanını güncelle
            request.user.two_factor_enabled = new_status
            request.user.save()
            
            # 2FA devre dışı bırakılıyorsa session'dan 2FA bilgilerini temizle
            if not new_status:
                if 'pending_2fa_user_id' in request.session:
                    del request.session['pending_2fa_user_id']
                if '2fa_verification_code' in request.session:
                    del request.session['2fa_verification_code']
                if '2fa_verification_timestamp' in request.session:
                    del request.session['2fa_verification_timestamp']
                # Secret key'i de temizle
                request.user.two_factor_secret = None
                request.user.save()
            
            # HTMX response için partial template render et
            context = {
                'user': request.user,
            }
            
            # Partial template render et
            html_content = render_to_string(
                'auth/partials/2fa_toggle_partial.html', 
                context, 
                request=request
            )
            
            message = f"2FA başarıyla {'etkinleştirildi' if new_status else 'devre dışı bırakıldı'}"
            
            return HttpResponse(html_content, headers={
                'HX-Trigger': json.dumps({"showToast": {"message": message, "type": "success"}})
            })
            
        except Exception as e:
            logger.error(f"2FA toggle error: {e}")
            return HttpResponse(
                '<div class="alert alert-danger">Bir hata oluştu. Lütfen tekrar deneyin.</div>',
                status=500
            )
    
    return redirect('auth:profile')


# 🚫 ERROR HANDLERS
def custom_404_view(request, exception):
    """
    Özel 404 sayfa bulunamadı görünümü
    """
    context = {
        'error_code': '404',
        'error_title': 'Page Not Found',
        'error_message': 'Sorry, the page you are looking for can\'t be found. Please check the URL or try to a different page on our site.',
        'back_url': 'auth:profile' if hasattr(request, 'user') and request.user.is_authenticated else 'auth:login'
    }
    return render(request, 'auth/404.html', context, status=404)


def custom_500_view(request):
    """
    Özel 500 sunucu hatası görünümü
    """
    context = {
        'error_code': '500',
        'error_title': 'Internal Server Error',
        'error_message': 'Something went wrong on our end. We\'re working to fix it. Please try again later.',
        'back_url': 'auth:profile' if hasattr(request, 'user') and request.user.is_authenticated else 'auth:login'
    }
    return render(request, 'auth/500.html', context, status=500)

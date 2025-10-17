from django.urls import path
from . import views

app_name = 'auth'

urlpatterns = [
    # 🔐 TEMEL AUTHENTICATION
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('verify-email/<str:uidb64>/<str:token>/', views.verify_email_view, name='verify_email'),
    path('resend-verification/', views.resend_verification_view, name='resend_verification'),
    
    # 🔁 ŞİFRE SIFIRLAMA SÜRECİ
    path('password-reset/', views.password_reset_view, name='password_reset'),
    path('reset-password/<str:uidb64>/<str:token>/', views.password_reset_confirm_view, name='password_reset_confirm'),
    path('change-password/', views.change_password_view, name='change_password'),
    
    # 👤 PROFİL VE HESAP YÖNETİMİ
    path('profile/', views.profile_view, name='profile'),
    path('upload-avatar/', views.upload_avatar_view, name='upload_avatar'),
    path('profile/edit/', views.edit_profile_modal_view, name='edit_profile_modal'),
    path('profile/update/', views.update_profile_view, name='update_profile'),
    path('deactivate-account/', views.deactivate_account_view, name='deactivate_account'),
    path('delete-account/', views.delete_account_view, name='delete_account'),
    
    # 🔒 İKİ AŞAMALI DOĞRULAMA (2FA)
    path('2fa/verify/', views.two_factor_auth_verify_view, name='2fa_verify'),
    path('2fa/toggle/', views.toggle_2fa_view, name='toggle_2fa'),
    
]

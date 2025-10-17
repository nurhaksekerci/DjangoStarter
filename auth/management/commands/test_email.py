from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings


class Command(BaseCommand):
    help = 'Email yapılandırmasını test eder'

    def add_arguments(self, parser):
        parser.add_argument(
            '--to',
            type=str,
            help='E-posta gönderilecek adres',
            default='test@example.com'
        )
        parser.add_argument(
            '--type',
            type=str,
            choices=['simple', 'auth', 'all'],
            help='Test türü (simple, auth, all)',
            default='simple'
        )

    def handle(self, *args, **options):
        to_email = options['to']
        test_type = options['type']
        
        self.stdout.write('📧 Email Test Başlatılıyor...\n')
        
        # Ayarları göster
        self.show_email_settings()
        
        if test_type in ['simple', 'all']:
            self.test_simple_email(to_email)
        
        if test_type in ['auth', 'all']:
            self.test_auth_emails(to_email)
        
        self.stdout.write(self.style.SUCCESS('\n✅ Email testleri tamamlandı!'))

    def show_email_settings(self):
        """Email ayarlarını göster"""
        self.stdout.write('📋 Mevcut Email Ayarları:')
        self.stdout.write(f'  EMAIL_BACKEND: {settings.EMAIL_BACKEND}')
        self.stdout.write(f'  EMAIL_HOST: {settings.EMAIL_HOST}')
        self.stdout.write(f'  EMAIL_PORT: {settings.EMAIL_PORT}')
        self.stdout.write(f'  EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}')
        self.stdout.write(f'  EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}')
        self.stdout.write(f'  DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}')
        self.stdout.write('-' * 50)

    def test_simple_email(self, to_email):
        """Basit email testi"""
        try:
            send_mail(
                subject='Django Email Test',
                message='Bu bir test e-postasıdır. Email ayarlarınız çalışıyor! 🎉',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[to_email],
                fail_silently=False,
            )
            self.stdout.write(self.style.SUCCESS(f'✅ Basit email testi başarılı: {to_email}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Basit email testi başarısız: {str(e)}'))

    def test_auth_emails(self, to_email):
        """Auth email fonksiyonlarını test et"""
        try:
            from auth.utils.email.email import (
                send_verification_email,
                send_password_reset_email,
                send_welcome_email
            )
            
            # Doğrulama emaili
            result1 = send_verification_email(to_email, 'http://localhost:8000/auth/verify/test')
            if result1:
                self.stdout.write(self.style.SUCCESS('✅ Doğrulama emaili gönderildi'))
            else:
                self.stdout.write(self.style.ERROR('❌ Doğrulama emaili gönderilemedi'))
            
            # Şifre sıfırlama emaili
            result2 = send_password_reset_email(to_email, 'http://localhost:8000/auth/reset/test')
            if result2:
                self.stdout.write(self.style.SUCCESS('✅ Şifre sıfırlama emaili gönderildi'))
            else:
                self.stdout.write(self.style.ERROR('❌ Şifre sıfırlama emaili gönderilemedi'))
            
            # Hoş geldin emaili
            result3 = send_welcome_email(to_email, 'Test Kullanıcı')
            if result3:
                self.stdout.write(self.style.SUCCESS('✅ Hoş geldin emaili gönderildi'))
            else:
                self.stdout.write(self.style.ERROR('❌ Hoş geldin emaili gönderilemedi'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Auth email testleri başarısız: {str(e)}'))
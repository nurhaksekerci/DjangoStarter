from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    # Listeleme sayfası
    list_display = (
        'email', 'first_name', 'last_name', 'is_active', 
        'is_staff', 'email_verified', 'two_factor_enabled',
        'login_count', 'date_joined'
    )
    list_filter = (
        'is_active', 'is_staff', 'is_superuser', 'email_verified',
        'two_factor_enabled', 'is_locked', 'date_joined'
    )
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    # Detay sayfası
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('email', 'first_name', 'last_name', 'password')
        }),
        ('İzinler', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Güvenlik', {
            'fields': ('email_verified', 'failed_login_attempts', 'is_locked', 
                      'two_factor_enabled', 'two_factor_secret'),
            'classes': ('collapse',)
        }),
        ('Profil Bilgileri', {
            'fields': ('phone_number', 'profile_image', 'bio', 'language', 'timezone'),
            'classes': ('collapse',)
        }),
        ('Kurumsal', {
            'fields': ('company', 'role'),
            'classes': ('collapse',)
        }),
        ('Oturum Bilgileri', {
            'fields': ('last_login', 'last_ip', 'last_user_agent', 'login_count'),
            'classes': ('collapse',)
        }),
        ('Önemli Tarihler', {
            'fields': ('date_joined',),
        }),
    )
    
    # Yeni kullanıcı ekleme sayfası
    add_fieldsets = (
        ('Temel Bilgiler', {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2'),
        }),
        ('İzinler', {
            'classes': ('wide',),
            'fields': ('is_active', 'is_staff', 'is_superuser'),
        }),
    )
    
    # Salt okunur alanlar
    readonly_fields = ('date_joined', 'last_login', 'login_count')
    
    # Kullanıcı arama
    def get_search_results(self, request, queryset, search_term):
        queryset, may_have_duplicates = super().get_search_results(
            request, queryset, search_term,
        )
        try:
            search_term_as_int = int(search_term)
        except ValueError:
            pass
        else:
            queryset |= self.model.objects.filter(id=search_term_as_int)
        return queryset, may_have_duplicates
    
    # Özel actions
    actions = ['make_active', 'make_inactive', 'verify_email', 'reset_failed_attempts']
    
    def make_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} kullanıcı aktif edildi.')
    make_active.short_description = "Seçili kullanıcıları aktif et"
    
    def make_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} kullanıcı deaktif edildi.')
    make_inactive.short_description = "Seçili kullanıcıları deaktif et"
    
    def verify_email(self, request, queryset):
        updated = queryset.update(email_verified=True)
        self.message_user(request, f'{updated} kullanıcının e-postası doğrulandı.')
    verify_email.short_description = "Seçili kullanıcıların e-postalarını doğrula"
    
    def reset_failed_attempts(self, request, queryset):
        updated = queryset.update(failed_login_attempts=0, is_locked=False)
        self.message_user(request, f'{updated} kullanıcının başarısız giriş denemeleri sıfırlandı.')
    reset_failed_attempts.short_description = "Başarısız giriş denemelerini sıfırla"


# Admin site başlık ve ayarları
admin.site.site_header = 'Django Starter Yönetim Paneli'
admin.site.site_title = 'Django Starter Admin'
admin.site.index_title = 'Django Starter Yönetim Paneline Hoş Geldiniz'

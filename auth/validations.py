
import re
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password as django_validate_password
from datetime import datetime, date

# phonenumbers kütüphanesi opsiyonel - kurulmazsa basit doğrulama yapılır
try:
    import phonenumbers
    from phonenumbers import NumberParseException
    PHONENUMBERS_AVAILABLE = True
except ImportError:
    PHONENUMBERS_AVAILABLE = False


def validate_email(email):
    """
    E-posta adresi doğrulaması
    """
    if not email:
        raise ValidationError("E-posta adresi gereklidir")
    
    # E-posta formatı kontrolü
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        raise ValidationError("Geçerli bir e-posta adresi girin")
    
    # E-posta uzunluk kontrolü
    if len(email) > 254:
        raise ValidationError("E-posta adresi çok uzun")
    
    # Yasaklı domainler
    forbidden_domains = ['temp-mail.org', '10minutemail.com', 'guerrillamail.com']
    domain = email.split('@')[1].lower()
    if domain in forbidden_domains:
        raise ValidationError("Bu e-posta domaini kabul edilmiyor")
    
    return email.lower().strip()


def validate_password(password, user=None):
    """
    Şifre doğrulaması
    """
    if not password:
        raise ValidationError("Şifre gereklidir")
    
    # Minimum uzunluk
    if len(password) < 8:
        raise ValidationError("Şifre en az 8 karakter olmalıdır")
    
    # Maksimum uzunluk
    if len(password) > 128:
        raise ValidationError("Şifre en fazla 128 karakter olabilir")
    
    # En az bir büyük harf
    if not re.search(r'[A-Z]', password):
        raise ValidationError("Şifre en az bir büyük harf içermelidir")
    
    # En az bir küçük harf
    if not re.search(r'[a-z]', password):
        raise ValidationError("Şifre en az bir küçük harf içermelidir")
    
    # En az bir rakam
    if not re.search(r'\d', password):
        raise ValidationError("Şifre en az bir rakam içermelidir")
    
    # En az bir özel karakter
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise ValidationError("Şifre en az bir özel karakter içermelidir")
    
    # Yaygın şifreler kontrolü
    common_passwords = [
        '12345678', 'password', 'qwerty123', 'admin123',
        '123456789', 'password123', 'qwerty', 'abc123'
    ]
    if password.lower() in common_passwords:
        raise ValidationError("Bu şifre çok yaygın kullanılıyor")
    
    # Kullanıcı bilgileriyle benzerlik kontrolü
    if user:
        user_info = [
            user.first_name.lower() if hasattr(user, 'first_name') and user.first_name else '',
            user.last_name.lower() if hasattr(user, 'last_name') and user.last_name else '',
            user.email.split('@')[0].lower() if hasattr(user, 'email') and user.email else ''
        ]
        
        for info in user_info:
            if info and len(info) > 2 and info in password.lower():
                raise ValidationError("Şifre kişisel bilgilerinizi içeremez")
    
    # Django'nun varsayılan şifre doğrulayıcılarını da çalıştır
    try:
        django_validate_password(password, user)
    except ValidationError as e:
        raise ValidationError(e.messages)
    
    return password


def validate_username(username):
    """
    Kullanıcı adı doğrulaması
    """
    if not username:
        raise ValidationError("Kullanıcı adı gereklidir")
    
    # Uzunluk kontrolü
    if len(username) < 3:
        raise ValidationError("Kullanıcı adı en az 3 karakter olmalıdır")
    
    if len(username) > 30:
        raise ValidationError("Kullanıcı adı en fazla 30 karakter olabilir")
    
    # Karakter kontrolü (sadece harf, rakam, alt çizgi ve tire)
    if not re.match(r'^[a-zA-Z0-9_-]+$', username):
        raise ValidationError("Kullanıcı adı sadece harf, rakam, alt çizgi ve tire içerebilir")
    
    # İlk karakter harf olmalı
    if not username[0].isalpha():
        raise ValidationError("Kullanıcı adı harf ile başlamalıdır")
    
    # Yasaklı kelimeler
    forbidden_words = [
        'admin', 'root', 'administrator', 'system', 'null', 'undefined',
        'test', 'api', 'www', 'mail', 'email', 'support', 'help'
    ]
    if username.lower() in forbidden_words:
        raise ValidationError("Bu kullanıcı adı kullanılamaz")
    
    # Ardışık karakterler kontrolü
    if re.search(r'(.)\1{2,}', username):
        raise ValidationError("Kullanıcı adında ardışık aynı karakterler olamaz")
    
    return username.strip()


def validate_phone_number(phone_number, country_code='TR'):
    """
    Telefon numarası doğrulaması
    """
    if not phone_number:
        return None  # Telefon numarası opsiyonel
    
    # Boşlukları ve özel karakterleri temizle
    cleaned_number = re.sub(r'[^\d+]', '', phone_number)
    
    if PHONENUMBERS_AVAILABLE:
        try:
            # phonenumbers kütüphanesi ile doğrula
            parsed_number = phonenumbers.parse(cleaned_number, country_code)
            
            if not phonenumbers.is_valid_number(parsed_number):
                raise ValidationError("Geçerli bir telefon numarası girin")
            
            # Uluslararası format olarak döndür
            return phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164)
            
        except NumberParseException:
            raise ValidationError("Geçerli bir telefon numarası girin")
    else:
        # Eğer phonenumbers kütüphanesi kurulu değilse basit doğrulama
        if not re.match(r'^\+?[1-9]\d{1,14}$', cleaned_number):
            raise ValidationError("Geçerli bir telefon numarası girin")
        
        return cleaned_number


def validate_date_of_birth(dob):
    """
    Doğum tarihi doğrulaması
    """
    if not dob:
        return None  # Doğum tarihi opsiyonel
    
    # String ise datetime'a çevir
    if isinstance(dob, str):
        try:
            # Farklı formatları dene
            for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%d.%m.%Y', '%d-%m-%Y']:
                try:
                    dob = datetime.strptime(dob, fmt).date()
                    break
                except ValueError:
                    continue
            else:
                raise ValidationError("Geçerli bir tarih formatı kullanın (YYYY-MM-DD)")
        except ValueError:
            raise ValidationError("Geçerli bir tarih girin")
    
    # Date objesi ise kontrol et
    if isinstance(dob, datetime):
        dob = dob.date()
    
    # Yaş kontrolü
    today = date.today()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    
    if dob > today:
        raise ValidationError("Doğum tarihi gelecekte olamaz")
    
    if age < 13:
        raise ValidationError("13 yaşından küçük kullanıcılar kaydolamaz")
    
    if age > 120:
        raise ValidationError("Geçerli bir doğum tarihi girin")
    
    return dob


def validate_name(name, field_name="İsim"):
    """
    İsim doğrulaması (ad, soyad için kullanılabilir)
    """
    if not name:
        raise ValidationError(f"{field_name} gereklidir")
    
    # Uzunluk kontrolü
    if len(name) < 2:
        raise ValidationError(f"{field_name} en az 2 karakter olmalıdır")
    
    if len(name) > 50:
        raise ValidationError(f"{field_name} en fazla 50 karakter olabilir")
    
    # Sadece harf, boşluk, apostrof ve tire içerebilir
    if not re.match(r"^[a-zA-ZğüşıöçĞÜŞİÖÇ\s'-]+$", name):
        raise ValidationError(f"{field_name} sadece harf içerebilir")
    
    # İlk harfin harf olması kontrolü
    if not name[0].isalpha():
        raise ValidationError(f"{field_name} harf ile başlamalıdır")
    
    # Ardışık boşluk kontrolü
    if '  ' in name:
        raise ValidationError(f"{field_name} ardışık boşluk içeremez")
    
    return name.strip().title()


def validate_bio(bio):
    """
    Biyografi/açıklama doğrulaması
    """
    if not bio:
        return None  # Biyografi opsiyonel
    
    # Uzunluk kontrolü
    if len(bio) > 500:
        raise ValidationError("Biyografi en fazla 500 karakter olabilir")
    
    # Zararlı içerik kontrolü (basit)
    forbidden_patterns = [
        r'<script.*?>.*?</script>',  # Script tagları
        r'javascript:',              # JavaScript protokolü
        r'on\w+\s*=',               # Event handler'lar
    ]
    
    for pattern in forbidden_patterns:
        if re.search(pattern, bio, re.IGNORECASE):
            raise ValidationError("Biyografi güvenli olmayan içerik barındırıyor")
    
    return bio.strip()


def validate_company_fields(company_name=None, role=None):
    """
    Şirket bilgileri doğrulaması
    """
    errors = {}
    
    if company_name is not None:
        if company_name and len(company_name) > 100:
            errors['company_name'] = "Şirket adı en fazla 100 karakter olabilir"
    
    if role is not None:
        if role and len(role) > 50:
            errors['role'] = "Rol en fazla 50 karakter olabilir"
        
        # Geçerli roller
        valid_roles = ['user', 'admin', 'manager', 'employee', 'guest']
        if role and role not in valid_roles:
            errors['role'] = f"Geçerli roller: {', '.join(valid_roles)}"
    
    if errors:
        raise ValidationError(errors)
    
    return {'company_name': company_name, 'role': role}


def validate_profile_image(image):
    """
    Profil resmi doğrulaması
    """
    if not image:
        return None
    
    # Dosya boyutu kontrolü (5MB)
    if image.size > 5 * 1024 * 1024:
        raise ValidationError("Profil resmi en fazla 5MB olabilir")
    
    # Dosya formatı kontrolü
    allowed_formats = ['jpg', 'jpeg', 'png', 'gif', 'webp']
    file_extension = image.name.split('.')[-1].lower()
    
    if file_extension not in allowed_formats:
        raise ValidationError(f"Desteklenen formatlar: {', '.join(allowed_formats)}")
    
    return image


def validate_date_of_birth(date_string):
    """
    Doğum tarihi doğrulaması
    """
    if not date_string:
        return None
    
    try:
        # String'i date objesine çevir
        birth_date = datetime.strptime(date_string, '%Y-%m-%d').date()
        
        # Minimum yaş kontrolü (13 yaş)
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        if age < 13:
            raise ValidationError("En az 13 yaşında olmalısınız")
        
        # Maksimum yaş kontrolü (120 yaş)
        if age > 120:
            raise ValidationError("Lütfen geçerli bir doğum tarihi girin")
        
        # Gelecek tarih kontrolü
        if birth_date > today:
            raise ValidationError("Doğum tarihi gelecekte olamaz")
        
        return birth_date
        
    except ValueError:
        raise ValidationError("Geçerli bir tarih formatı girin (YYYY-MM-DD)")


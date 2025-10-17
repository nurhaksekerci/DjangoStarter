# 🚀 Django Başlangıç Kiti

<div align="center">

![Django](https://img.shields.io/badge/Django-5.2.7-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![HTMX](https://img.shields.io/badge/HTMX-1.9.10-3D72D7?style=for-the-badge&logo=htmx&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Gelişmiş kimlik doğrulama, 2FA ve modern UI bileşenleri ile production-ready Django başlangıç şablonu**

[Özellikler](#-özellikler) • [Hızlı Başlangıç](#-hızlı-başlangıç) • [Teknoloji Yığını](#-teknoloji-yığını) • [Ekran Görüntüleri](#-ekran-görüntüleri)

</div>

---

## 🎯 Genel Bakış

Django Başlangıç Kiti, kurumsal seviye kimlik doğrulama, modern UI bileşenleri ve gelişmiş güvenlik özellikleri sağlayan kapsamlı, production-ready bir başlangıç şablonudur. Django 5.2.7 ile oluşturulmuş ve dinamik etkileşimler için HTMX ile geliştirilmiştir. Bu başlangıç kiti haftalarca sürecek başlangıç geliştirme işini ortadan kaldırır.

---

## ✨ Özellikler

### 🔐 **Gelişmiş Kimlik Doğrulama Sistemi**
- ✅ **E-posta tabanlı Kimlik Doğrulama** e-posta doğrulaması ile
- ✅ **İki Faktörlü Kimlik Doğrulama (2FA)** e-posta kodları ile
- ✅ **Şifre Sıfırlama** güvenli token sistemi ile
- ✅ **Hesap Güvenliği** giriş deneme takibi ile
- ✅ **Oturum Yönetimi** IP ve kullanıcı aracısı takibi ile
- ✅ **Hesap Kilitleme** brute force saldırılara karşı koruma

### 👤 **Kullanıcı Yönetimi**
- ✅ **Kullanıcı Profilleri** avatar yükleme ve biyografi ile
- ✅ **Profil Düzenleme** HTMX destekli modal'lar ile
- ✅ **Hesap Devre Dışı Bırakma/Silme** şifre onayı ile
- ✅ **Şirket/Organizasyon** kurumsal kullanım desteği
- ✅ **Rol tabanlı Erişim** sistemi hazır
- ✅ **Çok dil** desteği (Türkçe/İngilizce)

### 🎨 **Modern UI/UX**
- ✅ **Responsive Tasarım** Bootstrap 5 ile
- ✅ **HTMX Entegrasyonu** dinamik etkileşimler için
- ✅ **Modern Dashboard** sekmeli navigasyon ile
- ✅ **Toast Bildirimleri** kullanıcı geri bildirimi için
- ✅ **Yükleme Göstergeleri** ve yumuşak animasyonlar
- ✅ **Profesyonel Formlar** doğrulama ile

### 🛡️ **Güvenlik Özellikleri**
- ✅ **CSRF Koruması** varsayılan olarak etkin
- ✅ **Rate Limiting** hassas işlemler için
- ✅ **Girdi Doğrulama** özel doğrulayıcılar ile
- ✅ **SQL Injection** koruması
- ✅ **XSS Koruması** uygun escape ile
- ✅ **Güvenli Headers** konfigürasyonu hazır

---

## 🛠️ Teknoloji Yığını

### **Backend**
- **Django 5.2.7** - Python web framework
- **SQLite** - Veritabanı (PostgreSQL/MySQL'e kolayca değiştirilebilir)
- **Pillow** - Avatar'lar için görüntü işleme
- **PyOTP** - İki faktörlü kimlik doğrulama
- **QRCode** - QR kodu oluşturma
- **python-phonenumbers** - Telefon numarası doğrulama

### **Frontend**
- **HTMX 1.9.10** - JavaScript olmadan dinamik etkileşimler
- **Bootstrap 5** - CSS framework
- **Bootstrap Icons** - İkon kütüphanesi
- **Duralux Template** - elements.envato.com'dan profesyonel UI template
- **Özel CSS** - Ek stillendirme

---

## 🚀 Hızlı Başlangıç

### Gereksinimler
- Python 3.12 veya üzeri
- Git
- pip (Python paket yükleyicisi)

### 1. Repository'yi Klonlayın
```bash
git clone https://github.com/nurhaksekerci/django-starter-kit.git
cd django-starter-kit
```

### 2. Sanal Ortam Oluşturun
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### 4. Ortam Konfigürasyonu
```bash
# Ortam şablonunu kopyalayın
cp .env.example .env

# .env dosyasını ayarlarınızla düzenleyin
# DJANGO_SECRET_KEY=your-secret-key-here
# DEBUG=True
# EMAIL_HOST=smtp.gmail.com
```

### 5. Veritabanı Kurulumu
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 6. Geliştirme Sunucusunu Çalıştırın
```bash
python manage.py runserver
```

---

# 🚀 Django Starter Kit

<div align="center">

![Django](https://img.shields.io/badge/Django-5.2.7-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![HTMX](https://img.shields.io/badge/HTMX-1.9.10-3D72D7?style=for-the-badge&logo=htmx&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Production-ready Django starter template with advanced authentication, 2FA, and modern UI components**

[Features](#-features) • [Quick Start](#-quick-start) • [Tech Stack](#-tech-stack) • [Screenshots](#-screenshots)

</div>

---

## 🎯 Overview

Django Starter Kit is a comprehensive, production-ready starter template that provides enterprise-level authentication, modern UI components, and advanced security features. Built with Django 5.2.7 and enhanced with HTMX for dynamic interactions, this starter kit eliminates weeks of initial development work.

---

## ✨ Features

### 🔐 **Advanced Authentication System**
- ✅ **Email-based Authentication** with email verification
- ✅ **Two-Factor Authentication (2FA)** with email codes
- ✅ **Password Reset** with secure token system
- ✅ **Account Security** with login attempt tracking
- ✅ **Session Management** with IP and user agent tracking
- ✅ **Account Lockout** protection against brute force attacks

### 👤 **User Management**
- ✅ **User Profiles** with avatar upload and bio
- ✅ **Profile Editing** with HTMX-powered modals
- ✅ **Account Deactivation/Deletion** with password confirmation
- ✅ **Company/Organization** support for enterprise use
- ✅ **Role-based Access** system ready
- ✅ **Multi-language** support (Turkish/English)

### 🎨 **Modern UI/UX**
- ✅ **Responsive Design** with Bootstrap 5
- ✅ **HTMX Integration** for dynamic interactions
- ✅ **Modern Dashboard** with tabbed navigation
- ✅ **Toast Notifications** for user feedback
- ✅ **Loading Indicators** and smooth animations
- ✅ **Professional Forms** with validation

### 🛡️ **Security Features**
- ✅ **CSRF Protection** enabled by default
- ✅ **Rate Limiting** for sensitive operations
- ✅ **Input Validation** with custom validators
- ✅ **SQL Injection** protection
- ✅ **XSS Protection** with proper escaping
- ✅ **Secure Headers** configuration ready

---

## 🛠️ Tech Stack

### **Backend**
- **Django 5.2.7** - Python web framework
- **SQLite** - Database (easily changeable to PostgreSQL/MySQL)
- **Pillow** - Image processing for avatars
- **PyOTP** - Two-factor authentication
- **QRCode** - QR code generation
- **python-phonenumbers** - Phone number validation

### **Frontend**
- **HTMX 1.9.10** - Dynamic interactions without JavaScript
- **Bootstrap 5** - CSS framework
- **Bootstrap Icons** - Icon library
- **Duralux Template** - Professional UI template from elements.envato.com
- **Custom CSS** - Additional styling

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12 or higher
- Git
- pip (Python package installer)

### 1. Clone the Repository
```bash
git clone https://github.com/nurhaksekerci/django-starter-kit.git
cd django-starter-kit
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings
# DJANGO_SECRET_KEY=your-secret-key-here
# DEBUG=True
```

### 5. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 6. Run Development Server
```bash
python manage.py runserver
```

---

# 🚀 Django Starter Kit

<div align="center">

![Django](https://img.shields.io/badge/Django-5.2.7-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![HTMX](https://img.shields.io/badge/HTMX-1.9.10-3D72D7?style=for-the-badge&logo=htmx&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Produktionsbereite Django-Starter-Vorlage mit erweiterter Authentifizierung, 2FA und modernen UI-Komponenten**

[Funktionen](#-funktionen) • [Schnellstart](#-schnellstart) • [Tech-Stack](#-tech-stack) • [Screenshots](#-screenshots)

</div>

---

## 🎯 Überblick

Django Starter Kit ist eine umfassende, produktionsbereite Starter-Vorlage, die Authentifizierung auf Unternehmensebene, moderne UI-Komponenten und erweiterte Sicherheitsfunktionen bietet. Erstellt mit Django 5.2.7 und erweitert mit HTMX für dynamische Interaktionen, eliminiert dieses Starter Kit wochenlange anfängliche Entwicklungsarbeit.

---

## ✨ Funktionen

### 🔐 **Erweiterte Authentifizierungssystem**
- ✅ **E-Mail-basierte Authentifizierung** mit E-Mail-Verifizierung
- ✅ **Zwei-Faktor-Authentifizierung (2FA)** mit E-Mail-Codes
- ✅ **Passwort-Reset** mit sicherem Token-System
- ✅ **Konto-Sicherheit** mit Login-Versuch-Tracking
- ✅ **Session-Management** mit IP- und User-Agent-Tracking
- ✅ **Konto-Sperrung** Schutz gegen Brute-Force-Angriffe

### 👤 **Benutzerverwaltung**
- ✅ **Benutzerprofile** mit Avatar-Upload und Bio
- ✅ **Profil-Bearbeitung** mit HTMX-gesteuerten Modals
- ✅ **Konto-Deaktivierung/Löschung** mit Passwort-Bestätigung
- ✅ **Unternehmen/Organisation** Unterstützung für Unternehmensnutzung
- ✅ **Rollenbasierter Zugang** System bereit
- ✅ **Mehrsprachige** Unterstützung (Türkisch/Englisch)

### 🎨 **Moderne UI/UX**
- ✅ **Responsive Design** mit Bootstrap 5
- ✅ **HTMX-Integration** für dynamische Interaktionen
- ✅ **Modernes Dashboard** mit Tab-Navigation
- ✅ **Toast-Benachrichtigungen** für Benutzerfeedback
- ✅ **Ladeindikatoren** und sanfte Animationen
- ✅ **Professionelle Formulare** mit Validierung

### 🛡️ **Sicherheitsfunktionen**
- ✅ **CSRF-Schutz** standardmäßig aktiviert
- ✅ **Rate Limiting** für sensible Operationen
- ✅ **Eingabe-Validierung** mit benutzerdefinierten Validatoren
- ✅ **SQL-Injection** Schutz
- ✅ **XSS-Schutz** mit ordnungsgemäßem Escaping
- ✅ **Sichere Headers** Konfiguration bereit

---

## 🛠️ Tech-Stack

### **Backend**
- **Django 5.2.7** - Python Web-Framework
- **SQLite** - Datenbank (einfach änderbar zu PostgreSQL/MySQL)
- **Pillow** - Bildverarbeitung für Avatare
- **PyOTP** - Zwei-Faktor-Authentifizierung
- **QRCode** - QR-Code-Generierung
- **python-phonenumbers** - Telefonnummer-Validierung

### **Frontend**
- **HTMX 1.9.10** - Dynamische Interaktionen ohne JavaScript
- **Bootstrap 5** - CSS-Framework
- **Bootstrap Icons** - Icon-Bibliothek
- **Duralux Template** - Professionelle UI-Vorlage von elements.envato.com
- **Benutzerdefiniertes CSS** - Zusätzliches Styling

---

## 🚀 Schnellstart

### Voraussetzungen
- Python 3.12 oder höher
- Git
- pip (Python-Paket-Installer)

### 1. Repository klonen
```bash
git clone https://github.com/nurhaksekerci/django-starter-kit.git
cd django-starter-kit
```

### 2. Virtuelle Umgebung erstellen
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Abhängigkeiten installieren
```bash
pip install -r requirements.txt
```

### 4. Umgebungskonfiguration
```bash
# Umgebungsvorlage kopieren
cp .env.example .env

# .env-Datei mit Ihren Einstellungen bearbeiten
# DJANGO_SECRET_KEY=ihr-geheimer-schlüssel-hier
# DEBUG=True
```

### 5. Datenbank-Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 6. Entwicklungsserver starten
```bash
python manage.py runserver
```

---

## 📄 Lizenz

Dieses Projekt ist unter der MIT-Lizenz lizenziert - siehe die [LICENSE](LICENSE) Datei für Details.

---

<div align="center">

**Mit ❤️ und Django erstellt**

**Bereit, erstaunliche Webanwendungen zu erstellen? Beginnen Sie mit Django Starter Kit!**

</div>

---

## � Ana Özellik Demosu

### 🔐 **Giriş Sistemi**
- Modern responsive giriş formu
- E-posta doğrulaması gerekli
- Başarısız giriş deneme koruması

### � **Kullanıcı Profili**
- Kapsamlı profil yönetimi
- Avatar yükleme ve dosya doğrulama
- Sekmeli arayüz (Genel Bakış, Faturalama, Güvenlik)

### 🛡️ **İki Faktörlü Kimlik Doğrulama**
- Basit toggle tabanlı 2FA kurulumu
- E-posta tabanlı doğrulama kodları
- Güvenlik için rate limiting

---

## 📱 Key Features Demo

### 🔐 **Login System**
- Modern responsive login form
- Email verification required
- Failed login attempt protection

### 👤 **User Profile**
- Comprehensive profile management
- Avatar upload with file validation
- Tabbed interface (Overview, Billing, Security)

### 🛡️ **Two-Factor Authentication**
- Simple toggle-based 2FA setup
- Email-based verification codes
- Rate limiting for security

---

## 📱 Hauptfunktionen Demo

### 🔐 **Login-System**
- Modernes responsives Login-Formular
- E-Mail-Verifizierung erforderlich
- Schutz vor fehlgeschlagenen Login-Versuchen

### 👤 **Benutzerprofil**
- Umfassendes Profil-Management
- Avatar-Upload mit Datei-Validierung
- Tab-Interface (Übersicht, Abrechnung, Sicherheit)

### 🛡️ **Zwei-Faktor-Authentifizierung**
- Einfaches Toggle-basiertes 2FA-Setup
- E-Mail-basierte Verifizierungscodes
- Rate Limiting für Sicherheit

---

## 🤝 Katkıda Bulunma / Contributing / Mitwirken

Katkılarınızı memnuniyetle karşılıyoruz! / We welcome contributions! / Wir begrüßen Beiträge!

1. **Fork** the repository / Repository'yi fork'layın / Repository forken
2. **Create** a feature branch / Özellik dalı oluşturun / Feature-Branch erstellen
3. **Test** your changes / Değişikliklerinizi test edin / Änderungen testen
4. **Commit** and **Push** / Commit ve Push / Commit und Push
5. **Open** a Pull Request / Pull Request açın / Pull Request öffnen

---

## 📄 Lisans / License / Lizenz

Bu proje MIT Lisansı altında lisanslanmıştır / This project is licensed under the MIT License / Dieses Projekt ist unter der MIT-Lizenz lizenziert

---

## 💎 Destek / Support / Unterstützung

Bu projeyi faydalı buluyorsanız: / If you find this project helpful: / Wenn Sie dieses Projekt hilfreich finden:
- ⭐ **Repository'yi yıldızlayın** / **Star** the repository / **Repository markieren**
- 🐛 **Hataları bildirin** / **Report** bugs / **Fehler melden**
- 💡 **Yeni özellikler önerin** / **Suggest** features / **Features vorschlagen**

---

<div align="center">

**❤️ ve Django ile yapıldı**  
**Made with ❤️ and Django**  
**Mit ❤️ und Django erstellt**

**Harika web uygulamaları oluşturmaya hazır mısınız? Django Starter Kit ile başlayın!**  
**Ready to build amazing web applications? Start with Django Starter Kit!**  
**Bereit, erstaunliche Webanwendungen zu erstellen? Beginnen Sie mit Django Starter Kit!**

</div>

// Django Starter - Interactive JavaScript
document.addEventListener('DOMContentLoaded', function() {
    
    // Navbar scroll effect
    const navbar = document.querySelector('.navbar');
    let lastScrollY = window.scrollY;
    
    function updateNavbar() {
        const currentScrollY = window.scrollY;
        
        if (currentScrollY > 100) {
            navbar.style.background = 'rgba(255, 255, 255, 0.95)';
            navbar.style.boxShadow = '0 4px 20px rgba(0, 0, 0, 0.1)';
        } else {
            navbar.style.background = 'rgba(255, 255, 255, 0.8)';
            navbar.style.boxShadow = 'none';
        }
        
        // Hide/show navbar on scroll
        if (currentScrollY > lastScrollY && currentScrollY > 200) {
            navbar.style.transform = 'translateY(-100%)';
        } else {
            navbar.style.transform = 'translateY(0)';
        }
        
        lastScrollY = currentScrollY;
    }
    
    window.addEventListener('scroll', updateNavbar);
    
    // Smooth scrolling DISABLED - Using default browser behavior
    // const anchorLinks = document.querySelectorAll('a[href^="#"]');
    // anchorLinks.forEach(link => {
    //     link.addEventListener('click', function(e) {
    //         e.preventDefault();
    //         const targetId = this.getAttribute('href');
    //         const targetSection = document.querySelector(targetId);
    //         
    //         if (targetSection) {
    //             // Calculate dynamic navbar height with extra padding
    //             const navbarHeight = navbar ? navbar.getBoundingClientRect().height : 80;
    //             const extraPadding = 50; // More padding for better visual separation
    //             const offsetTop = targetSection.offsetTop - navbarHeight - extraPadding;
    //             
    //             window.scrollTo({
    //                 top: Math.max(0, offsetTop), // Ensure we don't scroll above page top
    //                 behavior: 'smooth'
    //             });
    //         }
    //     });
    // });
    
    // Feature cards animation on scroll - DISABLED
    // const observerOptions = {
    //     threshold: 0.1,
    //     rootMargin: '0px 0px -50px 0px'
    // };
    // 
    // const observer = new IntersectionObserver(function(entries) {
    //     entries.forEach(entry => {
    //         if (entry.isIntersecting) {
    //             entry.target.classList.add('animate');
    //         }
    //     });
    // }, observerOptions);
    // 
    // // Observe feature cards
    // const featureCards = document.querySelectorAll('.feature-card');
    // featureCards.forEach(card => {
    //     observer.observe(card);
    // });
    
    // Code window interactive effects
    const codeWindow = document.querySelector('.code-window');
    if (codeWindow) {
        codeWindow.addEventListener('mouseenter', function() {
            this.style.transform = 'perspective(1000px) rotateY(0deg) rotateX(0deg) scale(1.02)';
        });
        
        codeWindow.addEventListener('mouseleave', function() {
            this.style.transform = 'perspective(1000px) rotateY(-5deg) rotateX(5deg) scale(1)';
        });
    }
    
    // Mockup dashboard animation
    const mockupCards = document.querySelectorAll('.mockup-card');
    let cardIndex = 0;
    
    function animateMockupCards() {
        mockupCards.forEach((card, index) => {
            card.style.transform = 'scale(1)';
            card.style.background = 'white';
        });
        
        if (mockupCards[cardIndex]) {
            mockupCards[cardIndex].style.transform = 'scale(1.05)';
            mockupCards[cardIndex].style.background = '#f0f9ff';
        }
        
        cardIndex = (cardIndex + 1) % mockupCards.length;
    }
    
    // Start mockup animation
    if (mockupCards.length > 0) {
        setInterval(animateMockupCards, 2000);
    }
    
    // Parallax effect for hero section - DISABLED
    // const hero = document.querySelector('.hero');
    // if (hero) {
    //     window.addEventListener('scroll', function() {
    //         const scrolled = window.pageYOffset;
    //         const parallax = scrolled * 0.5;
    //         hero.style.transform = `translateY(${parallax}px)`;
    //     });
    // }
    
    // Button hover effects with ripple
    function createRipple(e) {
        const button = e.currentTarget;
        const rect = button.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;
        
        const ripple = document.createElement('span');
        ripple.classList.add('ripple');
        ripple.style.cssText = `
            position: absolute;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.3);
            transform: scale(0);
            animation: ripple-animation 0.6s linear;
            left: ${x}px;
            top: ${y}px;
            width: ${size}px;
            height: ${size}px;
            pointer-events: none;
        `;
        
        button.style.position = 'relative';
        button.style.overflow = 'hidden';
        button.appendChild(ripple);
        
        setTimeout(() => {
            ripple.remove();
        }, 600);
    }
    
    // Add ripple effect to buttons
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(button => {
        button.addEventListener('click', createRipple);
    });
    
    // Typing animation for hero title - DISABLED to prevent HTML corruption
    // const heroTitle = document.querySelector('.hero-title');
    // if (heroTitle) {
    //     const originalText = heroTitle.innerHTML;
    //     heroTitle.innerHTML = '';
    //     
    //     let i = 0;
    //     function typeWriter() {
    //         if (i < originalText.length) {
    //             heroTitle.innerHTML += originalText.charAt(i);
    //             i++;
    //             setTimeout(typeWriter, 50);
    //         }
    //     }
    //     
    //     // Start typing animation after page load
    //     setTimeout(typeWriter, 1000);
    // }
    
    // Stats counter animation - DISABLED to prevent scroll-based triggers
    // const stats = document.querySelectorAll('.stat-number');
    // const statsSection = document.querySelector('.hero-stats');
    // 
    // function animateStats() {
    //     stats.forEach(stat => {
    //         const text = stat.textContent;
    //         if (text.includes('+')) {
    //             const number = parseInt(text.replace('+', ''));
    //             let current = 0;
    //             const increment = number / 50;
    //             const timer = setInterval(() => {
    //                 current += increment;
    //                 if (current >= number) {
    //                     current = number;
    //                     clearInterval(timer);
    //                     stat.textContent = number + '+';
    //                 } else {
    //                     stat.textContent = Math.ceil(current) + '+';
    //                 }
    //             }, 50);
    //         }
    //     });
    // }
    // 
    // // Trigger stats animation when hero is visible
    // if (statsSection) {
    //     const statsObserver = new IntersectionObserver(function(entries) {
    //         entries.forEach(entry => {
    //             if (entry.isIntersecting) {
    //                 setTimeout(animateStats, 1500);
    //                 statsObserver.unobserve(entry.target);
    //             }
    //         });
    //     });
    //     
    //     statsObserver.observe(statsSection);
    // }
    
    // Mobile menu toggle (for future use)
    const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (mobileMenuToggle && navMenu) {
        mobileMenuToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
            this.classList.toggle('active');
        });
    }
    
    // Form animations (if any forms exist)
    const formInputs = document.querySelectorAll('input, textarea, select');
    formInputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });
        
        input.addEventListener('blur', function() {
            if (this.value === '') {
                this.parentElement.classList.remove('focused');
            }
        });
    });
    
    // Scroll to top button
    const scrollTopBtn = document.createElement('button');
    scrollTopBtn.innerHTML = '<i class="fas fa-arrow-up"></i>';
    scrollTopBtn.className = 'scroll-top-btn';
    scrollTopBtn.style.cssText = `
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background: var(--primary);
        color: white;
        border: none;
        cursor: pointer;
        opacity: 0;
        transform: translateY(20px);
        transition: all 0.3s ease;
        z-index: 1000;
        box-shadow: var(--shadow-lg);
    `;
    
    document.body.appendChild(scrollTopBtn);
    
    window.addEventListener('scroll', function() {
        if (window.pageYOffset > 300) {
            scrollTopBtn.style.opacity = '1';
            scrollTopBtn.style.transform = 'translateY(0)';
        } else {
            scrollTopBtn.style.opacity = '0';
            scrollTopBtn.style.transform = 'translateY(20px)';
        }
    });
    
    scrollTopBtn.addEventListener('click', function() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
    
    // Theme switcher (optional)
    function createThemeToggle() {
        const themeToggle = document.createElement('button');
        themeToggle.innerHTML = '<i class="fas fa-moon"></i>';
        themeToggle.className = 'theme-toggle';
        themeToggle.style.cssText = `
            position: fixed;
            top: 50%;
            right: 2rem;
            width: 50px;
            height: 50px;
            border-radius: 50%;
            background: var(--bg-card);
            color: var(--text-primary);
            border: 1px solid var(--border);
            cursor: pointer;
            transition: all 0.3s ease;
            z-index: 1000;
            box-shadow: var(--shadow);
            display: none;
        `;
        
        document.body.appendChild(themeToggle);
        
        themeToggle.addEventListener('click', function() {
            document.body.classList.toggle('dark-theme');
            const icon = this.querySelector('i');
            if (document.body.classList.contains('dark-theme')) {
                icon.className = 'fas fa-sun';
            } else {
                icon.className = 'fas fa-moon';
            }
        });
    }
    
    // Performance optimization - debounce scroll events
    function debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
    
    // Apply debouncing to scroll events
    const debouncedNavbarUpdate = debounce(updateNavbar, 10);
    window.removeEventListener('scroll', updateNavbar);
    window.addEventListener('scroll', debouncedNavbarUpdate);
    
    console.log('🚀 Django Starter JavaScript loaded successfully!');
});

// CSS for ripple animation
const style = document.createElement('style');
style.textContent = `
    @keyframes ripple-animation {
        to {
            transform: scale(2);
            opacity: 0;
        }
    }
    
    .scroll-top-btn:hover {
        background: var(--primary-dark) !important;
        transform: translateY(-2px) !important;
    }
    
    .theme-toggle:hover {
        background: var(--bg-secondary) !important;
        transform: scale(1.1) !important;
    }
    
    .focused {
        transform: translateY(-2px);
    }
    
    .nav-menu.active {
        display: flex !important;
        flex-direction: column;
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        background: white;
        box-shadow: var(--shadow-lg);
        padding: 1rem;
    }
    
    .mobile-menu-toggle {
        display: none;
        flex-direction: column;
        gap: 4px;
        background: none;
        border: none;
        cursor: pointer;
        padding: 0.5rem;
    }
    
    .mobile-menu-toggle span {
        width: 25px;
        height: 3px;
        background: var(--text-primary);
        transition: all 0.3s ease;
    }
    
    .mobile-menu-toggle.active span:nth-child(1) {
        transform: rotate(45deg) translate(6px, 6px);
    }
    
    .mobile-menu-toggle.active span:nth-child(2) {
        opacity: 0;
    }
    
    .mobile-menu-toggle.active span:nth-child(3) {
        transform: rotate(-45deg) translate(6px, -6px);
    }
    
    @media (max-width: 768px) {
        .mobile-menu-toggle {
            display: flex;
        }
    }
    
    .dark-theme {
        --bg-primary: #0f172a;
        --bg-secondary: #1e293b;
        --bg-card: #334155;
        --text-primary: #f8fafc;
        --text-secondary: #cbd5e1;
        --border: #475569;
    }
`;

document.head.appendChild(style);
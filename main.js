// GiggleMart Global JS

document.addEventListener('DOMContentLoaded', () => {
    // 1. Dark Mode Toggle
    const darkModeBtn = document.getElementById('dark-mode-toggle');
    const systemDarkMode = window.matchMedia('(prefers-color-scheme: dark)');
    
    const applyDarkMode = (isDark) => {
        if (isDark) {
            document.body.classList.add('dark-mode');
            if (darkModeBtn) darkModeBtn.innerHTML = '☀️';
        } else {
            document.body.classList.remove('dark-mode');
            if (darkModeBtn) darkModeBtn.innerHTML = '🌙';
        }
    };

    // Load initial dark mode state
    const savedDarkMode = localStorage.getItem('darkMode');
    if (savedDarkMode !== null) {
        applyDarkMode(savedDarkMode === 'enabled');
    } else {
        applyDarkMode(systemDarkMode.matches);
    }

    if (darkModeBtn) {
        darkModeBtn.addEventListener('click', () => {
            const isDark = document.body.classList.contains('dark-mode');
            applyDarkMode(!isDark);
            localStorage.setItem('darkMode', !isDark ? 'enabled' : 'disabled');
        });
    }

    // 2. Sticky Header Scroll Effect
    const header = document.querySelector('.header');
    if (header) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 50) {
                header.classList.add('scrolled');
            } else {
                header.classList.remove('scrolled');
            }
        });
    }

    // 3. Back to Top Button
    const backToTopBtn = document.getElementById('back-to-top');
    if (backToTopBtn) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 300) {
                backToTopBtn.classList.add('active');
            } else {
                backToTopBtn.classList.remove('active');
            }
        });

        backToTopBtn.addEventListener('click', () => {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }

    // 4. Mobile Menu Toggle
    const menuToggle = document.getElementById('menu-toggle');
    const navMenu = document.getElementById('nav-menu');
    if (menuToggle && navMenu) {
        menuToggle.addEventListener('click', () => {
            navMenu.classList.toggle('active');
            const isActive = navMenu.classList.contains('active');
            menuToggle.innerHTML = isActive ? '✕' : '☰';
        });
    }

    // 5. Image Selector & Zoom (Product Detail Page)
    const mainImg = document.getElementById('detail-main-image');
    const mainImgWrapper = document.querySelector('.detail-main-img-wrapper');
    const thumbnails = document.querySelectorAll('.thumb-img');

    if (thumbnails && mainImg) {
        thumbnails.forEach(thumb => {
            thumb.addEventListener('click', () => {
                thumbnails.forEach(t => t.classList.remove('active'));
                thumb.classList.add('active');
                mainImg.src = thumb.src;
            });
        });
    }

    // Image Zoom Feature on Hover
    if (mainImgWrapper && mainImg) {
        mainImgWrapper.addEventListener('mousemove', (e) => {
            const rect = mainImgWrapper.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const xPercent = (x / rect.width) * 100;
            const yPercent = (y / rect.height) * 100;
            
            mainImg.style.transformOrigin = `${xPercent}% ${yPercent}%`;
            mainImg.style.transform = 'scale(2)';
        });
        
        mainImgWrapper.addEventListener('mouseleave', () => {
            mainImg.style.transform = 'scale(1)';
            mainImg.style.transformOrigin = 'center center';
        });
    }

    // 6. Tabs Management (Details Page)
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    if (tabBtns.length > 0) {
        tabBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const target = btn.dataset.tab;
                
                tabBtns.forEach(b => b.classList.remove('active'));
                tabContents.forEach(c => c.classList.remove('active'));
                
                btn.classList.add('active');
                const targetContent = document.getElementById(`tab-${target}`);
                if (targetContent) targetContent.classList.add('active');
            });
        });
    }

    // 7. Auto close alert toast after 4s
    const flashAlerts = document.querySelectorAll('.toast');
    flashAlerts.forEach(alert => {
        setTimeout(() => {
            alert.classList.add('fade-out');
            setTimeout(() => alert.remove(), 300);
        }, 4000);
    });
});

// Toast Helper Function
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    let icon = '🔔';
    if (type === 'success') icon = '✅';
    if (type === 'error') icon = '❌';
    if (type === 'warning') icon = '⚠️';

    toast.innerHTML = `
        <span>${icon}</span>
        <div>${message}</div>
    `;
    
    container.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('fade-out');
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Global AJAX Actions
function toggleWishlist(productId) {
    fetch(`/wishlist/toggle/${productId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            showToast(data.message, 'success');
            
            // Toggle visual class if page has wishlist button for that product
            const btn = document.querySelector(`.wishlist-btn[data-id="${productId}"]`);
            if (btn) {
                btn.classList.toggle('active');
            }
            
            // Update nav badge count
            const wishlistBadge = document.getElementById('wishlist-badge');
            if (wishlistBadge) {
                if (data.count > 0) {
                    wishlistBadge.textContent = data.count;
                    wishlistBadge.style.display = 'flex';
                } else {
                    wishlistBadge.style.display = 'none';
                }
            }
        } else if (data.status === 'unauthorized') {
            showToast('Please login to manage wishlist', 'warning');
            setTimeout(() => {
                window.location.href = '/login';
            }, 1000);
        } else {
            showToast(data.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showToast('Something went wrong', 'error');
    });
}

function addToCart(productId, quantity = 1) {
    fetch('/cart/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ product_id: productId, quantity: quantity })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            showToast(data.message, 'success');
            
            // Update cart badge count
            const cartBadge = document.getElementById('cart-badge');
            if (cartBadge) {
                if (data.count > 0) {
                    cartBadge.textContent = data.count;
                    cartBadge.style.display = 'flex';
                } else {
                    cartBadge.style.display = 'none';
                }
            }
        } else if (data.status === 'unauthorized') {
            showToast('Please login to manage cart', 'warning');
            setTimeout(() => {
                window.location.href = '/login';
            }, 1000);
        } else {
            showToast(data.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showToast('Something went wrong', 'error');
    });
}

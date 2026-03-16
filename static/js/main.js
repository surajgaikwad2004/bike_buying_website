/**
 * BikeBazaar - Main JavaScript
 */

// ---- Toast Notification ----
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const msg = document.getElementById('toastMessage');
    
    if (!toast || !msg) {
        // Fallback: create toast if not present
        const div = document.createElement('div');
        div.style.cssText = `
            position: fixed; bottom: 20px; right: 20px; z-index: 9999;
            background: ${type === 'success' ? '#198754' : type === 'warning' ? '#ffc107' : '#0d6efd'};
            color: white; padding: 12px 20px; border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2); font-weight: 500;
            animation: slideIn 0.3s ease;
        `;
        div.textContent = message;
        document.body.appendChild(div);
        setTimeout(() => div.remove(), 3000);
        return;
    }
    
    msg.textContent = message;
    toast.style.background = type === 'success' ? '#198754' : 
                              type === 'warning' ? '#e6a817' : '#0d6efd';
    
    const bsToast = new bootstrap.Toast(toast, { delay: 3000 });
    bsToast.show();
}

// ---- Auto-dismiss alerts ----
document.addEventListener('DOMContentLoaded', function() {
    // Auto dismiss flash messages after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
    
    // Active nav link highlighting
    const currentPath = window.location.pathname;
    document.querySelectorAll('#mainNav .nav-link').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active', 'text-accent');
        }
    });
});

// ---- Navbar scroll effect ----
window.addEventListener('scroll', function() {
    const nav = document.getElementById('mainNav');
    if (nav) {
        if (window.scrollY > 50) {
            nav.style.boxShadow = '0 4px 30px rgba(0,0,0,0.4)';
        } else {
            nav.style.boxShadow = '0 2px 20px rgba(0,0,0,0.3)';
        }
    }
});

// ---- Form validation ----
document.querySelectorAll('form[method="post"]').forEach(form => {
    form.addEventListener('submit', function(e) {
        const required = this.querySelectorAll('[required]');
        let valid = true;
        
        required.forEach(field => {
            if (!field.value.trim()) {
                field.classList.add('is-invalid');
                valid = false;
            } else {
                field.classList.remove('is-invalid');
            }
        });
        
        if (!valid) {
            e.preventDefault();
            showToast('Please fill all required fields!', 'warning');
        }
    });
});

// ---- Image lazy loading fallback ----
document.querySelectorAll('img').forEach(img => {
    img.addEventListener('error', function() {
        this.src = 'https://via.placeholder.com/400x250/1a1a2e/FF6B00?text=BikeBazaar';
    });
});

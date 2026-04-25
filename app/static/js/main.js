/**
* AI Tutor - Main JavaScript
* Common functionality for the application
*/

// Theme Management
const ThemeManager = {
    STORAGE_KEY: 'ai-tutor-theme',
    
    // Get current theme from localStorage or system preference
    getTheme() {
        const stored = localStorage.getItem(this.STORAGE_KEY);
        if (stored) {
            return stored;
        }
        // Check system preference
        if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            return 'dark';
        }
        return 'light';
    },
    
    // Set theme and update DOM
    setTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem(this.STORAGE_KEY, theme);
        this.updateIcon(theme);
    },
    
    // Update the toggle button icon
    updateIcon(theme) {
        const icon = document.getElementById('theme-icon');
        if (icon) {
            icon.textContent = theme === 'dark' ? '☀️' : '🌙';
        }
    },
    
    // Toggle between light and dark themes
    toggle() {
        const current = this.getTheme();
        const next = current === 'dark' ? 'light' : 'dark';
        this.setTheme(next);
    },
    
    // Initialize theme on page load
    init() {
        const theme = this.getTheme();
        this.setTheme(theme);
        
        // Listen for system theme changes
        if (window.matchMedia) {
            window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
                if (!localStorage.getItem(this.STORAGE_KEY)) {
                    this.setTheme(e.matches ? 'dark' : 'light');
                }
            });
        }
        
        // Set up toggle button click handler
        const toggleBtn = document.getElementById('theme-toggle');
        if (toggleBtn) {
            toggleBtn.addEventListener('click', () => this.toggle());
        }
    }
};

// Utility functions
const Utils = {
    // Format date to locale string
    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    },
    
    // Escape HTML to prevent XSS
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    },
    
    // Debounce function
    debounce(func, wait) {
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
};

// Flash message auto-dismiss and theme initialization
document.addEventListener('DOMContentLoaded', function() {
// Initialize theme
ThemeManager.init();

const flashMessages = document.querySelectorAll('.flash-message');
flashMessages.forEach(message => {
// Auto-dismiss after 5 seconds
setTimeout(() => {
message.style.animation = 'slideOut 0.3s ease forwards';
setTimeout(() => message.remove(), 300);
}, 5000);
});

// Add slideOut animation
const style = document.createElement('style');
style.textContent = `
@keyframes slideOut {
from {
transform: translateX(0);
opacity: 1;
}
to {
transform: translateX(100%);
opacity: 0;
}
}
`;
document.head.appendChild(style);
});

// Form validation
function validateForm(form) {
    const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        if (!input.value.trim()) {
            isValid = false;
            input.classList.add('error');
            
            // Add error message if not exists
            let errorMsg = input.parentElement.querySelector('.error-text');
            if (!errorMsg) {
                errorMsg = document.createElement('span');
                errorMsg.className = 'error-text';
                errorMsg.textContent = 'This field is required';
                errorMsg.style.color = '#dc3545';
                errorMsg.style.fontSize = '12px';
                input.parentElement.appendChild(errorMsg);
            }
        } else {
            input.classList.remove('error');
            const errorMsg = input.parentElement.querySelector('.error-text');
            if (errorMsg) {
                errorMsg.remove();
            }
        }
    });
    
    return isValid;
}

// Add form validation on submit
document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(form)) {
                e.preventDefault();
            }
        });
    });
});

// Smooth scroll for anchor links
document.addEventListener('click', function(e) {
    if (e.target.tagName === 'A' && e.target.getAttribute('href').startsWith('#')) {
        e.preventDefault();
        const target = document.querySelector(e.target.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    }
});

// Handle offline status
window.addEventListener('online', function() {
    console.log('Application is online');
});

window.addEventListener('offline', function() {
    console.log('Application is offline');
    alert('You appear to be offline. Some features may not work.');
});

// Export Utils for use in other scripts
window.Utils = Utils;

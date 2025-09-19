// Helper utilities for Harmoniz Web App

// Toast notification system
class ToastManager {
    constructor() {
        this.container = document.getElementById('toast-container');
    }

    show(message, type = 'info', duration = 5000) {
        const toastId = 'toast-' + Date.now();
        const iconMap = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-triangle',
            warning: 'fas fa-exclamation-circle',
            info: 'fas fa-info-circle'
        };

        const toastHTML = `
            <div class="toast" id="${toastId}" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="toast-header">
                    <i class="${iconMap[type]} me-2 text-${type}"></i>
                    <strong class="me-auto">Harmoniz</strong>
                    <small class="text-muted">刚刚</small>
                    <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
                </div>
                <div class="toast-body">
                    ${message}
                </div>
            </div>
        `;

        this.container.insertAdjacentHTML('beforeend', toastHTML);
        
        const toastElement = document.getElementById(toastId);
        const toast = new bootstrap.Toast(toastElement);
        toast.show();

        // Auto remove after duration
        setTimeout(() => {
            toastElement.remove();
        }, duration + 1000);
    }

    success(message) {
        this.show(message, 'success');
    }

    error(message) {
        this.show(message, 'error');
    }

    warning(message) {
        this.show(message, 'warning');
    }

    info(message) {
        this.show(message, 'info');
    }
}

// Create global toast manager
const toast = new ToastManager();

// Form validation utilities
const FormValidator = {
    email(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    },

    password(password) {
        return password.length >= 6;
    },

    required(value) {
        return value && value.trim().length > 0;
    },

    validateForm(formElement, rules) {
        let isValid = true;
        const errors = {};

        Object.keys(rules).forEach(fieldName => {
            const field = formElement.querySelector(`#${fieldName}`);
            const value = field?.value || '';
            const rule = rules[fieldName];

            if (rule.required && !this.required(value)) {
                errors[fieldName] = rule.required;
                isValid = false;
            } else if (rule.email && !this.email(value)) {
                errors[fieldName] = rule.email;
                isValid = false;
            } else if (rule.password && !this.password(value)) {
                errors[fieldName] = rule.password;
                isValid = false;
            } else if (rule.custom && !rule.custom(value)) {
                errors[fieldName] = rule.customMessage;
                isValid = false;
            }

            // Update field visual state
            if (errors[fieldName]) {
                field?.classList.add('is-invalid');
                field?.classList.remove('is-valid');
                
                let feedback = field?.parentElement.querySelector('.invalid-feedback');
                if (!feedback) {
                    feedback = document.createElement('div');
                    feedback.className = 'invalid-feedback';
                    field?.parentElement.appendChild(feedback);
                }
                feedback.textContent = errors[fieldName];
            } else if (value) {
                field?.classList.add('is-valid');
                field?.classList.remove('is-invalid');
                field?.parentElement.querySelector('.invalid-feedback')?.remove();
            }
        });

        return { isValid, errors };
    }
};

// Loading state management
const LoadingManager = {
    show(element, text = '加载中...') {
        if (element) {
            element.innerHTML = `
                <div class="loading">
                    <i class="fas fa-spinner fa-spin"></i>
                    ${text}
                </div>
            `;
        }
    },

    showButton(button, text = '处理中...') {
        if (button) {
            const spinner = button.querySelector('.spinner-border');
            const originalText = button.textContent;
            
            if (spinner) {
                spinner.style.display = 'inline-block';
            }
            
            button.disabled = true;
            button.setAttribute('data-original-text', originalText);
            
            // Replace text but keep icons
            const textNode = Array.from(button.childNodes)
                .find(node => node.nodeType === Node.TEXT_NODE);
            if (textNode) {
                textNode.textContent = text;
            }
        }
    },

    hideButton(button) {
        if (button) {
            const spinner = button.querySelector('.spinner-border');
            const originalText = button.getAttribute('data-original-text');
            
            if (spinner) {
                spinner.style.display = 'none';
            }
            
            button.disabled = false;
            
            if (originalText) {
                const textNode = Array.from(button.childNodes)
                    .find(node => node.nodeType === Node.TEXT_NODE);
                if (textNode) {
                    textNode.textContent = originalText;
                }
                button.removeAttribute('data-original-text');
            }
        }
    }
};

// Date utilities
const DateUtils = {
    formatDate(date, locale = 'zh-CN') {
        if (typeof date === 'string') {
            date = new Date(date);
        }
        return date.toLocaleDateString(locale);
    },

    formatDateTime(date, locale = 'zh-CN') {
        if (typeof date === 'string') {
            date = new Date(date);
        }
        return date.toLocaleString(locale);
    },

    daysAgo(date) {
        if (typeof date === 'string') {
            date = new Date(date);
        }
        const now = new Date();
        const diffTime = Math.abs(now - date);
        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
        
        if (diffDays === 0) return '今天';
        if (diffDays === 1) return '昨天';
        if (diffDays < 7) return `${diffDays}天前`;
        if (diffDays < 30) return `${Math.floor(diffDays / 7)}周前`;
        return `${Math.floor(diffDays / 30)}个月前`;
    },

    isOverdue(date) {
        if (typeof date === 'string') {
            date = new Date(date);
        }
        return date < new Date();
    }
};

// Number utilities
const NumberUtils = {
    formatPercentage(value, decimals = 0) {
        return `${value.toFixed(decimals)}%`;
    },

    formatProgress(current, target) {
        return Math.min(100, Math.round((current / target) * 100));
    },

    clamp(value, min, max) {
        return Math.min(Math.max(value, min), max);
    }
};

// Color utilities for PERMA categories
const ColorUtils = {
    permaColors: {
        'positive-emotion': '#ff6b6b',
        'engagement': '#4ecdc4', 
        'relationships': '#ffe66d',
        'meaning': '#1a535c',
        'accomplishment': '#ff9f1c'
    },

    getPermaColor(category) {
        return this.permaColors[category] || '#6b7280';
    },

    hexToRgba(hex, alpha = 1) {
        const r = parseInt(hex.slice(1, 3), 16);
        const g = parseInt(hex.slice(3, 5), 16);
        const b = parseInt(hex.slice(5, 7), 16);
        return `rgba(${r}, ${g}, ${b}, ${alpha})`;
    }
};

// Local storage utilities
const StorageUtils = {
    set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (error) {
            console.error('Failed to save to localStorage:', error);
        }
    },

    get(key, defaultValue = null) {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (error) {
            console.error('Failed to read from localStorage:', error);
            return defaultValue;
        }
    },

    remove(key) {
        try {
            localStorage.removeItem(key);
        } catch (error) {
            console.error('Failed to remove from localStorage:', error);
        }
    },

    clear() {
        try {
            localStorage.clear();
        } catch (error) {
            console.error('Failed to clear localStorage:', error);
        }
    }
};

// Animation utilities
const AnimationUtils = {
    fadeIn(element, duration = 300) {
        element.style.opacity = '0';
        element.style.display = 'block';
        
        let start = performance.now();
        
        function animate(time) {
            let progress = (time - start) / duration;
            progress = Math.min(progress, 1);
            
            element.style.opacity = progress;
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        }
        
        requestAnimationFrame(animate);
    },

    slideIn(element, direction = 'left', duration = 300) {
        const directions = {
            left: 'translateX(-100%)',
            right: 'translateX(100%)',
            up: 'translateY(-100%)',
            down: 'translateY(100%)'
        };

        element.style.transform = directions[direction] || directions.left;
        element.style.transition = `transform ${duration}ms ease-out`;
        element.style.display = 'block';

        requestAnimationFrame(() => {
            element.style.transform = 'translate(0, 0)';
        });

        setTimeout(() => {
            element.style.transition = '';
        }, duration);
    }
};

// Debounce utility
function debounce(func, wait, immediate) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            timeout = null;
            if (!immediate) func.apply(this, args);
        };
        const callNow = immediate && !timeout;
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
        if (callNow) func.apply(this, args);
    };
}

// Throttle utility
function throttle(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}
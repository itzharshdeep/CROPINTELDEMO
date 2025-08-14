// Farm Knowledge Hub - Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    console.log('Farm Knowledge Hub initialized');
    
    // Initialize tooltips if Bootstrap is available
    if (typeof bootstrap !== 'undefined') {
        var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
    
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert && !alert.classList.contains('show')) {
                alert.style.transition = 'opacity 0.5s ease';
                alert.style.opacity = '0';
                setTimeout(() => {
                    if (alert.parentNode) {
                        alert.parentNode.removeChild(alert);
                    }
                }, 500);
            }
        }, 5000);
    });
    
    // Form validation enhancements
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            const submitButton = form.querySelector('button[type="submit"]');
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
                
                // Re-enable button after 10 seconds as fallback
                setTimeout(() => {
                    submitButton.disabled = false;
                    submitButton.innerHTML = submitButton.getAttribute('data-original-text') || 'Submit';
                }, 10000);
            }
        });
        
        // Store original button text
        const submitButton = form.querySelector('button[type="submit"]');
        if (submitButton && !submitButton.getAttribute('data-original-text')) {
            submitButton.setAttribute('data-original-text', submitButton.innerHTML);
        }
    });
    
    // Search functionality enhancement
    const searchInputs = document.querySelectorAll('input[name="search"], input[name="location"]');
    searchInputs.forEach(input => {
        // Add search on enter key
        input.addEventListener('keypress', function(event) {
            if (event.key === 'Enter') {
                event.preventDefault();
                const form = input.closest('form');
                if (form) {
                    form.submit();
                }
            }
        });
        
        // Add clear button functionality
        const clearButton = input.parentNode.querySelector('.btn-clear');
        if (clearButton) {
            clearButton.addEventListener('click', function() {
                input.value = '';
                input.focus();
            });
        }
    });
    
    // Weather widget enhancements
    const weatherCards = document.querySelectorAll('.weather-details');
    weatherCards.forEach(card => {
        // Add click to refresh functionality
        card.addEventListener('click', function() {
            const location = document.querySelector('input[name="location"]');
            if (location && location.value) {
                window.location.href = `/weather?location=${encodeURIComponent(location.value)}`;
            }
        });
    });
    
    // Crop filter functionality
    const cropFilters = document.querySelectorAll('select[name="crop"]');
    cropFilters.forEach(select => {
        select.addEventListener('change', function() {
            const form = select.closest('form');
            if (form && select.value) {
                form.submit();
            }
        });
    });
    
    // Modal enhancements
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        modal.addEventListener('show.bs.modal', function() {
            // Add fade-in animation
            this.style.opacity = '0';
            setTimeout(() => {
                this.style.opacity = '1';
                this.style.transition = 'opacity 0.3s ease';
            }, 10);
        });
        
        modal.addEventListener('hidden.bs.modal', function() {
            // Clean up any dynamic content
            const dynamicContent = modal.querySelectorAll('.dynamic-content');
            dynamicContent.forEach(content => {
                content.innerHTML = '';
            });
        });
    });
    
    // Prediction form enhancements
    const predictionForm = document.querySelector('form[action*="prediction"]');
    if (predictionForm) {
        const cropSelect = predictionForm.querySelector('select[name="crop_type"]');
        const seasonSelect = predictionForm.querySelector('select[name="season"]');
        
        if (cropSelect && seasonSelect) {
            // Auto-suggest season based on current date
            const currentMonth = new Date().getMonth();
            let suggestedSeason = 'spring';
            
            if (currentMonth >= 2 && currentMonth <= 4) suggestedSeason = 'spring';
            else if (currentMonth >= 5 && currentMonth <= 7) suggestedSeason = 'summer';
            else if (currentMonth >= 8 && currentMonth <= 10) suggestedSeason = 'fall';
            else suggestedSeason = 'winter';
            
            // Set suggested season if no selection made
            if (!seasonSelect.value) {
                const seasonOption = seasonSelect.querySelector(`option[value="${suggestedSeason}"]`);
                if (seasonOption) {
                    seasonOption.selected = true;
                }
            }
        }
    }
    
    // Table sorting functionality
    const sortableTables = document.querySelectorAll('table.table-hover');
    sortableTables.forEach(table => {
        const headers = table.querySelectorAll('th');
        headers.forEach((header, index) => {
            if (!header.classList.contains('no-sort')) {
                header.style.cursor = 'pointer';
                header.addEventListener('click', function() {
                    sortTable(table, index);
                });
            }
        });
    });
    
    // Smooth scroll to sections
    const smoothScrollLinks = document.querySelectorAll('a[href^="#"]');
    smoothScrollLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Initialize seasonal animations
    initSeasonalAnimations();
    
    // Initialize progressive web app features
    initPWAFeatures();
});

// Table sorting function
function sortTable(table, columnIndex) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.rows);
    const isNumeric = !isNaN(parseFloat(rows[0].cells[columnIndex].textContent));
    
    rows.sort((a, b) => {
        const aValue = a.cells[columnIndex].textContent.trim();
        const bValue = b.cells[columnIndex].textContent.trim();
        
        if (isNumeric) {
            return parseFloat(aValue) - parseFloat(bValue);
        } else {
            return aValue.localeCompare(bValue);
        }
    });
    
    // Clear tbody and append sorted rows
    tbody.innerHTML = '';
    rows.forEach(row => tbody.appendChild(row));
}

// Seasonal animations
function initSeasonalAnimations() {
    const seasonCards = document.querySelectorAll('.season-card');
    const currentMonth = new Date().getMonth();
    let currentSeason = 'spring';
    
    if (currentMonth >= 2 && currentMonth <= 4) currentSeason = 'spring';
    else if (currentMonth >= 5 && currentMonth <= 7) currentSeason = 'summer';
    else if (currentMonth >= 8 && currentMonth <= 10) currentSeason = 'fall';
    else currentSeason = 'winter';
    
    seasonCards.forEach(card => {
        const cardSeason = card.querySelector('h5').textContent.toLowerCase();
        if (cardSeason === currentSeason) {
            card.style.border = '2px solid var(--bs-primary)';
            card.style.backgroundColor = 'rgba(var(--bs-primary-rgb), 0.1)';
        }
    });
}

// Progressive Web App features
function initPWAFeatures() {
    // Check if service worker is supported
    if ('serviceWorker' in navigator) {
        console.log('Service Worker supported but not implemented');
    }
    
    // Add to home screen prompt
    let deferredPrompt;
    window.addEventListener('beforeinstallprompt', (e) => {
        deferredPrompt = e;
        console.log('PWA install prompt available');
    });
    
    // Handle network status
    function updateNetworkStatus() {
        const networkStatus = navigator.onLine ? 'online' : 'offline';
        document.body.setAttribute('data-network-status', networkStatus);
        
        if (!navigator.onLine) {
            showNetworkAlert('You are offline. Some features may not be available.');
        }
    }
    
    window.addEventListener('online', updateNetworkStatus);
    window.addEventListener('offline', updateNetworkStatus);
    updateNetworkStatus();
}

// Show network alert
function showNetworkAlert(message) {
    const existingAlert = document.querySelector('.network-alert');
    if (existingAlert) {
        existingAlert.remove();
    }
    
    const alert = document.createElement('div');
    alert.className = 'alert alert-warning alert-dismissible fade show network-alert position-fixed';
    alert.style.top = '10px';
    alert.style.right = '10px';
    alert.style.zIndex = '9999';
    alert.style.minWidth = '300px';
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alert);
    
    setTimeout(() => {
        if (alert && alert.parentNode) {
            alert.parentNode.removeChild(alert);
        }
    }, 5000);
}

// Utility functions
function formatNumber(num) {
    return new Intl.NumberFormat().format(num);
}

function formatDate(date) {
    return new Intl.DateTimeFormat('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(new Date(date));
}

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

// Export functions for use in other scripts
window.FarmKnowledgeHub = {
    formatNumber,
    formatDate,
    debounce,
    showNetworkAlert
};

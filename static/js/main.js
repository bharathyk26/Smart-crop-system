// Smart Crop System - Main JavaScript

// Mobile nav toggle
function toggleNav() {
    const links = document.getElementById('navLinks');
    if (links) links.classList.toggle('open');
}

// Auto-dismiss flash messages after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    setTimeout(() => {
        document.querySelectorAll('.flash').forEach(f => {
            f.style.opacity = '0';
            f.style.transition = 'opacity 0.5s';
            setTimeout(() => f.remove(), 500);
        });
    }, 5000);

    // Animate confidence bars
    document.querySelectorAll('.confidence-fill, .confidence-fill-full').forEach(bar => {
        const width = bar.style.width;
        bar.style.width = '0';
        setTimeout(() => { bar.style.width = width; }, 300);
    });

    // Smooth number counting animation
    document.querySelectorAll('.metric-value').forEach(el => {
        const text = el.textContent;
        const num = parseFloat(text.replace(/[^0-9.]/g, ''));
        if (!isNaN(num) && num > 0) {
            animateCount(el, 0, num, text);
        }
    });
});

function animateCount(el, start, end, originalText) {
    const duration = 800;
    const step = (end - start) / (duration / 16);
    let current = start;
    const prefix = originalText.match(/^[^0-9]*/)?.[0] || '';
    const suffix = originalText.match(/[^0-9.]*$/)?.[0] || '';
    const decimals = (originalText.match(/\.(\d+)/) || [,''])[1].length;

    const timer = setInterval(() => {
        current += step;
        if (current >= end) {
            current = end;
            clearInterval(timer);
        }
        el.textContent = prefix + current.toFixed(decimals) + suffix;
    }, 16);
}

// Real-time API: fetch weather
async function fetchWeather(city) {
    try {
        const res = await fetch(`/api/weather?city=${encodeURIComponent(city)}`);
        const data = await res.json();
        return data;
    } catch (e) {
        console.error('Weather fetch error:', e);
        return null;
    }
}

// Image drop zone enhancement
document.addEventListener('DOMContentLoaded', function() {
    const uploadArea = document.getElementById('uploadArea');
    if (!uploadArea) return;
    
    ['dragenter', 'dragover'].forEach(event => {
        uploadArea.addEventListener(event, (e) => {
            e.preventDefault();
            uploadArea.style.background = '#d1fae5';
            uploadArea.style.borderColor = '#059669';
        });
    });

    ['dragleave', 'drop'].forEach(event => {
        uploadArea.addEventListener(event, () => {
            uploadArea.style.background = '';
            uploadArea.style.borderColor = '';
        });
    });
});

// Form validation helper
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return true;
    const required = form.querySelectorAll('[required]');
    let valid = true;
    required.forEach(field => {
        if (!field.value.trim()) {
            field.style.borderColor = '#e63946';
            valid = false;
        } else {
            field.style.borderColor = '';
        }
    });
    return valid;
}

// Tooltip helper
function showTooltip(element, message) {
    const tip = document.createElement('div');
    tip.className = 'tooltip';
    tip.textContent = message;
    tip.style.cssText = `
        position: absolute;
        background: #1a1a2e;
        color: white;
        padding: 0.4rem 0.8rem;
        border-radius: 6px;
        font-size: 0.8rem;
        z-index: 1000;
        white-space: nowrap;
    `;
    document.body.appendChild(tip);
    const rect = element.getBoundingClientRect();
    tip.style.top = (rect.bottom + window.scrollY + 5) + 'px';
    tip.style.left = (rect.left + window.scrollX) + 'px';
    setTimeout(() => tip.remove(), 2000);
}

// Print result
function printResult() {
    window.print();
}

// Copy to clipboard
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showTooltip(document.activeElement, '✅ Copied!');
    }).catch(() => {
        const ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
    });
}

// Quick API translate
async function quickTranslate(text) {
    try {
        const res = await fetch('/api/translate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });
        const data = await res.json();
        return data.translated || text;
    } catch (e) {
        return text;
    }
}

console.log('🌾 Smart Crop System loaded!');

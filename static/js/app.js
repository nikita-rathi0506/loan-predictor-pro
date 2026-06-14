/**
 * LoanIQ — app.js
 * Handles: navigation, currency formatting, form validation,
 * real-time loan preview, credit score bar, toast notifications,
 * loading spinners, and general interactivity.
 */

'use strict';

/* ============================================================
   TOAST NOTIFICATIONS
   ============================================================ */
function showToast(message, type = 'info', duration = 3500) {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const icons = {
    success: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><polyline points="20 6 9 17 4 12"/></svg>',
    warning: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    error:   '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>',
    info:    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
  };

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `${icons[type] || icons.info}<span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.classList.add('fade-out');
    toast.addEventListener('animationend', () => toast.remove(), { once: true });
  }, duration);
}

/* ============================================================
   NAVBAR: Mobile toggle & user dropdown
   ============================================================ */
function initNavbar() {
  // Mobile toggle
  const toggle = document.getElementById('nav-toggle');
  const nav = document.getElementById('navbar-nav');
  const openIcon = document.getElementById('toggle-open');
  const closeIcon = document.getElementById('toggle-close');

  toggle?.addEventListener('click', () => {
    const isOpen = nav.classList.toggle('open');
    toggle.setAttribute('aria-expanded', isOpen);
    openIcon?.classList.toggle('hidden', isOpen);
    closeIcon?.classList.toggle('hidden', !isOpen);
  });

  // User dropdown (click-based for accessibility)
  const chip = document.getElementById('user-chip');
  chip?.addEventListener('click', (e) => {
    e.stopPropagation();
    chip.classList.toggle('open');
    chip.setAttribute('aria-expanded', chip.classList.contains('open'));
  });

  chip?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      chip.classList.toggle('open');
    }
    if (e.key === 'Escape') chip.classList.remove('open');
  });

  document.addEventListener('click', (e) => {
    if (!chip?.contains(e.target)) chip?.classList.remove('open');
    if (!nav?.contains(e.target) && !toggle?.contains(e.target)) {
      nav?.classList.remove('open');
      openIcon?.classList.remove('hidden');
      closeIcon?.classList.add('hidden');
    }
  });
}

/* ============================================================
   CURRENCY FORMATTING
   ============================================================ */
function formatIndianCurrency(num) {
  if (!num && num !== 0) return '';
  const n = Math.round(Number(num));
  if (isNaN(n)) return '';
  let s = n.toString();
  if (s.length <= 3) return '₹' + s;
  const last3 = s.slice(-3);
  const rest = s.slice(0, -3);
  const formatted = rest.replace(/\B(?=(\d{2})+(?!\d))/g, ',') + ',' + last3;
  return '₹' + formatted;
}

function parseRawNumber(str) {
  return parseFloat(str.replace(/[₹,\s]/g, '')) || 0;
}

function initCurrencyInputs() {
  document.querySelectorAll('.currency-input').forEach(input => {
    const raw = parseRawNumber(input.value);
    if (raw > 0) input.value = formatIndianCurrency(raw);

    input.addEventListener('focus', function () {
      const raw = parseRawNumber(this.value);
      this.value = raw > 0 ? raw : '';
    });

    input.addEventListener('input', function () {
      const digits = this.value.replace(/[^\d]/g, '');
      this.value = digits;
      const rawName = this.dataset.rawName;
      if (rawName) {
        const hidden = document.getElementById(rawName);
        if (hidden) hidden.value = digits;
      }
      updateLoanPreview();
    });

    input.addEventListener('blur', function () {
      const raw = parseRawNumber(this.value);
      if (raw > 0) {
        this.value = formatIndianCurrency(raw);
        const rawName = this.dataset.rawName;
        if (rawName) {
          const hidden = document.getElementById(rawName);
          if (hidden) hidden.value = raw;
        }
      } else {
        this.value = '';
      }
    });
  });
}

/* ============================================================
   REAL-TIME LOAN PREVIEW
   ============================================================ */
function updateLoanPreview() {
  const previewEl = document.getElementById('preview-amount');
  if (!previewEl) return;

  const incomeInput = document.getElementById('annual_income');
  const creditInput = document.getElementById('credit_score');
  const termInput = document.getElementById('loan_term');
  const debtInput = document.getElementById('existing_debt');

  const income = parseRawNumber(incomeInput?.value || '0');
  const credit = parseFloat(creditInput?.value || '0');
  const term = parseFloat(termInput?.value || '60');
  const debt = parseRawNumber(debtInput?.value || '0');

  if (!income || income <= 0) {
    previewEl.textContent = '₹ —';
    return;
  }

  let multiplier = 3;
  if (credit >= 750) multiplier += 1.5;
  else if (credit >= 670) multiplier += 0.8;
  else if (credit >= 580) multiplier += 0.2;
  else if (credit > 0) multiplier -= 0.5;

  if (term >= 120) multiplier += 0.5;
  if (term >= 240) multiplier += 0.5;

  const monthlyIncome = income / 12;
  const debtRatio = debt / (monthlyIncome || 1);
  if (debtRatio > 0.3) multiplier -= 0.5;
  if (debtRatio > 0.5) multiplier -= 0.5;

  const predicted = Math.max(income * multiplier * 0.8, 0);
  previewEl.textContent = formatIndianCurrency(Math.round(predicted));
}

/* ============================================================
   CREDIT SCORE BAR
   ============================================================ */
function initCreditScoreBar() {
  const creditInput = document.getElementById('credit_score');
  const bar = document.getElementById('credit-bar');
  if (!creditInput || !bar) return;

  function updateBar(val) {
    const score = parseInt(val);
    if (!score || score < 300) { bar.style.width = '0%'; return; }
    const pct = Math.min(((score - 300) / 600) * 100, 100);
    bar.style.width = pct + '%';
    if (score >= 750) {
      bar.style.background = 'var(--success)';
    } else if (score >= 670) {
      bar.style.background = 'var(--teal)';
    } else if (score >= 580) {
      bar.style.background = 'var(--gold)';
    } else {
      bar.style.background = 'var(--danger)';
    }
  }

  updateBar(creditInput.value);
  creditInput.addEventListener('input', function () {
    updateBar(this.value);
    updateLoanPreview();
  });
}

/* ============================================================
   LOAN TERM SLIDER ↔ INPUT SYNC
   ============================================================ */
function initLoanTermSlider() {
  const termInput = document.getElementById('loan_term');
  const slider = document.getElementById('loan_term_slider');
  if (!termInput || !slider) return;

  slider.addEventListener('input', function () {
    termInput.value = this.value;
    updateLoanPreview();
  });

  termInput.addEventListener('input', function () {
    const v = Math.min(Math.max(parseInt(this.value) || 12, 12), 360);
    slider.value = v;
    updateLoanPreview();
  });
}

/* ============================================================
   FORM VALIDATION
   ============================================================ */
function validateField(field) {
  const parent = field.closest('.form-group') || field.parentElement;
  let valid = true;

  if (field.required && !field.value.trim()) {
    valid = false;
  } else if (field.type === 'number') {
    const val = parseFloat(field.value);
    if (field.min && val < parseFloat(field.min)) valid = false;
    if (field.max && val > parseFloat(field.max)) valid = false;
  } else if (field.type === 'email' && field.value) {
    valid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(field.value);
  } else if (field.minLength && field.value.length < field.minLength) {
    valid = false;
  }

  if (!valid) {
    field.classList.add('error');
  } else {
    field.classList.remove('error');
  }
  return valid;
}

function initFormValidation(formId, onSubmitStart) {
  const form = document.getElementById(formId);
  if (!form) return;

  form.querySelectorAll('input, select').forEach(field => {
    field.addEventListener('blur', () => validateField(field));
    field.addEventListener('input', () => {
      if (field.classList.contains('error')) validateField(field);
    });
  });

  form.addEventListener('submit', function (e) {
    let allValid = true;
    form.querySelectorAll('input[required], select[required]').forEach(field => {
      if (!validateField(field)) allValid = false;
    });

    if (!allValid) {
      e.preventDefault();
      const firstError = form.querySelector('.form-control.error');
      firstError?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      showToast('Please fix the highlighted fields before submitting.', 'warning');
      return;
    }

    if (onSubmitStart) onSubmitStart();
  });
}

/* ============================================================
   LOADING STATE ON SUBMIT
   ============================================================ */
function initSubmitLoading() {
  const btn = document.getElementById('submit-btn');
  const icon = document.getElementById('submit-icon');
  const text = document.getElementById('submit-text');
  if (!btn) return;

  const form = document.getElementById('predict-form');
  form?.addEventListener('submit', function () {
    btn.disabled = true;
    if (icon) icon.outerHTML = '<div class="spinner"></div>';
    if (text) text.textContent = 'Analysing…';
  });
}

/* ============================================================
   LOGIN / REGISTER SUBMIT LOADING
   ============================================================ */
function initAuthLoading() {
  ['login-form', 'register-form'].forEach(formId => {
    const form = document.getElementById(formId);
    if (!form) return;
    const btn = form.querySelector('button[type="submit"]');
    const textSpan = btn?.querySelector('span');
    form.addEventListener('submit', function (e) {
      if (!form.checkValidity()) return;
      if (btn) btn.disabled = true;
      if (textSpan) {
        const label = formId === 'login-form' ? 'Signing in…' : 'Creating account…';
        btn.innerHTML = `<div class="spinner"></div><span>${label}</span>`;
        btn.style.display = 'flex';
        btn.style.alignItems = 'center';
        btn.style.gap = '8px';
        btn.style.justifyContent = 'center';
      }
    });
  });
}

/* ============================================================
   RESET PREVIEW
   ============================================================ */
function resetPreview() {
  const preview = document.getElementById('preview-amount');
  if (preview) preview.textContent = '₹ —';
  const bar = document.getElementById('credit-bar');
  if (bar) { bar.style.width = '0%'; }
}

/* ============================================================
   PAGE FADE IN
   ============================================================ */
function initPageFade() {
  document.body.style.opacity = '0';
  document.body.style.transition = 'opacity 0.25s ease';
  requestAnimationFrame(() => {
    document.body.style.opacity = '1';
  });
}

/* ============================================================
   COPY TO CLIPBOARD UTILITY
   ============================================================ */
function copyToClipboard(text, label = 'Copied') {
  navigator.clipboard?.writeText(text).then(() => {
    showToast(`${label} copied to clipboard!`, 'success');
  }).catch(() => {
    showToast('Could not copy — please copy manually.', 'warning');
  });
}

/* ============================================================
   AUTO-DISMISS FLASH MESSAGES
   ============================================================ */
function initFlashMessages() {
  document.querySelectorAll('.flash').forEach((flash, i) => {
    setTimeout(() => {
      flash.style.transition = 'opacity 0.4s ease, max-height 0.4s ease';
      flash.style.opacity = '0';
      flash.style.maxHeight = '0';
      flash.style.overflow = 'hidden';
      flash.style.padding = '0';
      flash.style.margin = '0';
      setTimeout(() => flash.remove(), 420);
    }, 4000 + i * 500);
  });
}

/* ============================================================
   INIT — run on DOMContentLoaded
   ============================================================ */
document.addEventListener('DOMContentLoaded', () => {
  initNavbar();
  initCurrencyInputs();
  initCreditScoreBar();
  initLoanTermSlider();
  initFlashMessages();
  initAuthLoading();
  initPageFade();

  if (document.getElementById('predict-form')) {
    initFormValidation('predict-form');
    initSubmitLoading();
    updateLoanPreview();

    ['age', 'credit_score', 'loan_term', 'dependents', 'work_experience'].forEach(id => {
      document.getElementById(id)?.addEventListener('input', updateLoanPreview);
    });
  }

  initFormValidation('login-form');
  initFormValidation('register-form');
});
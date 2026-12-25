/* ═══════════════════════════════════════════════
   script.js — Landing Page + Auth Logic
   ═══════════════════════════════════════════════ */

const API = '/api';

/* ── Navbar scroll effect ── */
window.addEventListener('scroll', () => {
  document.getElementById('navbar')?.classList.toggle('scrolled', window.scrollY > 20);
});

/* ── Mobile menu ── */
function toggleMenu() {
  document.getElementById('navLinks')?.classList.toggle('open');
}

/* ── Tab switching ── */
function switchTab(tab) {
  const loginForm  = document.getElementById('loginForm');
  const signupForm = document.getElementById('signupForm');
  const loginTab   = document.getElementById('loginTab');
  const signupTab  = document.getElementById('signupTab');
  if (tab === 'login') {
    loginForm.classList.remove('hidden');
    signupForm.classList.add('hidden');
    loginTab.classList.add('active');
    signupTab.classList.remove('active');
    loginTab.setAttribute('aria-selected', 'true');
    signupTab.setAttribute('aria-selected', 'false');
    loginTab.setAttribute('tabindex', '0');
    signupTab.setAttribute('tabindex', '-1');
  } else {
    signupForm.classList.remove('hidden');
    loginForm.classList.add('hidden');
    signupTab.classList.add('active');
    loginTab.classList.remove('active');
    signupTab.setAttribute('aria-selected', 'true');
    loginTab.setAttribute('aria-selected', 'false');
    signupTab.setAttribute('tabindex', '0');
    loginTab.setAttribute('tabindex', '-1');
  }
}

document.querySelectorAll('[role="tab"]').forEach(tab => {
  tab.addEventListener('keydown', event => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    const nextTab = tab.id === 'loginTab' ? 'signupTab' : 'loginTab';
    const next = document.getElementById(nextTab);
    switchTab(nextTab === 'loginTab' ? 'login' : 'signup');
    next?.focus();
  });
});

/* ── Toggle password visibility ── */
function togglePw(id, btn) {
  const el = document.getElementById(id);
  if (!el) return;
  el.type = el.type === 'password' ? 'text' : 'password';
  btn.setAttribute('aria-label', el.type === 'password' ? 'Show password' : 'Hide password');
  const icon = btn.querySelector('i');
  if (icon) icon.className = el.type === 'password' ? 'fas fa-eye' : 'fas fa-eye-slash';
}

/* ── Show auth message ── */
function showAuthMsg(id, msg, type) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = msg;
  el.className = `auth-message ${type}`;
  el.classList.remove('hidden');
}

/* ── Set button loading state ── */
function setBtnLoading(btnId, loading) {
  const btn = document.getElementById(btnId);
  if (!btn) return;
  const text   = btn.querySelector('.btn-text');
  const loader = btn.querySelector('.btn-loader');
  if (loading) {
    text?.classList.add('hidden');
    loader?.classList.remove('hidden');
    btn.disabled = true;
  } else {
    text?.classList.remove('hidden');
    loader?.classList.add('hidden');
    btn.disabled = false;
  }
}

/* ── LOGIN ── */
async function handleLogin(e) {
  e.preventDefault();
  const email    = document.getElementById('loginEmail').value.trim();
  const password = document.getElementById('loginPassword').value;
  if (!email || !password) return showAuthMsg('loginMsg', 'Please fill in all fields.', 'error');

  setBtnLoading('loginBtn', true);
  try {
    const res  = await fetch(`${API}/auth/login`, {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    const data = await res.json();
    if (res.ok) {
      localStorage.removeItem('token');
      showAuthMsg('loginMsg', '✓ Login successful! Redirecting...', 'success');
      setTimeout(() => window.location.href = '/dashboard', 1000);
    } else {
      showAuthMsg('loginMsg', data.message || 'Login failed.', 'error');
      setBtnLoading('loginBtn', false);
    }
  } catch {
    showAuthMsg('loginMsg', 'Cannot connect to server. Make sure backend is running.', 'error');
    setBtnLoading('loginBtn', false);
  }
}

/* ── SIGNUP ── */
async function handleSignup(e) {
  e.preventDefault();
  const name     = document.getElementById('signupName').value.trim();
  const email    = document.getElementById('signupEmail').value.trim();
  const password = document.getElementById('signupPassword').value;
  const confirm  = document.getElementById('signupConfirm').value;

  if (!name || !email || !password || !confirm)
    return showAuthMsg('signupMsg', 'Please fill in all fields.', 'error');
  if (password !== confirm)
    return showAuthMsg('signupMsg', 'Passwords do not match.', 'error');
  if (password.length < 12)
    return showAuthMsg('signupMsg', 'Password must be at least 12 characters.', 'error');
  if (new TextEncoder().encode(password).length > 72)
    return showAuthMsg('signupMsg', 'Password must be no more than 72 UTF-8 bytes.', 'error');

  setBtnLoading('signupBtn', true);
  try {
    const res  = await fetch(`${API}/auth/signup`, {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, password })
    });
    const data = await res.json();
    if (res.ok) {
      showAuthMsg('signupMsg', '✓ Account created! Switching to login...', 'success');
      setTimeout(() => switchTab('login'), 1500);
    } else {
      showAuthMsg('signupMsg', data.message || 'Signup failed.', 'error');
    }
  } catch {
    showAuthMsg('signupMsg', 'Cannot connect to server. Make sure backend is running.', 'error');
  }
  setBtnLoading('signupBtn', false);
}

/* ── Password strength indicator ── */
document.addEventListener('DOMContentLoaded', () => {
  const pw  = document.getElementById('signupPassword');
  const bar = document.getElementById('pwStrength');
  if (pw && bar) {
    pw.addEventListener('input', () => {
      const v = pw.value;
      let s = 0;
      if (v.length >= 12) s++;
      if (/[A-Z]/.test(v)) s++;
      if (/[0-9]/.test(v)) s++;
      if (/[^A-Za-z0-9]/.test(v)) s++;
      const colors = ['', '#f87171','#facc15','#4ade80','var(--primary)'];
      const widths = ['0%','25%','50%','75%','100%'];
      bar.style.background = colors[s] || '';
      bar.style.width = widths[s];
    });
  }

  /* Auto-switch to signup tab from #signup hash */
  if (window.location.hash === '#signup') switchTab('signup');

  /* Redirect logic */
  const path   = window.location.pathname;
  localStorage.removeItem('token');
  if (path === '/login' || path === '/') {
    fetch('/api/auth/profile', { credentials: 'same-origin' })
      .then(response => {
        if (response.ok) window.location.replace('/dashboard');
      })
      .catch(error => console.error('Unable to verify the existing session.', error));
  }
});

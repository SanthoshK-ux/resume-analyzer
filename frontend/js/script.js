/* ═══════════════════════════════════════════════
   script.js — Landing Page + Auth + OTP Logic
   ═══════════════════════════════════════════════ */

const API = '/api';

// Store pending email for OTP step
let _pendingEmail = '';
let _otpTimer     = null;
let _resendTimer  = null;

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
  if (!loginForm) return;
  if (tab === 'login') {
    loginForm.classList.remove('hidden');
    signupForm.classList.add('hidden');
    loginTab.classList.add('active');
    signupTab.classList.remove('active');
  } else {
    signupForm.classList.remove('hidden');
    loginForm.classList.add('hidden');
    signupTab.classList.add('active');
    loginTab.classList.remove('active');
  }
}

/* ── Toggle password visibility ── */
function togglePw(id, btn) {
  const el = document.getElementById(id);
  if (!el) return;
  el.type = el.type === 'password' ? 'text' : 'password';
  btn.querySelector('i').className = el.type === 'password' ? 'fas fa-eye' : 'fas fa-eye-slash';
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

/* ════════════════════════════════════════════
   LOGIN
   ════════════════════════════════════════════ */
async function handleLogin(e) {
  e.preventDefault();
  const email    = document.getElementById('loginEmail').value.trim();
  const password = document.getElementById('loginPassword').value;
  if (!email || !password) return showAuthMsg('loginMsg', 'Please fill in all fields.', 'error');

  setBtnLoading('loginBtn', true);
  try {
    const res  = await fetch(`${API}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    const data = await res.json();

    if (res.ok) {
      localStorage.setItem('token',     data.token);
      localStorage.setItem('userName',  data.name);
      localStorage.setItem('userEmail', data.email);
      showAuthMsg('loginMsg', '✓ Login successful! Redirecting...', 'success');
      setTimeout(() => window.location.href = '/dashboard', 1000);
    } else if (res.status === 403 && data.requires_otp) {
      // Account not verified — OTP sent, show OTP screen
      showAuthMsg('loginMsg', '', 'success');
      setBtnLoading('loginBtn', false);
      showOtpScreen(data.email);
    } else {
      showAuthMsg('loginMsg', data.message || 'Login failed.', 'error');
      setBtnLoading('loginBtn', false);
    }
  } catch {
    showAuthMsg('loginMsg', 'Cannot connect to server. Make sure backend is running.', 'error');
    setBtnLoading('loginBtn', false);
  }
}

/* ════════════════════════════════════════════
   SIGNUP
   ════════════════════════════════════════════ */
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
  if (password.length < 6)
    return showAuthMsg('signupMsg', 'Password must be at least 6 characters.', 'error');

  setBtnLoading('signupBtn', true);
  try {
    const res  = await fetch(`${API}/auth/signup`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, password })
    });
    const data = await res.json();

    if (res.ok || res.status === 201) {
      setBtnLoading('signupBtn', false);
      showOtpScreen(data.email || email);
    } else {
      showAuthMsg('signupMsg', data.message || 'Signup failed.', 'error');
      setBtnLoading('signupBtn', false);
    }
  } catch {
    showAuthMsg('signupMsg', 'Cannot connect to server. Make sure backend is running.', 'error');
    setBtnLoading('signupBtn', false);
  }
}

/* ════════════════════════════════════════════
   OTP SCREEN
   ════════════════════════════════════════════ */
function showOtpScreen(email) {
  _pendingEmail = email;

  // Hide tabs + login/signup forms
  document.getElementById('authTabs')?.classList.add('hidden');
  document.getElementById('loginForm')?.classList.add('hidden');
  document.getElementById('signupForm')?.classList.add('hidden');

  // Show OTP form
  const otpForm = document.getElementById('otpForm');
  otpForm?.classList.remove('hidden');

  // Show the email
  const emailDisplay = document.getElementById('otpEmailDisplay');
  if (emailDisplay) emailDisplay.textContent = email;

  // Focus first digit
  const digits = document.querySelectorAll('.otp-digit');
  if (digits.length) digits[0].focus();

  // Start 10-min countdown
  startOtpCountdown(10 * 60);

  // Resend button — enable after 60 seconds
  const resendBtn = document.getElementById('resendBtn');
  if (resendBtn) resendBtn.disabled = true;
  startResendCooldown(60);

  showAuthMsg('otpMsg', `📧 OTP sent to ${email}. Check your inbox!`, 'success');
}

function showAuthForms() {
  // Go back to login/signup
  clearInterval(_otpTimer);
  clearInterval(_resendTimer);

  document.getElementById('authTabs')?.classList.remove('hidden');
  document.getElementById('otpForm')?.classList.add('hidden');
  document.getElementById('loginForm')?.classList.remove('hidden');
  document.getElementById('signupForm')?.classList.add('hidden');

  // Reset tab active state
  document.getElementById('loginTab')?.classList.add('active');
  document.getElementById('signupTab')?.classList.remove('active');
}

/* ── OTP digit inputs — auto-advance + backspace ── */
document.addEventListener('DOMContentLoaded', () => {
  const digits = document.querySelectorAll('.otp-digit');

  digits.forEach((input, idx) => {
    input.addEventListener('input', (e) => {
      const val = e.target.value.replace(/\D/g, '');
      e.target.value = val.slice(-1);   // only last digit
      if (val && idx < digits.length - 1) digits[idx + 1].focus();
      // Auto-submit if all 6 filled
      if ([...digits].every(d => d.value)) handleVerifyOtp();
    });

    input.addEventListener('keydown', (e) => {
      if (e.key === 'Backspace' && !input.value && idx > 0)
        digits[idx - 1].focus();
    });

    // Allow paste of 6-digit code
    input.addEventListener('paste', (e) => {
      e.preventDefault();
      const pasted = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6);
      pasted.split('').forEach((ch, i) => {
        if (digits[i]) digits[i].value = ch;
      });
      digits[Math.min(pasted.length, digits.length - 1)].focus();
      if (pasted.length === 6) handleVerifyOtp();
    });
  });

  /* Password strength */
  const pw  = document.getElementById('signupPassword');
  const bar = document.getElementById('pwStrength');
  if (pw && bar) {
    pw.addEventListener('input', () => {
      const v = pw.value;
      let s = 0;
      if (v.length >= 6) s++;
      if (/[A-Z]/.test(v)) s++;
      if (/[0-9]/.test(v)) s++;
      if (/[^A-Za-z0-9]/.test(v)) s++;
      const colors = ['', '#f87171','#facc15','#4ade80','#6c63ff'];
      const widths = ['0%','25%','50%','75%','100%'];
      bar.style.background = colors[s] || '';
      bar.style.width = widths[s];
    });
  }

  /* Auto-switch to signup tab from #signup hash */
  if (window.location.hash === '#signup') switchTab('signup');

  /* Redirect logic */
  const token = localStorage.getItem('token');
  const path  = window.location.pathname;
  if (token  && (path === '/login' || path === '/'))  window.location.href = '/dashboard';
  if (!token && path === '/dashboard') window.location.href = '/login';
});

/* ── Get OTP string from digit inputs ── */
function getOtpValue() {
  return [...document.querySelectorAll('.otp-digit')].map(d => d.value).join('');
}

/* ── Shake animation on wrong OTP ── */
function shakeOtp() {
  const box = document.getElementById('otpInputs');
  if (!box) return;
  box.classList.add('otp-shake');
  setTimeout(() => box.classList.remove('otp-shake'), 500);
}

/* ── Clear OTP inputs ── */
function clearOtpInputs() {
  document.querySelectorAll('.otp-digit').forEach(d => d.value = '');
  document.querySelectorAll('.otp-digit')[0]?.focus();
}

/* ════════════════════════════════════════════
   VERIFY OTP
   ════════════════════════════════════════════ */
async function handleVerifyOtp() {
  const otp = getOtpValue();
  if (otp.length < 6) return showAuthMsg('otpMsg', 'Please enter all 6 digits.', 'error');

  setBtnLoading('verifyOtpBtn', true);
  try {
    const res  = await fetch(`${API}/auth/verify-otp`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: _pendingEmail, otp })
    });
    const data = await res.json();

    if (res.ok) {
      clearInterval(_otpTimer);
      clearInterval(_resendTimer);

      // Mark digits green
      document.querySelectorAll('.otp-digit').forEach(d => {
        d.style.borderColor = 'var(--success)';
        d.style.color = 'var(--success)';
      });

      showAuthMsg('otpMsg', '✅ Email verified! Logging you in...', 'success');

      localStorage.setItem('token',     data.token);
      localStorage.setItem('userName',  data.name);
      localStorage.setItem('userEmail', data.email);
      setTimeout(() => window.location.href = '/dashboard', 1200);
    } else {
      shakeOtp();
      clearOtpInputs();
      showAuthMsg('otpMsg', data.message || 'Invalid OTP.', 'error');
      setBtnLoading('verifyOtpBtn', false);
    }
  } catch {
    showAuthMsg('otpMsg', 'Cannot connect to server.', 'error');
    setBtnLoading('verifyOtpBtn', false);
  }
}

/* ════════════════════════════════════════════
   RESEND OTP
   ════════════════════════════════════════════ */
async function handleResendOtp() {
  const resendBtn = document.getElementById('resendBtn');
  if (resendBtn) resendBtn.disabled = true;

  try {
    const res  = await fetch(`${API}/auth/resend-otp`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: _pendingEmail })
    });
    const data = await res.json();

    if (res.ok) {
      clearOtpInputs();
      showAuthMsg('otpMsg', `📧 New OTP sent to ${_pendingEmail}!`, 'success');
      startOtpCountdown(10 * 60);
      startResendCooldown(60);
    } else {
      showAuthMsg('otpMsg', data.message || 'Failed to resend OTP.', 'error');
      if (resendBtn) resendBtn.disabled = false;
    }
  } catch {
    showAuthMsg('otpMsg', 'Cannot connect to server.', 'error');
    if (resendBtn) resendBtn.disabled = false;
  }
}

/* ── Countdown timer (mm:ss) ── */
function startOtpCountdown(seconds) {
  clearInterval(_otpTimer);
  const el = document.getElementById('otpCountdown');
  let remaining = seconds;

  const update = () => {
    if (!el) return;
    const m = String(Math.floor(remaining / 60)).padStart(2, '0');
    const s = String(remaining % 60).padStart(2, '0');
    el.textContent = `${m}:${s}`;
    if (remaining <= 60) el.style.color = 'var(--danger)';
    else el.style.color = 'var(--primary)';
    if (remaining <= 0) {
      clearInterval(_otpTimer);
      el.textContent = 'Expired';
      showAuthMsg('otpMsg', 'OTP expired. Click Resend to get a new one.', 'error');
    }
    remaining--;
  };
  update();
  _otpTimer = setInterval(update, 1000);
}

/* ── Resend cooldown (30s) ── */
function startResendCooldown(seconds) {
  clearInterval(_resendTimer);
  const resendBtn   = document.getElementById('resendBtn');
  const resendTimer = document.getElementById('resendTimer');
  let remaining = seconds;

  const update = () => {
    if (remaining <= 0) {
      clearInterval(_resendTimer);
      if (resendBtn)   resendBtn.disabled = false;
      if (resendTimer) resendTimer.textContent = '';
      return;
    }
    if (resendTimer) resendTimer.textContent = ` (${remaining}s)`;
    remaining--;
  };
  update();
  _resendTimer = setInterval(update, 1000);
}

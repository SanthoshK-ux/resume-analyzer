/* ═══════════════════════════════════════════════
   dashboard.js — Dashboard Rendering & Navigation
   ═══════════════════════════════════════════════ */

const API_DASH = '/api';

/* ── Init on load ── */
window.addEventListener('DOMContentLoaded', () => {
  const token    = localStorage.getItem('token');
  const userName = localStorage.getItem('userName') || 'User';

  if (!token) { window.location.href = '/login'; return; }

  // Set user name + avatar initial everywhere
  const initial = userName.charAt(0).toUpperCase();
  setText('sidebarName',   userName);
  setText('topbarName',    userName);
  setText('sidebarAvatar', initial);
  setText('topbarAvatar',  initial);

  loadHistory();
  checkAPIStatus();
});

function setText(id, val) {
  const el = document.getElementById(id);
  if (el) el.textContent = val;
}

/* ── Authenticated fetch — auto-redirects on 401 ── */
async function authFetch(url, opts = {}) {
  const token = localStorage.getItem('token');
  opts.headers = { ...(opts.headers || {}), 'Authorization': `Bearer ${token}` };
  const res = await fetch(url, opts);
  if (res.status === 401) {
    localStorage.clear();
    window.location.href = '/login';
    throw new Error('Session expired. Please log in again.');
  }
  return res;
}

/* ── Section Navigation ── */
function showSection(name, clickedEl) {
  document.querySelectorAll('.dash-section').forEach(s => {
    s.classList.add('hidden');
    s.classList.remove('active');
  });
  const target = document.getElementById(`${name}-section`);
  if (target) { target.classList.remove('hidden'); target.classList.add('active'); }

  document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
  const navEl = clickedEl || document.querySelector(`[data-section="${name}"]`);
  if (navEl) navEl.classList.add('active');

  const titles = {
    upload:    'Upload Resume',
    results:   'Analysis Results',
    skills:    'Skills Analysis',
    interview: 'Interview Prep',
    feedback:  'AI Feedback',
    history:   'Analysis History'
  };
  setText('pageTitle', titles[name] || 'Dashboard');

  if (window.innerWidth <= 900) closeSidebar();
}

/* ── Sidebar ── */
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('sidebarOverlay').classList.toggle('show');
}
function closeSidebar() {
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('sidebarOverlay').classList.remove('show');
}

/* ── Logout ── */
function logout() {
  localStorage.clear();
  window.location.href = '/login';
}

/* ── Toast ── */
function showToast(msg, type = 'success') {
  const toast  = document.getElementById('toast');
  const msgEl  = document.getElementById('toastMsg');
  if (!toast || !msgEl) return;

  msgEl.textContent = msg;
  const styles = {
    success: { icon:'fas fa-check-circle',  color:'var(--success)' },
    error:   { icon:'fas fa-times-circle',  color:'var(--danger)'  },
    info:    { icon:'fas fa-info-circle',   color:'var(--info)'    }
  };
  const s = styles[type] || styles.success;
  toast.querySelector('i').className = s.icon;
  toast.style.color = s.color;
  toast.classList.add('show');
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => toast.classList.remove('show'), 3500);
}

/* ═══════════════════════════════════════════════
   RENDER ALL RESULTS
   ═══════════════════════════════════════════════ */
function renderResults(data) {
  renderScores(data);
  renderResumeInfo(data.resume_info || {});
  renderSkills(data.skills || {});
  renderInterview(data.interview_questions || []);
  renderFeedback(data.ai_feedback);
  renderCharts(data);
  addToHistory(data);
}

/* ── Scores ── */
function renderScores(data) {
  const ats   = data.ats_score ?? 0;
  const match = data.job_match;

  setText('atsScoreVal',  ats + '%');
  setText('atsScoreDesc', scoreLabel(ats));
  animateRing('atsRing', ats, '#6c63ff');

  if (match !== null && match !== undefined) {
    setText('matchScoreVal',  match + '%');
    setText('matchScoreDesc', matchLabel(match));
    animateRing('matchRing', match, '#4ade80');
  } else {
    setText('matchScoreVal',  'N/A');
    setText('matchScoreDesc', 'No JD provided');
  }
}

function animateRing(id, pct, color) {
  const el = document.getElementById(id);
  if (!el) return;
  el.style.stroke = color;
  const circumference = 201;
  setTimeout(() => {
    el.style.strokeDashoffset = circumference - (pct / 100) * circumference;
  }, 200);
}

function scoreLabel(s) {
  if (s >= 80) return '🟢 Excellent — Ready to apply!';
  if (s >= 65) return '🟡 Good — Minor tweaks needed.';
  if (s >= 45) return '🟠 Average — Needs improvement.';
  return '🔴 Poor — Major revision required.';
}
function matchLabel(s) {
  if (s >= 80) return '🟢 Excellent match!';
  if (s >= 60) return '🟡 Good match.';
  if (s >= 40) return '🟠 Moderate match.';
  return '🔴 Low match — tailor your resume.';
}
function scoreColor(s) {
  if (s >= 70) return 'var(--success)';
  if (s >= 45) return 'var(--warning)';
  return 'var(--danger)';
}
function scoreBadgeClass(s) {
  if (s >= 70) return 'high';
  if (s >= 45) return 'medium';
  return 'low';
}

/* ── Resume Info ── */
function renderResumeInfo(info) {
  setText('ri-name',  info.name       || 'Not found');
  setText('ri-email', info.email      || 'Not found');
  setText('ri-phone', info.phone      || 'Not found');
  setText('ri-edu',   info.education  || 'Not found');
  setText('ri-exp',   info.experience || 'Not found');
}

/* ── Skills ── */
function renderSkills(skills) {
  const matched = skills.matched         || [];
  const missing = skills.missing         || [];
  const recs    = skills.recommendations || [];

  setText('matchedCount', matched.length);
  setText('missingCount', missing.length);

  const matchEl = document.getElementById('matchedSkillsList');
  const missEl  = document.getElementById('missingSkillsList');
  const recoEl  = document.getElementById('recoList');

  if (matchEl) {
    matchEl.innerHTML = matched.length
      ? matched.map(s => `<span class="skill-tag match"><i class="fas fa-check"></i>${cap(s)}</span>`).join('')
      : '<p class="no-data-text">No matched skills found.</p>';
  }
  if (missEl) {
    missEl.innerHTML = missing.length
      ? missing.map(s => `<span class="skill-tag missing"><i class="fas fa-times"></i>${cap(s)}</span>`).join('')
      : '<p class="no-data-text" style="color:var(--success)">✓ No missing skills — great!</p>';
  }
  if (recoEl) {
    recoEl.innerHTML = recs.length
      ? recs.map(r => `<li>${r}</li>`).join('')
      : '<li class="no-data-text">No specific recommendations.</li>';
  }
}

/* ── Interview Questions ── */
function renderInterview(questions) {
  const el = document.getElementById('questionsList');
  if (!el) return;
  if (!questions.length) {
    el.innerHTML = '<div class="empty-state"><i class="fas fa-comments"></i><p>No questions generated.</p></div>';
    return;
  }
  el.innerHTML = questions.map((q, i) => `
    <div class="question-item">
      <div class="q-num">${i + 1}</div>
      <p>${q}</p>
    </div>`).join('');
}

/* ── AI Feedback ── */
function renderFeedback(feedback) {
  const el = document.getElementById('feedbackContent');
  if (!el) return;

  if (!feedback) {
    el.innerHTML = '<div class="empty-state"><i class="fas fa-robot"></i><p>No feedback available.</p></div>';
    return;
  }

  // Try parsing if it's a JSON string (legacy storage)
  let fb = feedback;
  if (typeof fb === 'string') {
    try { fb = JSON.parse(fb); } catch (_) {}
  }

  const iconMap = {
    'Overall Summary':        'fas fa-info-circle',
    'Strengths':              'fas fa-thumbs-up',
    'Areas for Improvement':  'fas fa-exclamation-circle',
    'Formatting Suggestions': 'fas fa-magic',
    'Action Items':           'fas fa-tasks'
  };

  if (typeof fb === 'object' && !Array.isArray(fb)) {
    el.innerHTML = Object.entries(fb).map(([key, val]) => `
      <div class="fb-section">
        <div class="fb-section-title">
          <i class="${iconMap[key] || 'fas fa-chevron-right'}"></i> ${key}
        </div>
        ${Array.isArray(val)
          ? `<ul class="fb-list">${val.map(v => `<li>${v}</li>`).join('')}</ul>`
          : `<p class="fb-text">${val}</p>`}
      </div>`).join('');
  } else {
    // Plain text (AI response string)
    const sections = String(fb).split(/\n{2,}/);
    el.innerHTML = sections.map(s =>
      `<div class="fb-section"><p class="fb-text">${s.replace(/\n/g, '<br/>')}</p></div>`
    ).join('');
  }
}

/* ── Charts ── */
let chartATS = null, chartSkills = null, chartRadar = null;

function renderCharts(data) {
  const ats     = data.ats_score ?? 0;
  const match   = data.job_match ?? 0;
  const matched = (data.skills?.matched || []).length;
  const missing = (data.skills?.missing || []).length;

  // Real per-category breakdown from backend (0–100 each)
  const bd = data.ats_breakdown || {};
  const radarData = [
    bd.contact      ?? Math.min(ats + 5,  100),
    bd.sections     ?? Math.min(ats - 3,  100),
    bd.keywords     ?? Math.min(ats,      100),
    bd.formatting   ?? Math.min(ats + 8,  100),
    bd.action_verbs ?? Math.min(ats - 10, 100),
    bd.achievements ?? Math.min(ats - 15, 100),
  ].map(n => Math.max(n, 0));

  Chart.defaults.color       = '#8888a0';
  Chart.defaults.borderColor = 'rgba(255,255,255,0.04)';

  /* Doughnut — Scores */
  const sCtx = document.getElementById('scoreChart');
  if (sCtx) {
    if (chartATS) chartATS.destroy();
    chartATS = new Chart(sCtx, {
      type: 'doughnut',
      data: {
        labels: ['ATS Score', 'Job Match', 'Remaining'],
        datasets: [{ data: [ats, match, Math.max(0, 100 - Math.max(ats, match))],
          backgroundColor: ['#6c63ff','#4ade80','#1a1a2e'], borderWidth: 0, hoverOffset: 8 }]
      },
      options: { cutout:'72%', plugins:{ legend:{ labels:{ color:'#8888a0', font:{size:11} } } } }
    });
  }

  /* Bar — Skills */
  const kCtx = document.getElementById('skillsChart');
  if (kCtx) {
    if (chartSkills) chartSkills.destroy();
    chartSkills = new Chart(kCtx, {
      type: 'bar',
      data: {
        labels: ['Matched', 'Missing'],
        datasets: [{ data: [matched, missing],
          backgroundColor: ['rgba(74,222,128,0.75)','rgba(248,113,113,0.75)'],
          borderRadius: 8, borderWidth: 0 }]
      },
      options: { plugins:{ legend:{ display:false } },
        scales: { x:{ grid:{ display:false } }, y:{ ticks:{ stepSize:1 } } } }
    });
  }

  /* Radar — Real ATS criteria breakdown */
  const rCtx = document.getElementById('criteriaChart');
  if (rCtx) {
    if (chartRadar) chartRadar.destroy();
    chartRadar = new Chart(rCtx, {
      type: 'radar',
      data: {
        labels: ['Contact Info','Sections','Keywords','Formatting','Action Verbs','Achievements'],
        datasets: [{
          label: 'Your Score',
          data: radarData,
          fill: true,
          backgroundColor: 'rgba(108,99,255,0.15)',
          borderColor: '#6c63ff',
          pointBackgroundColor: '#6c63ff',
          borderWidth: 2
        }]
      },
      options: {
        scales: { r: { min:0, max:100,
          grid:{ color:'rgba(255,255,255,0.06)' },
          ticks:{ display:false },
          pointLabels:{ color:'#8888a0', font:{ size:10 } }
        }},
        plugins: { legend:{ display:false } }
      }
    });
  }
}

/* ══════════════════════════════════════════════
   HISTORY — stored in localStorage + viewable
   from DB via /api/analyzer/result/:id
   ══════════════════════════════════════════════ */
function addToHistory(data) {
  const history = JSON.parse(localStorage.getItem('resumeHistory') || '[]');
  // Avoid duplicate result IDs
  const filtered = history.filter(h => h.resultId !== data.result_id);
  filtered.unshift({
    date:     new Date().toLocaleDateString('en-IN'),
    fileName: data.file_name || 'resume',
    ats:      data.ats_score ?? 0,
    match:    data.job_match ?? null,
    resultId: data.result_id
  });
  localStorage.setItem('resumeHistory', JSON.stringify(filtered.slice(0, 20)));
  loadHistory();
}

function loadHistory() {
  const history = JSON.parse(localStorage.getItem('resumeHistory') || '[]');
  setText('historyCount', history.length);
  const tbody = document.getElementById('historyBody');
  if (!tbody) return;

  if (!history.length) {
    tbody.innerHTML = '<tr><td colspan="6" class="empty-row">No analysis history yet.</td></tr>';
    return;
  }
  tbody.innerHTML = history.map((item, i) => `
    <tr>
      <td>${i + 1}</td>
      <td>${item.date}</td>
      <td title="${item.fileName}" style="max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${item.fileName}</td>
      <td><span class="score-badge ${scoreBadgeClass(item.ats)}">${item.ats}%</span></td>
      <td>${item.match !== null && item.match !== undefined
            ? `<span class="score-badge ${scoreBadgeClass(item.match)}">${item.match}%</span>`
            : '<span style="color:var(--muted)">N/A</span>'}</td>
      <td>
        ${item.resultId
          ? `<button class="btn-view" onclick="viewHistory(${i})"><i class="fas fa-eye"></i> View</button>`
          : '<span style="color:var(--muted)">—</span>'}
      </td>
    </tr>`).join('');
}

async function viewHistory(idx) {
  const item = JSON.parse(localStorage.getItem('resumeHistory') || '[]')[idx];
  if (!item || !item.resultId) {
    showToast('Cannot load this result.', 'error');
    return;
  }

  showToast('Loading analysis...', 'info');
  try {
    const res  = await authFetch(`${API_DASH}/analyzer/result/${item.resultId}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.message || 'Failed to load result.');

    window.analysisResult = data;
    renderResults(data);
    showSection('results', null);
    document.getElementById('resultsBadge')?.classList.remove('hidden');
    showToast('Analysis loaded from history! 📋', 'success');
  } catch (err) {
    showToast('Error: ' + err.message, 'error');
  }
}

function clearHistory() {
  if (!confirm('Clear all history? This cannot be undone.')) return;
  localStorage.removeItem('resumeHistory');
  loadHistory();
  showToast('History cleared.', 'info');
}

/* ── API status dot ── */
async function checkAPIStatus() {
  const dot  = document.querySelector('.status-dot');
  const text = document.querySelector('.api-status span:last-child');
  try {
    const res = await fetch('/api/auth/profile', {
      headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
    });
    if (res.ok || res.status === 401) {
      if (dot)  dot.style.background = 'var(--success)';
      if (text) text.textContent = 'API Connected';
    } else throw new Error();
  } catch {
    if (dot)  dot.style.background = 'var(--danger)';
    if (text) text.textContent = 'API Offline';
  }
}

/* ── Util ── */
function cap(str) {
  return str ? str.charAt(0).toUpperCase() + str.slice(1) : str;
}

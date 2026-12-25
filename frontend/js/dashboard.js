/* ═══════════════════════════════════════════════
   dashboard.js — Dashboard Rendering & Navigation
   ═══════════════════════════════════════════════ */

const API_DASH = '/api';
let currentJobResultId = null;
let jobSearchRequestId = 0;
const recommendedJobsById = new Map();
const savedRecommendedJobIds = new Set();

/* ── Init on load ── */
window.addEventListener('DOMContentLoaded', async () => {
  setUserName('User');

  try {
    const response = await authFetch(`${API_DASH}/auth/profile`);
    if (!response.ok) throw new Error('Unable to load your account profile.');
    const profile = await response.json();
    localStorage.removeItem('resumeHistory');
    setUserName(profile.name);
    setAPIStatus(true);
    if (profile.first_login) showWelcome(profile.name);
    loadHistory();
    loadApplications();
  } catch (error) {
    setAPIStatus(false);
    if (window.location.pathname === '/dashboard') showToast(error.message, 'error');
  }
});

function setText(id, val) {
  const el = document.getElementById(id);
  if (el) el.textContent = val;
}

function setUserName(userName) {
  const initial = userName.charAt(0).toUpperCase() || 'U';
  setText('sidebarName', userName);
  setText('topbarName', userName);
  setText('sidebarAvatar', initial);
  setText('topbarAvatar', initial);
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
    jobs:      'Job Tracker',
    feedback:  'AI Feedback',
    history:   'Analysis History'
  };
  setText('pageTitle', titles[name] || 'Dashboard');

  if (name === 'jobs') loadApplications();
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

/* ── First-login welcome ── */
function showWelcome(name) {
  setText('welcomeName', name.split(/\s+/)[0] || 'there');
  document.getElementById('welcomeOverlay')?.classList.remove('hidden');
}

async function completeOnboarding(section = 'upload') {
  const closeButton = document.querySelector('.welcome-primary');
  if (closeButton) closeButton.disabled = true;
  try {
    const response = await authFetch(`${API_DASH}/auth/onboarding/complete`, { method: 'POST' });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || 'Could not save your welcome setup.');
    document.getElementById('welcomeOverlay')?.classList.add('hidden');
    showSection(section, null);
  } catch (error) {
    showToast(error.message, 'error');
  } finally {
    if (closeButton) closeButton.disabled = false;
  }
}

/* ── Logout ── */
async function logout() {
  try {
    const response = await authFetch(`${API_DASH}/auth/logout`, { method: 'POST' });
    if (!response.ok) throw new Error('The server could not end this session.');
    clearAuthCache();
    window.location.replace('/login');
  } catch (error) {
    showToast(error.message, 'error');
  }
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
  if (data.result_id) loadRecommendedJobs(data.result_id);
}

async function refreshRecommendedJobs(event) {
  event?.preventDefault();
  if (!currentJobResultId) {
    showToast('Analyse a resume first to find matching jobs.', 'error');
    return;
  }
  await loadRecommendedJobs(currentJobResultId);
}

async function loadRecommendedJobs(resultId) {
  currentJobResultId = resultId;
  const requestId = ++jobSearchRequestId;
  const locationInput = document.getElementById('jobSearchLocation');
  const location = locationInput?.value.trim() || '';
  const status = document.getElementById('jobRecommendationsStatus');
  const list = document.getElementById('jobRecommendationsList');
  const button = document.getElementById('jobSearchButton');
  if (!location) {
    if (status) status.textContent = 'Enter a country or city to search remote jobs.';
    if (list) list.innerHTML = '';
    return;
  }

  if (button) button.disabled = true;
  if (status) status.textContent = `Searching current remote listings for ${location}...`;
  if (list) list.innerHTML = '';
  recommendedJobsById.clear();

  try {
    const query = new URLSearchParams({ result_id: String(resultId), location });
    const response = await authFetch(`${API_DASH}/jobs/recommendations?${query}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || 'Could not load live job listings.');
    if (requestId !== jobSearchRequestId) return;

    const jobs = Array.isArray(data.jobs) ? data.jobs : [];
    jobs.forEach(job => recommendedJobsById.set(String(job.id), job));
    if (status) {
      status.textContent = jobs.length
        ? `${jobs.length} remote listings matched for ${data.location}. Some remote roles may have country restrictions.`
        : `No matching remote listings found for ${data.location}. Try a broader location such as India or Worldwide.`;
    }
    if (list) renderRecommendedJobs(jobs);
  } catch (error) {
    if (requestId !== jobSearchRequestId) return;
    if (status) status.textContent = error.message;
    if (list) list.innerHTML = '';
  } finally {
    if (requestId === jobSearchRequestId && button) button.disabled = false;
  }
}

function renderRecommendedJobs(jobs) {
  const list = document.getElementById('jobRecommendationsList');
  if (!list) return;
  list.innerHTML = jobs.map(job => {
    const id = String(job.id);
    const tags = Array.isArray(job.matched_skills) ? job.matched_skills : [];
    const posted = job.posted_at ? new Date(job.posted_at).toLocaleDateString() : 'Date not provided';
    const saved = savedRecommendedJobIds.has(id);
    return `
      <article class="job-recommendation-item">
        <div class="job-recommendation-top">
          <div>
            <h4>${escapeHtml(job.title)}</h4>
            <p class="job-recommendation-company">${escapeHtml(job.company)}</p>
          </div>
          <span class="job-match-badge">${escapeHtml(job.match_score)}% skill match</span>
        </div>
        <div class="job-recommendation-meta">
          <span><i class="fas fa-location-dot"></i>${escapeHtml(job.location)}</span>
          <span><i class="fas fa-clock"></i>Posted ${escapeHtml(posted)}</span>
        </div>
        ${tags.length ? `<div class="job-recommendation-skills">${tags.map(tag => `<span class="skill-tag match">${escapeHtml(tag)}</span>`).join('')}</div>` : ''}
        <div class="job-recommendation-actions">
          <a class="action-btn primary" href="${escapeHtml(job.job_url)}" target="_blank" rel="noopener">View on Remote OK <i class="fas fa-arrow-up-right-from-square"></i></a>
          <button class="action-btn secondary" type="button" data-save-recommended-job data-job-id="${escapeHtml(id)}"${saved ? ' disabled' : ''}>
            <i class="fas ${saved ? 'fa-check' : 'fa-bookmark'}"></i> ${saved ? 'Saved to tracker' : 'Save to tracker'}
          </button>
        </div>
      </article>`;
  }).join('');
}

document.addEventListener('click', event => {
  const button = event.target instanceof Element
    ? event.target.closest('[data-save-recommended-job]')
    : null;
  if (button) saveRecommendedJob(button.dataset.jobId, button);
});

async function saveRecommendedJob(jobId, button) {
  const job = recommendedJobsById.get(String(jobId));
  if (!job) return;
  if (button) button.disabled = true;
  try {
    const response = await authFetch(`${API_DASH}/jobs`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        role_title: String(job.title).slice(0, 120),
        company: String(job.company).slice(0, 120),
        location: String(job.location).slice(0, 120),
        status: 'planned',
        notes: `Source: Remote OK — ${job.job_url}`
      })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || 'Could not save this job.');
    savedRecommendedJobIds.add(String(jobId));
    renderRecommendedJobs(Array.from(recommendedJobsById.values()));
    await loadApplications();
    showToast('Job saved to your application tracker.', 'success');
  } catch (error) {
    if (button) button.disabled = false;
    showToast(error.message, 'error');
  }
}

/* ── Scores ── */
function renderScores(data) {
  const ats   = data.ats_score ?? 0;
  const match = data.job_match;

  setText('atsScoreVal',  ats + '%');
  setText('atsScoreDesc', scoreLabel(ats));
  const primaryColor = getComputedStyle(document.documentElement).getPropertyValue('--primary').trim();
  animateRing('atsRing', ats, primaryColor);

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
      ? matched.map(s => `<span class="skill-tag match"><i class="fas fa-check"></i>${escapeHtml(cap(s))}</span>`).join('')
      : '<p class="no-data-text">No matched skills found.</p>';
  }
  if (missEl) {
    missEl.innerHTML = missing.length
      ? missing.map(s => `<span class="skill-tag missing"><i class="fas fa-times"></i>${escapeHtml(cap(s))}</span>`).join('')
      : '<p class="no-data-text" style="color:var(--success)">✓ No missing skills — great!</p>';
  }
  if (recoEl) {
    recoEl.innerHTML = recs.length
      ? recs.map(r => `<li>${escapeHtml(r)}</li>`).join('')
      : '<li class="no-data-text">No specific recommendations.</li>';
  }
}

/* ── Interview Questions ── */
let practiceSeconds = 120;
let practiceInterval = null;

function renderInterview(questions) {
  const el = document.getElementById('questionsList');
  if (!el) return;
  if (practiceInterval) clearInterval(practiceInterval);
  practiceInterval = null;
  practiceSeconds = 120;
  updatePracticeTimer();
  if (!questions.length) {
    el.innerHTML = '<div class="empty-state"><i class="fas fa-comments"></i><p>No questions generated.</p></div>';
    return;
  }
  el.innerHTML = questions.map((question, i) => {
    const text = typeof question === 'string'
      ? question
      : question?.question || question?.text || String(question);
    return `
    <div class="question-item">
      <div class="q-num">${i + 1}</div>
      <div class="question-copy">
        <p>${escapeHtml(text)}</p>
        <button type="button" class="practice-answer-toggle" onclick="togglePracticeAnswer(${i})">Draft an answer</button>
        <div class="practice-answer hidden" id="practiceAnswer${i}">
          <label for="practiceDraft${i}">Private answer notes <span>— kept only until you leave this page</span></label>
          <textarea id="practiceDraft${i}" maxlength="2000" rows="4" oninput="updatePracticeCount(${i}, this)" placeholder="Structure your answer with Situation, Task, Action, and Result..."></textarea>
          <small><span id="practiceCount${i}">0</span>/2000 characters</small>
        </div>
      </div>
    </div>`;
  }).join('');
}

function togglePracticeAnswer(index) {
  document.getElementById(`practiceAnswer${index}`)?.classList.toggle('hidden');
}

function updatePracticeCount(index, field) {
  setText(`practiceCount${index}`, field.value.length);
}

function updatePracticeTimer() {
  const minutes = String(Math.floor(practiceSeconds / 60)).padStart(2, '0');
  const seconds = String(practiceSeconds % 60).padStart(2, '0');
  setText('practiceTimer', `${minutes}:${seconds}`);
  const button = document.getElementById('practiceTimerBtn');
  if (button) button.textContent = practiceInterval ? 'Pause timer' : practiceSeconds === 0 ? 'Restart timer' : 'Start timer';
}

function togglePracticeTimer() {
  if (practiceInterval) {
    clearInterval(practiceInterval);
    practiceInterval = null;
    updatePracticeTimer();
    return;
  }
  if (practiceSeconds === 0) practiceSeconds = 120;
  practiceInterval = setInterval(() => {
    practiceSeconds -= 1;
    if (practiceSeconds <= 0) {
      practiceSeconds = 0;
      clearInterval(practiceInterval);
      practiceInterval = null;
      showToast('Practice timer complete. Take a breath and review your answer.', 'info');
    }
    updatePracticeTimer();
  }, 1000);
  updatePracticeTimer();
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
          <i class="${iconMap[key] || 'fas fa-chevron-right'}"></i> ${escapeHtml(key)}
        </div>
        ${Array.isArray(val)
          ? `<ul class="fb-list">${val.map(v => `<li>${escapeHtml(v)}</li>`).join('')}</ul>`
          : `<p class="fb-text">${escapeHtml(val)}</p>`}
      </div>`).join('');
  } else {
    // Plain text (AI response string)
    const sections = String(fb).split(/\n{2,}/);
    el.innerHTML = sections.map(s =>
      `<div class="fb-section"><p class="fb-text">${escapeHtml(s).replace(/\n/g, '<br/>')}</p></div>`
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

  const themeStyles = getComputedStyle(document.documentElement);
  const mutedColor = themeStyles.getPropertyValue('--muted').trim();
  const borderColor = themeStyles.getPropertyValue('--border').trim();
  const cardColor = themeStyles.getPropertyValue('--card2').trim();
  const primaryColor = themeStyles.getPropertyValue('--primary').trim();
  const successColor = themeStyles.getPropertyValue('--success').trim();
  Chart.defaults.color       = mutedColor;
  Chart.defaults.borderColor = borderColor;

  /* Doughnut — Scores */
  const sCtx = document.getElementById('scoreChart');
  if (sCtx) {
    if (chartATS) chartATS.destroy();
    chartATS = new Chart(sCtx, {
      type: 'doughnut',
      data: {
        labels: ['ATS Score', 'Job Match', 'Remaining'],
        datasets: [{ data: [ats, match, Math.max(0, 100 - Math.max(ats, match))],
          backgroundColor: [primaryColor,successColor,cardColor], borderWidth: 0, hoverOffset: 8 }]
      },
      options: { cutout:'72%', plugins:{ legend:{ labels:{ color:mutedColor, font:{size:11} } } } }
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
          backgroundColor: themeStyles.getPropertyValue('--primary-soft').trim(),
          borderColor: primaryColor,
          pointBackgroundColor: primaryColor,
          borderWidth: 2
        }]
      },
      options: {
        scales: { r: { min:0, max:100,
          grid:{ color:borderColor },
          ticks:{ display:false },
          pointLabels:{ color:mutedColor, font:{ size:10 } }
        }},
        plugins: { legend:{ display:false } }
      }
    });
  }
}

document.addEventListener('resume-theme-change', () => {
  if (window.analysisResult) renderCharts(window.analysisResult);
});

/* ══════════════════════════════════════════════
   HISTORY — loaded from the signed-in user's DB records
   ══════════════════════════════════════════════ */
function addToHistory() {
  loadHistory();
}

async function loadHistory() {
  const tbody = document.getElementById('historyBody');
  if (!tbody) return;

  try {
    const response = await authFetch(`${API_DASH}/analyzer/results`);
    const history = await response.json();
    if (!response.ok) throw new Error(history.message || 'Could not load analysis history.');
    setText('historyCount', history.length);
    if (!history.length) {
      tbody.innerHTML = '<tr><td colspan="6" class="empty-row">No analysis history yet.</td></tr>';
      return;
    }
    tbody.innerHTML = history.map((item, index) => {
      const date = item.created_at ? new Date(item.created_at).toLocaleDateString() : '—';
      const match = item.job_match === null || item.job_match === undefined
        ? '<span style="color:var(--muted)">N/A</span>'
        : `<span class="score-badge ${scoreBadgeClass(item.job_match)}">${escapeHtml(item.job_match)}%</span>`;
      return `<tr>
        <td>${index + 1}</td>
        <td>${escapeHtml(date)}</td>
        <td title="${escapeHtml(item.file_name || 'resume')}" class="history-filename">${escapeHtml(item.file_name || 'resume')}</td>
        <td><span class="score-badge ${scoreBadgeClass(item.ats_score)}">${escapeHtml(item.ats_score)}%</span></td>
        <td>${match}</td>
        <td><button class="btn-view" type="button" onclick="viewHistory(${Number(item.result_id)})"><i class="fas fa-eye"></i> View</button></td>
      </tr>`;
    }).join('');
  } catch (error) {
    setText('historyCount', '—');
    tbody.innerHTML = `<tr><td colspan="6" class="empty-row">${escapeHtml(error.message)}</td></tr>`;
  }
}

async function viewHistory(resultId) {
  if (!Number.isInteger(resultId) || resultId < 1) {
    showToast('Cannot load this result.', 'error');
    return;
  }

  showToast('Loading analysis...', 'info');
  try {
    const res  = await authFetch(`${API_DASH}/analyzer/result/${resultId}`);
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

const APPLICATION_STATUSES = [
  ['planned', 'To apply'],
  ['applied', 'Applied'],
  ['interview', 'Interview'],
  ['offer', 'Offer'],
  ['rejected', 'Closed']
];

async function loadApplications() {
  const tbody = document.getElementById('jobApplicationsBody');
  if (!tbody) return;
  try {
    const response = await authFetch(`${API_DASH}/jobs`);
    const applications = await response.json();
    if (!response.ok) throw new Error(applications.message || 'Could not load job applications.');
    renderApplications(applications);
  } catch (error) {
    tbody.innerHTML = `<tr><td colspan="5" class="empty-row">${escapeHtml(error.message)}</td></tr>`;
  }
}

function renderApplications(applications) {
  const tbody = document.getElementById('jobApplicationsBody');
  if (!tbody) return;
  setText('jobCount', `${applications.length} ${applications.length === 1 ? 'opportunity' : 'opportunities'}`);
  if (!applications.length) {
    tbody.innerHTML = '<tr><td colspan="5" class="empty-row">No opportunities yet. Add one above to get started.</td></tr>';
    return;
  }
  tbody.innerHTML = applications.map(application => {
    const statusOptions = APPLICATION_STATUSES.map(([value, label]) =>
      `<option value="${value}"${application.status === value ? ' selected' : ''}>${label}</option>`
    ).join('');
    const notes = application.notes
      ? `<span class="job-note" title="${escapeHtml(application.notes)}">${escapeHtml(application.notes)}</span>`
      : '<span class="job-note-empty">—</span>';
    return `<tr>
      <td class="job-role-cell"><strong>${escapeHtml(application.role_title)}</strong><small>${escapeHtml(application.company)}${application.location ? ` · ${escapeHtml(application.location)}` : ''}</small></td>
      <td><select class="job-status-select ${escapeHtml(application.status)}" aria-label="Update stage for ${escapeHtml(application.role_title)}" onchange="updateApplicationStatus(${Number(application.id)}, this.value)">${statusOptions}</select></td>
      <td>${escapeHtml(application.applied_date || '—')}</td>
      <td>${notes}</td>
      <td><button class="job-delete-btn" type="button" aria-label="Delete ${escapeHtml(application.role_title)} application" onclick="deleteApplication(${Number(application.id)})"><i class="fas fa-trash"></i></button></td>
    </tr>`;
  }).join('');
}

async function saveApplication(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector('[type="submit"]');
  const payload = Object.fromEntries(new FormData(form).entries());
  if (button) button.disabled = true;
  try {
    const response = await authFetch(`${API_DASH}/jobs`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || 'Could not save this application.');
    form.reset();
    await loadApplications();
    showToast('Opportunity added to your tracker.', 'success');
  } catch (error) {
    showToast(error.message, 'error');
  } finally {
    if (button) button.disabled = false;
  }
}

async function updateApplicationStatus(id, status) {
  try {
    const response = await authFetch(`${API_DASH}/jobs/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || 'Could not update this application.');
    await loadApplications();
    showToast('Application stage updated.', 'success');
  } catch (error) {
    showToast(error.message, 'error');
    loadApplications();
  }
}

async function deleteApplication(id) {
  if (!confirm('Remove this opportunity from your tracker?')) return;
  try {
    const response = await authFetch(`${API_DASH}/jobs/${id}`, { method: 'DELETE' });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || 'Could not delete this application.');
    await loadApplications();
    showToast('Opportunity removed.', 'info');
  } catch (error) {
    showToast(error.message, 'error');
  }
}

function setAPIStatus(connected) {
  const dot  = document.querySelector('.status-dot');
  const text = document.querySelector('.api-status span:last-child');
  if (dot) dot.style.background = connected ? 'var(--success)' : 'var(--danger)';
  if (text) text.textContent = connected ? 'API Connected' : 'API Offline';
}

/* ── Util ── */
function cap(str) {
  return typeof str === 'string' && str ? str.charAt(0).toUpperCase() + str.slice(1) : '';
}

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, character => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  })[character]);
}

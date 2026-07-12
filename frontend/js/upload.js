/* ═══════════════════════════════════════════════
   upload.js — File Upload & Analysis Logic
   ═══════════════════════════════════════════════ */

const API_BASE = '/api';   // Relative — no hardcoded localhost
let selectedFile = null;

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

/* ── Drag & Drop ── */
function onDragOver(e) {
  e.preventDefault();
  document.getElementById('dropZone').classList.add('drag-over');
}
function onDragLeave() {
  document.getElementById('dropZone').classList.remove('drag-over');
}
function onDrop(e) {
  e.preventDefault();
  document.getElementById('dropZone').classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file) setFile(file);
}
function onFileSelect(e) {
  const file = e.target.files[0];
  if (file) setFile(file);
}

/* ── Validate & Set file ── */
function setFile(file) {
  const allowed = [
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
  ];
  if (!allowed.includes(file.type)) {
    showToast('Only PDF and DOCX files are supported.', 'error'); return;
  }
  if (file.size > 5 * 1024 * 1024) {
    showToast('File size must be less than 5MB.', 'error'); return;
  }
  selectedFile = file;

  document.getElementById('dropZone').classList.add('hidden');
  document.getElementById('fileInfoBar').classList.remove('hidden');
  document.getElementById('selectedFileName').textContent = file.name;
  document.getElementById('selectedFileSize').textContent = formatSize(file.size);

  const icon = document.querySelector('.file-icon i');
  if (icon) icon.className = file.name.endsWith('.docx') ? 'fas fa-file-word' : 'fas fa-file-pdf';

  showToast('File ready: ' + file.name, 'success');
}

/* ── Remove file ── */
function removeFile() {
  selectedFile = null;
  document.getElementById('dropZone').classList.remove('hidden');
  document.getElementById('fileInfoBar').classList.add('hidden');
  document.getElementById('resumeInput').value = '';
}

/* ── Format file size ── */
function formatSize(bytes) {
  if (bytes < 1024)         return bytes + ' B';
  if (bytes < 1024 * 1024)  return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

/* ── JD character counter ── */
document.addEventListener('DOMContentLoaded', () => {
  const jd = document.getElementById('jdText');
  const cc = document.getElementById('jdCharCount');
  if (jd && cc) {
    jd.addEventListener('input', () => {
      const len = jd.value.length;
      cc.textContent = len;
      cc.style.color = len > 2800 ? 'var(--danger)' : 'var(--muted)';
      if (len > 3000) jd.value = jd.value.slice(0, 3000);
    });
  }
});

/* ── MAIN: Analyse Resume ── */
async function analyseResume() {
  if (!selectedFile) {
    showToast('Please upload a resume file first.', 'error'); return;
  }
  const token = localStorage.getItem('token');
  if (!token) { window.location.href = '/login'; return; }

  const jdText         = document.getElementById('jdText')?.value.trim() || '';
  const analyseBtn     = document.getElementById('analyseBtn');
  const progressSection = document.getElementById('progressSection');

  // UI: start
  analyseBtn.disabled = true;
  analyseBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analysing...';
  progressSection.classList.remove('hidden');
  resetProgress();

  // Fake progress steps
  const steps = [
    { pct: 15, msg: 'Reading resume file...', step: 1 },
    { pct: 35, msg: 'Extracting text & skills...', step: 2 },
    { pct: 55, msg: 'Calculating ATS score...', step: 2 },
    { pct: 72, msg: 'Matching job description...', step: 3 },
    { pct: 88, msg: 'Generating AI feedback...', step: 3 },
  ];
  let si = 0;
  const interval = setInterval(() => {
    if (si < steps.length) { setProgress(steps[si].pct, steps[si].msg, steps[si].step); si++; }
  }, 900);

  // Build form data
  const formData = new FormData();
  formData.append('resume', selectedFile);
  if (jdText) formData.append('job_description', jdText);

  try {
    const res  = await authFetch(`${API_BASE}/upload/analyze`, {
      method:  'POST',
      body:    formData
    });
    const data = await res.json();
    clearInterval(interval);

    if (res.ok) {
      setProgress(100, 'Analysis complete! ✓', 4);
      markAllDone();
      window.analysisResult = data;
      showToast('Resume analysed successfully! 🎉', 'success');

      setTimeout(() => {
        progressSection.classList.add('hidden');
        resetProgress();
        analyseBtn.disabled = false;
        analyseBtn.innerHTML = '<i class="fas fa-magic"></i> Analyse Resume';
        renderResults(data);
        showSection('results', null);
        document.getElementById('resultsBadge')?.classList.remove('hidden');
      }, 1200);
    } else {
      throw new Error(data.message || 'Analysis failed.');
    }
  } catch (err) {
    clearInterval(interval);
    progressSection.classList.add('hidden');
    resetProgress();
    analyseBtn.disabled = false;
    analyseBtn.innerHTML = '<i class="fas fa-magic"></i> Analyse Resume';
    showToast('Error: ' + err.message, 'error');
  }
}

/* ── Progress helpers ── */
function setProgress(pct, msg, stepNum) {
  const fill  = document.getElementById('progressFill');
  const pctEl = document.getElementById('progressPct');
  const msgEl = document.getElementById('progressMsg');
  if (fill)  fill.style.width = pct + '%';
  if (pctEl) pctEl.textContent = pct + '%';
  if (msgEl) msgEl.textContent = msg;

  for (let i = 1; i <= 4; i++) {
    const el = document.getElementById('pStep' + i);
    if (!el) continue;
    el.classList.remove('active', 'done');
    if (i < stepNum)      el.classList.add('done');
    else if (i === stepNum) el.classList.add('active');
  }
}

function markAllDone() {
  for (let i = 1; i <= 4; i++) {
    const el = document.getElementById('pStep' + i);
    if (el) { el.classList.add('done'); el.classList.remove('active'); }
  }
}

function resetProgress() {
  const fill  = document.getElementById('progressFill');
  const pctEl = document.getElementById('progressPct');
  const msgEl = document.getElementById('progressMsg');
  if (fill)  fill.style.width = '0%';
  if (pctEl) pctEl.textContent = '0%';
  if (msgEl) msgEl.textContent = 'Starting analysis...';
  for (let i = 1; i <= 4; i++) {
    const el = document.getElementById('pStep' + i);
    if (el) el.classList.remove('active', 'done');
  }
  document.getElementById('pStep1')?.classList.add('active');
}

/* ── Download PDF Report ── */
async function downloadReport() {
  const token = localStorage.getItem('token');
  if (!window.analysisResult?.result_id) {
    showToast('Analyse a resume first to download report.', 'error'); return;
  }
  showToast('Generating PDF report...', 'info');
  try {
    const res = await authFetch(`${API_BASE}/report/download`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ result_id: window.analysisResult.result_id })
    });
    if (res.ok) {
      const blob = await res.blob();
      const url  = URL.createObjectURL(blob);
      const a    = document.createElement('a');
      a.href = url;
      a.download = `ResumeAI_Report_${Date.now()}.pdf`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      showToast('Report downloaded! 📄', 'success');
    } else {
      const err = await res.json();
      showToast(err.message || 'Failed to generate report.', 'error');
    }
  } catch (err) {
    showToast('Error: ' + err.message, 'error');
  }
}

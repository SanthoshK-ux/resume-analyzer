function csrfCookieValue() {
  const cookie = document.cookie.split('; ').find(item => item.startsWith('csrf_access_token='));
  return cookie ? decodeURIComponent(cookie.slice('csrf_access_token='.length)) : '';
}

function clearAuthCache() {
  ['token', 'userName', 'userEmail', 'userId'].forEach(key => localStorage.removeItem(key));
}

async function authFetch(url, options = {}) {
  const headers = new Headers(options.headers || {});
  const method = (options.method || 'GET').toUpperCase();
  if (!['GET', 'HEAD', 'OPTIONS'].includes(method)) {
    const csrfToken = csrfCookieValue();
    if (csrfToken) headers.set('X-CSRF-TOKEN', csrfToken);
  }

  const response = await fetch(url, {
    ...options,
    headers,
    credentials: 'same-origin'
  });

  if (response.status === 401) {
    clearAuthCache();
    if (window.location.pathname !== '/login') window.location.replace('/login');
    throw new Error('Session expired. Please sign in again.');
  }
  return response;
}

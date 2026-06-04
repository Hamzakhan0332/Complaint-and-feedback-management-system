// Central API Fetch Wrapper with Auth Tokens Integration

const API_BASE_URL = 'http://127.0.0.1:8000';

/**
 * Standardized client method to securely communicate with the FastAPI backend.
 * Auto-injects JWT tokens, manages Content-Type dynamically, and handles session expiries.
 */
async function apiFetch(endpoint, options = {}) {
  const token = localStorage.getItem('complaint_token');
  
  const headers = {
    ...options.headers,
  };
  
  // Inject Bearer Token if present in local state
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  
  // Check if body is a plain JS object (not FormData) and serialize it
  if (options.body && typeof options.body === 'object' && !(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(options.body);
  }
  
  const config = {
    ...options,
    headers,
  };
  
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
    
    // Automatically intercept 401 Unauthenticated and wipe tokens to prevent loops
    if (response.status === 401) {
      localStorage.removeItem('complaint_token');
      localStorage.removeItem('complaint_user');
      
      // Only redirect if not already on the login or registration pages
      const path = window.location.pathname;
      if (!path.endsWith('index.html') && !path.endsWith('register.html') && path !== '/') {
        window.location.href = '../index.html';
      }
    }
    
    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.detail || 'An error occurred during communication.');
    }
    
    // Check if the response is empty (e.g. status 204 or just empty text)
    const text = await response.text();
    return text ? JSON.parse(text) : {};
  } catch (error) {
    console.error(`[API ERROR] Endpoint: ${endpoint} failed.`, error);
    throw error;
  }
}

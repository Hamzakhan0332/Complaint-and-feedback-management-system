// Authentication & Authorization Services

/**
 * Executes a login payload exchange. Saves state details and triggers visual landing routers.
 */
async function loginUser(email, password) {
  try {
    const data = await apiFetch('/api/auth/login', {
      method: 'POST',
      body: { email, password }
    });
    
    localStorage.setItem('complaint_token', data.access_token);
    
    // Load active profile immediately
    const user = await apiFetch('/api/auth/me');
    localStorage.setItem('complaint_user', JSON.stringify(user));
    
    showToast('Success', `Welcome, ${user.name}! Authenticated successfully.`, 'success');
    
    // Redirect to respective dash panel
    setTimeout(() => {
      redirectUser(user.role);
    }, 1200);
  } catch (error) {
    showToast('Authentication Failed', error.message, 'danger');
  }
}

/**
 * Submits citizen registration payload.
 */
async function registerUser(name, email, password, role = 'citizen') {
  try {
    await apiFetch('/api/auth/register', {
      method: 'POST',
      body: { name, email, password, role }
    });
    
    showToast('Registration Successful', 'Your account has been created. Please sign in.', 'success');
    
    setTimeout(() => {
      window.location.href = './index.html';
    }, 1500);
  } catch (error) {
    showToast('Registration Failed', error.message, 'danger');
  }
}

/**
 * Triggers session termination and handles visual page wipes.
 */
function logoutUser() {
  // Try calling stateless backend logout endpoint silently
  apiFetch('/api/auth/logout', { method: 'POST' }).catch(() => {});
  
  localStorage.removeItem('complaint_token');
  localStorage.removeItem('complaint_user');
  
  showToast('Logged Out', 'Successfully signed out. Redirecting...', 'info');
  
  setTimeout(() => {
    const depth = window.location.pathname.includes('/citizen/') || 
                  window.location.pathname.includes('/staff/') || 
                  window.location.pathname.includes('/admin/') ? '../' : './';
    window.location.href = `${depth}index.html`;
  }, 1000);
}

/**
 * Visual directory mapper.
 */
function redirectUser(role) {
  if (role === 'admin') {
    window.location.href = 'admin/dashboard.html';
  } else if (role === 'staff') {
    window.location.href = 'staff/dashboard.html';
  } else {
    window.location.href = 'citizen/dashboard.html';
  }
}

/**
 * Evaluates route security by matching directories to user context.
 */
function checkRoutePermission() {
  const token = localStorage.getItem('complaint_token');
  const userStr = localStorage.getItem('complaint_user');
  
  const depth = window.location.pathname.includes('/citizen/') || 
                window.location.pathname.includes('/staff/') || 
                window.location.pathname.includes('/admin/') ? '../' : './';
  
  if (!token || !userStr) {
    window.location.href = `${depth}index.html`;
    return;
  }
  
  const user = JSON.parse(userStr);
  const path = window.location.pathname;
  
  // Enforce role limitations strictly
  if (path.includes('/admin/') && user.role !== 'admin') {
    window.location.href = `${depth}citizen/dashboard.html`;
    return;
  }
  
  if (path.includes('/staff/') && user.role !== 'staff' && user.role !== 'admin') {
    window.location.href = `${depth}citizen/dashboard.html`;
    return;
  }
  
  // Render user contextual parameters across dashboards
  const userNameEl = document.getElementById('user-display-name');
  if (userNameEl) userNameEl.textContent = user.name;
  
  const userRoleEl = document.getElementById('user-display-role');
  if (userRoleEl) {
    userRoleEl.textContent = user.role;
    userRoleEl.className = `user-role ${user.role}`;
  }
}

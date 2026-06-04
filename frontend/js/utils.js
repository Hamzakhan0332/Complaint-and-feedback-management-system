// Common UI & Layout Helper Utilities

/**
 * Renders a premium, animated glassmorphic Toast notification on the bottom-right viewport.
 * Avoids heavy dependency wrappers to keep load speeds blazing fast.
 */
function showToast(title, message, type = 'success') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.style.position = 'fixed';
    container.style.bottom = '24px';
    container.style.right = '24px';
    container.style.zIndex = '99999';
    container.style.display = 'flex';
    container.style.flexDirection = 'column';
    container.style.gap = '12px';
    document.body.appendChild(container);
  }
  
  const toast = document.createElement('div');
  toast.className = 'glass-panel animate-fade';
  toast.style.padding = '14px 20px';
  toast.style.borderRadius = 'var(--radius-md)';
  toast.style.minWidth = '300px';
  toast.style.maxWidth = '420px';
  toast.style.display = 'flex';
  toast.style.flexDirection = 'column';
  toast.style.gap = '4px';
  toast.style.boxShadow = 'var(--shadow-lg)';
  toast.style.border = '1px solid var(--border-glass)';
  toast.style.borderLeft = '6px solid var(--primary)';
  
  // Custom theme markers
  if (type === 'success') {
    toast.style.borderLeftColor = 'var(--secondary)';
  } else if (type === 'warning') {
    toast.style.borderLeftColor = 'var(--warning)';
  } else if (type === 'danger') {
    toast.style.borderLeftColor = 'var(--danger)';
  } else if (type === 'info') {
    toast.style.borderLeftColor = 'var(--info)';
  }
  
  const header = document.createElement('div');
  header.style.fontWeight = '700';
  header.style.fontSize = '0.95rem';
  header.style.color = '#ffffff';
  header.textContent = title;
  
  const body = document.createElement('div');
  body.style.fontSize = '0.85rem';
  body.style.color = 'var(--text-secondary)';
  body.textContent = message;
  
  toast.appendChild(header);
  toast.appendChild(body);
  container.appendChild(toast);
  
  // Transition out
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(15px)';
    toast.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
    setTimeout(() => {
      toast.remove();
    }, 400);
  }, 4000);
}

/**
 * Contextual Time formatter.
 */
function formatDate(isoString) {
  if (!isoString) return 'N/A';
  const date = new Date(isoString);
  if (isNaN(date.getTime())) return 'N/A';
  
  return date.toLocaleDateString(undefined, { 
    year: 'numeric', 
    month: 'short', 
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}

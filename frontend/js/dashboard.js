// Dashboard Statistics, Analytics, & Charts Manager (using Chart.js)

/**
 * Loads high-level count metrics and populates summary cards.
 */
async function loadDashboardStats() {
  try {
    const stats = await apiFetch('/api/dashboard/stats');
    
    // Target element bindings (with defensive exists check)
    const totalEl = document.getElementById('stats-total');
    if (totalEl) totalEl.textContent = stats.total;
    
    const pendingEl = document.getElementById('stats-pending');
    if (pendingEl) pendingEl.textContent = stats.pending;
    
    const resolvedEl = document.getElementById('stats-resolved');
    if (resolvedEl) resolvedEl.textContent = stats.resolved;
    
    const rejectedEl = document.getElementById('stats-rejected');
    if (rejectedEl) rejectedEl.textContent = stats.rejected;
    
  } catch (error) {
    showToast('Failed to Load Aggregates', error.message, 'danger');
  }
}

/**
 * Renders a premium horizontal or vertical bar chart plotting tickets per category.
 */
async function renderCategoryChart(canvasId) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  
  try {
    const data = await apiFetch('/api/dashboard/by-category');
    const labels = data.map(item => item.category);
    const counts = data.map(item => item.count);
    
    const ctx = canvas.getContext('2d');
    new Chart(ctx, {
      type: 'bar',
      data: {
        labels: labels,
        datasets: [{
          label: 'Complaints Volume',
          data: counts,
          backgroundColor: 'rgba(59, 130, 246, 0.45)',
          borderColor: '#3b82f6',
          borderWidth: 2,
          borderRadius: 8,
          hoverBackgroundColor: 'rgba(59, 130, 246, 0.75)',
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            padding: 12,
            backgroundColor: '#111827',
            titleFont: { family: 'Outfit', size: 14, weight: 'bold' },
            bodyFont: { family: 'Outfit', size: 13 },
            borderColor: 'rgba(255,255,255,0.08)',
            borderWidth: 1,
          }
        },
        scales: {
          x: {
            grid: { color: 'rgba(255, 255, 255, 0.03)' },
            ticks: { color: '#9ca3af', font: { family: 'Outfit' } }
          },
          y: {
            grid: { color: 'rgba(255, 255, 255, 0.03)' },
            ticks: { color: '#9ca3af', font: { family: 'Outfit' }, stepSize: 1 },
            beginAtZero: true
          }
        }
      }
    });
  } catch (error) {
    console.error('Failed to render category chart', error);
  }
}

/**
 * Renders a sleek glass-morphic Doughnut chart for ticket status lifecycle share.
 */
async function renderStatusChart(canvasId) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  
  try {
    const data = await apiFetch('/api/dashboard/by-status');
    const labels = data.map(item => item.status.replace('_', ' ').toUpperCase());
    const counts = data.map(item => item.count);
    
    // Preset matching color palettes
    const statusColors = {
      'SUBMITTED': 'rgba(59, 130, 246, 0.7)',
      'UNDER REVIEW': 'rgba(139, 92, 246, 0.7)',
      'ASSIGNED': 'rgba(245, 158, 11, 0.7)',
      'IN PROGRESS': 'rgba(6, 182, 212, 0.7)',
      'RESOLVED': 'rgba(16, 185, 129, 0.7)',
      'REJECTED': 'rgba(239, 68, 68, 0.7)'
    };
    
    const backgroundColors = labels.map(label => statusColors[label] || 'rgba(107, 114, 128, 0.7)');
    
    const ctx = canvas.getContext('2d');
    new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: labels,
        datasets: [{
          data: counts,
          backgroundColor: backgroundColors,
          borderColor: '#111827',
          borderWidth: 3,
          hoverOffset: 10
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              color: '#9ca3af',
              font: { family: 'Outfit', size: 11, weight: '500' },
              padding: 15
            }
          },
          tooltip: {
            padding: 12,
            backgroundColor: '#111827',
            titleFont: { family: 'Outfit', size: 14, weight: 'bold' },
            bodyFont: { family: 'Outfit', size: 13 },
            borderColor: 'rgba(255,255,255,0.08)',
            borderWidth: 1
          }
        },
        cutout: '70%'
      }
    });
  } catch (error) {
    console.error('Failed to render status chart', error);
  }
}

/**
 * Loads the 10 most recent complaints to display inside an admin dashboard feed.
 */
async function loadRecentComplaintsList(listContainerId) {
  const container = document.getElementById(listContainerId);
  if (!container) return;
  
  container.innerHTML = '<p style="color: var(--text-muted); text-align: center; padding: 1.5rem;">Loading recent activity logs...</p>';
  
  try {
    const complaints = await apiFetch('/api/dashboard/recent');
    
    if (complaints.length === 0) {
      container.innerHTML = '<p style="color: var(--text-muted); text-align: center; padding: 1.5rem;">No recent tickets submitted.</p>';
      return;
    }
    
    container.innerHTML = '';
    
    complaints.forEach(ticket => {
      const item = document.createElement('div');
      item.style.display = 'flex';
      item.style.alignItems = 'center';
      item.style.justifyContent = 'space-between';
      item.style.padding = '0.9rem 1.15rem';
      item.style.background = 'rgba(255,255,255,0.01)';
      item.style.border = '1px solid var(--border-glass)';
      item.style.borderRadius = 'var(--radius-md)';
      item.style.marginBottom = '0.75rem';
      item.style.transition = 'var(--transition)';
      
      item.addEventListener('mouseenter', () => {
        item.style.background = 'rgba(255,255,255,0.03)';
        item.style.borderColor = 'rgba(255,255,255,0.15)';
      });
      item.addEventListener('mouseleave', () => {
        item.style.background = 'rgba(255,255,255,0.01)';
        item.style.borderColor = 'var(--border-glass)';
      });
      
      const leftPart = `
        <div style="display: flex; flex-direction: column; gap: 2px;">
          <a href="../citizen/track.html?id=${ticket.id}" style="font-weight: 600; font-size: 0.925rem; color: #ffffff; text-decoration: none;">
            ${ticket.title}
          </a>
          <span style="font-size: 0.75rem; color: var(--text-muted);">
            Ticket #${ticket.id} &bull; Submitted ${formatDate(ticket.created_at)}
          </span>
        </div>`;
      
      const rightPart = `
        <div>
          <span class="status-badge ${ticket.status}">${ticket.status.replace('_', ' ')}</span>
        </div>`;
      
      item.innerHTML = `${leftPart}${rightPart}`;
      container.appendChild(item);
    });
  } catch (error) {
    container.innerHTML = `<p style="color: var(--danger); text-align: center;">Error loading feed: ${error.message}</p>`;
  }
}

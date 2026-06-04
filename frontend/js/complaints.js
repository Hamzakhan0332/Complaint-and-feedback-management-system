// Complaints Operations and Form Handlers

/**
 * Loads all active categories into a target <select> dropdown element.
 */
async function loadCategories(selectElementId) {
  const selectEl = document.getElementById(selectElementId);
  if (!selectEl) return;
  
  try {
    const categories = await apiFetch('/api/admin/categories');
    selectEl.innerHTML = '<option value="" disabled selected>Select Complaint Category</option>';
    
    categories.forEach(cat => {
      const option = document.createElement('option');
      option.value = cat.id;
      option.textContent = cat.name;
      selectEl.appendChild(option);
    });
  } catch (error) {
    showToast('Failed to Load Categories', error.message, 'danger');
  }
}

/**
 * Handles multipart FormData submissions for new complaints (supporting files).
 */
async function submitComplaint(event) {
  event.preventDefault();
  
  const form = event.target;
  const formData = new FormData(form);
  
  const title = formData.get('title');
  const description = formData.get('description');
  const category_id = formData.get('category_id');
  
  if (!title || !description || !category_id) {
    showToast('Validation Error', 'Please complete all required fields.', 'warning');
    return;
  }
  
  const submitBtn = form.querySelector('button[type="submit"]');
  const originalText = submitBtn.textContent;
  submitBtn.disabled = true;
  submitBtn.textContent = 'Submitting Ticket...';
  
  try {
    await apiFetch('/api/complaints/', {
      method: 'POST',
      body: formData // Passing Raw FormData; apiFetch handles boundary signatures
    });
    
    showToast('Complaint Submitted', 'Your ticket has been logged successfully.', 'success');
    
    setTimeout(() => {
      window.location.href = 'dashboard.html';
    }, 1500);
  } catch (error) {
    showToast('Submission Failed', error.message, 'danger');
    submitBtn.disabled = false;
    submitBtn.textContent = originalText;
  }
}

/**
 * Queries the list of complaints and renders them inside a dynamic data table.
 */
async function loadComplaintsTable(tbodyId, roleFilter = 'citizen') {
  const tbody = document.getElementById(tbodyId);
  if (!tbody) return;
  
  tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: var(--text-muted);">Loading complaints records...</td></tr>';
  
  try {
    const complaints = await apiFetch('/api/complaints/');
    
    if (complaints.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: var(--text-muted); padding: 2rem;">No complaint records found.</td></tr>';
      return;
    }
    
    tbody.innerHTML = '';
    
    complaints.forEach(ticket => {
      const tr = document.createElement('tr');
      
      const idCol = `<td>#${ticket.id}</td>`;
      const titleCol = `<td style="font-weight: 500; max-width: 250px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${ticket.title}</td>`;
      const catCol = `<td>${ticket.category ? ticket.category.name : 'Unassigned'}</td>`;
      const statusCol = `<td><span class="status-badge ${ticket.status}">${ticket.status.replace('_', ' ')}</span></td>`;
      const dateCol = `<td>${formatDate(ticket.created_at)}</td>`;
      
      let actionCol = '';
      if (roleFilter === 'citizen') {
        actionCol = `
          <td>
            <a href="track.html?id=${ticket.id}" class="btn btn-secondary" style="padding: 0.35rem 0.75rem; font-size: 0.8rem;">
              Track
            </a>
          </td>`;
      } else if (roleFilter === 'staff') {
        actionCol = `
          <td>
            <a href="resolve.html?id=${ticket.id}" class="btn btn-primary" style="padding: 0.35rem 0.75rem; font-size: 0.8rem;">
              Inspect & Resolve
            </a>
          </td>`;
      } else if (roleFilter === 'admin') {
        actionCol = `
          <td>
            <div style="display: flex; gap: 0.5rem;">
              <button onclick="openAssignmentModal(${ticket.id}, '${ticket.title}')" class="btn btn-primary" style="padding: 0.35rem 0.75rem; font-size: 0.8rem;">
                Assign Staff
              </button>
              <button onclick="triggerDeleteComplaint(${ticket.id})" class="btn btn-secondary" style="padding: 0.35rem 0.75rem; font-size: 0.8rem; color: var(--danger); border-color: rgba(239,68,68,0.2);">
                Delete
              </button>
            </div>
          </td>`;
      }
      
      tr.innerHTML = `${idCol}${titleCol}${catCol}${statusCol}${dateCol}${actionCol}`;
      tbody.appendChild(tr);
    });
  } catch (error) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align: center; color: var(--danger);">Failed to load tickets: ${error.message}</td></tr>`;
    showToast('Failed to Load Complaints', error.message, 'danger');
  }
}

/**
 * Fetches and displays a full deep-relational ticket detail view, mapping timelines and comments.
 */
async function loadComplaintDetails(complaintId, roleContext = 'citizen') {
  try {
    const ticket = await apiFetch(`/api/complaints/${complaintId}`);
    
    // Bind main text fields
    document.getElementById('ticket-id').textContent = `#${ticket.id}`;
    document.getElementById('ticket-title').textContent = ticket.title;
    document.getElementById('ticket-description').textContent = ticket.description;
    document.getElementById('ticket-category').textContent = ticket.category ? ticket.category.name : 'Unassigned';
    document.getElementById('ticket-date').textContent = formatDate(ticket.created_at);
    
    const statusBadge = document.getElementById('ticket-status');
    statusBadge.textContent = ticket.status.replace('_', ' ');
    statusBadge.className = `status-badge ${ticket.status}`;
    
    // Bind Assignee Details if present
    const assigneeNameEl = document.getElementById('ticket-assignee-name');
    if (assigneeNameEl) {
      assigneeNameEl.textContent = ticket.assignee ? ticket.assignee.name : 'Pending Assignment';
    }
    
    // Bind Evidence Attachment
    const attachmentEl = document.getElementById('ticket-attachment-box');
    if (attachmentEl) {
      if (ticket.attachments && ticket.attachments.length > 0) {
        const file = ticket.attachments[0];
        attachmentEl.innerHTML = `
          <div class="glass-panel" style="padding: 1rem; display: flex; align-items: center; justify-content: space-between; border-radius: var(--radius-md);">
            <div style="display: flex; align-items: center; gap: 0.75rem;">
              <span style="font-size: 1.5rem;">📄</span>
              <div>
                <div style="font-weight: 500; font-size: 0.9rem;">${file.file_name}</div>
                <div style="font-size: 0.75rem; color: var(--text-secondary);">Uploaded on ${formatDate(file.uploaded_at)}</div>
              </div>
            </div>
            <a href="http://127.0.0.1:8000/${file.file_path}" target="_blank" class="btn btn-secondary" style="padding: 0.35rem 0.75rem; font-size: 0.8rem;">
              Download / Open
            </a>
          </div>`;
      } else {
        attachmentEl.innerHTML = '<p style="color: var(--text-muted); font-size: 0.9rem; font-style: italic;">No documents or evidence attached to this ticket.</p>';
      }
    }
    
    // Render Comments Thread
    const commentsBox = document.getElementById('comments-thread');
    if (commentsBox) {
      if (ticket.comments.length === 0) {
        commentsBox.innerHTML = '<p style="color: var(--text-muted); font-size: 0.9rem; font-style: italic; text-align: center; padding: 1.5rem;">No remarks or clarifications posted yet.</p>';
      } else {
        commentsBox.innerHTML = '';
        ticket.comments.forEach(comment => {
          const wrapper = document.createElement('div');
          wrapper.style.display = 'flex';
          wrapper.style.flexDirection = 'column';
          wrapper.style.gap = '4px';
          wrapper.style.padding = '0.75rem 1rem';
          wrapper.style.borderRadius = 'var(--radius-md)';
          wrapper.style.background = 'rgba(255, 255, 255, 0.02)';
          wrapper.style.border = '1px solid var(--border-glass)';
          wrapper.style.marginBottom = '1rem';
          
          const header = document.createElement('div');
          header.style.display = 'flex';
          header.style.justifyContent = 'space-between';
          header.style.fontSize = '0.8rem';
          header.style.fontWeight = '600';
          
          const author = `<span style="color: var(--primary);">${comment.user.name} (${comment.user.role.toUpperCase()})</span>`;
          const time = `<span style="color: var(--text-muted);">${formatDate(comment.created_at)}</span>`;
          
          header.innerHTML = `${author}${time}`;
          
          const msg = document.createElement('div');
          msg.style.fontSize = '0.9rem';
          msg.style.marginTop = '4px';
          msg.style.whiteSpace = 'pre-wrap';
          msg.textContent = comment.message;
          
          wrapper.appendChild(header);
          wrapper.appendChild(msg);
          commentsBox.appendChild(wrapper);
        });
      }
    }
    
    // Render Status Progress Timeline
    renderStatusTimeline(ticket.status_logs, ticket.status);
    
  } catch (error) {
    showToast('Failed to Load Ticket Details', error.message, 'danger');
  }
}

/**
 * Builds the interactive visual progress bar with completed steps highlighted.
 */
function renderStatusTimeline(logs, currentStatus) {
  const timelineEl = document.getElementById('status-timeline');
  if (!timelineEl) return;
  
  timelineEl.innerHTML = '';
  
  if (!logs || logs.length === 0) {
    timelineEl.innerHTML = '<p style="color: var(--text-muted); font-style: italic;">No audit trail recorded.</p>';
    return;
  }
  
  // Sort logs chronologically
  logs.sort((a, b) => new Date(a.changed_at) - new Date(b.changed_at));
  
  logs.forEach(log => {
    const item = document.createElement('div');
    item.className = 'timeline-item';
    
    const dot = document.createElement('div');
    dot.className = `timeline-dot active`;
    if (log.new_status === 'resolved') dot.className = 'timeline-dot resolved';
    if (log.new_status === 'rejected') dot.className = 'timeline-dot rejected';
    
    const content = document.createElement('div');
    content.className = 'timeline-content';
    
    const title = `<div style="font-weight: 600; font-size: 0.9rem;">Status changed to "${log.new_status.toUpperCase().replace('_', ' ')}"</div>`;
    const details = `<div style="font-size: 0.8rem; color: var(--text-secondary); margin-top: 2px;">Updated by ${log.changer.name} (${log.changer.role.toUpperCase()})</div>`;
    const time = `<div class="timeline-time" style="margin-top: 4px;">${formatDate(log.changed_at)}</div>`;
    
    content.innerHTML = `${title}${details}${time}`;
    item.appendChild(dot);
    item.appendChild(content);
    timelineEl.appendChild(item);
  });
}

/**
 * Submits a new comment text remark.
 */
async function submitComment(event, complaintId, inputId) {
  event.preventDefault();
  
  const input = document.getElementById(inputId);
  const message = input.value.trim();
  
  if (!message) return;
  
  try {
    await apiFetch(`/api/complaints/${complaintId}/comment`, {
      method: 'POST',
      body: { message }
    });
    
    showToast('Remark Saved', 'Your comment has been added successfully.', 'success');
    input.value = '';
    
    // Reload ticket details
    loadComplaintDetails(complaintId);
  } catch (error) {
    showToast('Failed to Add Comment', error.message, 'danger');
  }
}

/**
 * Updates a complaint's ticket status (Staff / Admin).
 */
async function submitStatusResolution(event, complaintId, selectId) {
  event.preventDefault();
  
  const select = document.getElementById(selectId);
  const statusValue = select.value;
  
  if (!statusValue) {
    showToast('Validation Error', 'Please select a status value.', 'warning');
    return;
  }
  
  try {
    await apiFetch(`/api/complaints/${complaintId}/status`, {
      method: 'PUT',
      body: { status: statusValue }
    });
    
    showToast('Status Updated', `Ticket status set to ${statusValue.toUpperCase().replace('_', ' ')}.`, 'success');
    
    setTimeout(() => {
      window.location.href = 'dashboard.html';
    }, 1200);
  } catch (error) {
    showToast('Failed to Update Status', error.message, 'danger');
  }
}

/**
 * Submits staff assignments (Admin Only).
 */
async function assignStaffMember(complaintId, staffUserId) {
  try {
    await apiFetch(`/api/admin/complaints/${complaintId}/assign`, {
      method: 'PUT',
      body: { assigned_to: parseInt(staffUserId) }
    });
    
    showToast('Staff Assigned', 'Ticket assigned and status updated to ASSIGNED.', 'success');
    closeAssignmentModal();
    loadComplaintsTable('admin-complaints-table', 'admin');
  } catch (error) {
    showToast('Assignment Failed', error.message, 'danger');
  }
}

/**
 * Deletes a complaint (Admin Only).
 */
async function triggerDeleteComplaint(complaintId) {
  if (!confirm(`Are you absolutely sure you want to delete complaint ticket #${complaintId}? This action is irreversible.`)) {
    return;
  }
  
  try {
    await apiFetch(`/api/complaints/${complaintId}`, {
      method: 'DELETE'
    });
    
    showToast('Ticket Deleted', `Complaint #${complaintId} has been purged.`, 'success');
    loadComplaintsTable('admin-complaints-table', 'admin');
  } catch (error) {
    showToast('Purge Failed', error.message, 'danger');
  }
}

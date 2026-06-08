// ============ POST INTERACTIONS ============
function likePost(postId) {
    fetch(`/api/posts/${postId}/like`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        const likeButton = document.querySelector(`button[data-post-id="${postId}"]`);
        const likeText = likeButton.querySelector('.like-text');
        const likeIcon = likeButton.querySelector('.like-icon');
        
        if (data.liked) {
            likeButton.classList.add('liked');
            likeText.textContent = 'Unlike';
        } else {
            likeButton.classList.remove('liked');
            likeText.textContent = 'Like';
        }
        likeButton.querySelector('.likes-count').textContent = `(${data.likes_count})`;
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to update like status');
    });
}

function deletePost(postId) {
    if (!confirm('Are you sure you want to delete this post?')) {
        return;
    }
    
    fetch(`/api/posts/${postId}/delete`, {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        window.location.reload();
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to delete post');
    });
}

// ============ COMMENTS ============
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

function toggleComments(event, postId) {
    event.preventDefault();
    const commentsSection = document.getElementById(`comments-${postId}`);
    if (!commentsSection) return;
    const wasHidden = commentsSection.classList.contains('is-hidden');
    commentsSection.classList.toggle('is-hidden');
    if (wasHidden) loadComments(postId);
}

function loadComments(postId) {
    fetch(`/api/posts/${postId}/comments`)
        .then(response => response.json())
        .then(comments => {
            const commentsList = document.getElementById(`comments-list-${postId}`);
            if (Array.isArray(comments)) {
                commentsList.innerHTML = comments.map(comment => `
                    <div class="comment">
                        <div class="comment-header">
                            <span class="comment-author">${comment.username}</span>
                            <span class="comment-time">${formatDate(comment.created_at)}</span>
                        </div>
                        <div class="comment-content">${comment.content}</div>
                    </div>
                `).join('');
            }
        })
        .catch(error => {
            console.error('Error loading comments:', error);
        });
}

function submitComment(event, postId) {
    event.preventDefault();
    const form = event.target;
    const content = form.querySelector('textarea').value;
    
    if (!content.trim()) {
        return;
    }
    
    fetch(`/api/posts/${postId}/comments`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ content })
    })
    .then(response => {
        if (response.ok) {
            form.reset();
            loadComments(postId);
        } else {
            console.error('Error posting comment:', response.statusText);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to post comment');
    });
}

// ============ USER INTERACTIONS ============
function connectWithUser(userId) {
    fetch(`/api/connections/${userId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        // Update any buttons associated with this user
        const buttons = document.querySelectorAll(`button[data-user-id="${userId}"], #connect-btn`);
        buttons.forEach(button => {
            if (data.status === 'connected' || data.status === 'already_connected') {
                button.textContent = 'Connected';
                button.classList.add('connected');
                button.disabled = true;
            }
        });
        location.reload();
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to connect with user');
    });
}

function disconnectFromUser(userId) {
    if (confirm('Are you sure you want to disconnect from this user?')) {
        fetch(`/api/connections/${userId}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'disconnected') {
                location.reload();
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Failed to disconnect from user');
        });
    }
}

function sendMessage(userId) {
    alert('Message feature coming soon!');
}

function toggleEditProfile() {
    const modal = document.getElementById('edit-profile-modal');
    if (modal) {
        modal.classList.toggle('is-hidden');
        console.log('toggleEditProfile called, modal is-hidden:', modal.classList.contains('is-hidden'));
    } else {
        console.error('edit-profile-modal not found');
    }
}

function toggleApiSettings() {
    const modal = document.getElementById('api-settings-modal');
    if (modal) {
        modal.classList.toggle('is-hidden');
        console.log('toggleApiSettings called, modal is-hidden:', modal.classList.contains('is-hidden'));
    } else {
        console.error('api-settings-modal not found');
    }
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        alert('API key copied to clipboard!');
    }).catch(function(err) {
        alert('Failed to copy to clipboard');
    });
}

function submitEditProfile(event, userId) {
    event.preventDefault();
    
    const bio = document.getElementById('bio').value;
    
    fetch(`/api/users/${userId}/update`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded'
        },
        body: 'bio=' + encodeURIComponent(bio)
    })
    .then(response => response.json())
    .then(data => {
        console.log('Response:', data);
        if (data.status === 'updated' || !data.error) {
            alert('Profile updated successfully!');
            toggleEditProfile();
            // Reload page to show updated bio
            setTimeout(() => window.location.reload(), 500);
        } else {
            alert(`Error: ${data.error || 'Failed to update profile'}`);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to update profile: ' + error.message);
    });
}

function downloadData() {
    const userId = new URLSearchParams(window.location.search).get('id');
    window.location.href = `/api/export?user_id=${userId}`;
}

// ============ INITIALIZATION ============
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    const message = urlParams.get('message');
    if (message) {
        const container = document.getElementById('message-container');
        if (container) {
            container.innerHTML = message;
        }
    }

    // File upload drag and drop
    const fileInput = document.getElementById('file-upload');
    if (fileInput) {
        fileInput.addEventListener('change', handleFileSelect);
    }

    // Modal close on outside click
    window.addEventListener('click', function(event) {
        const modal = document.getElementById('edit-profile-modal');
        if (modal && event.target === modal) {
            modal.classList.add('is-hidden');
        }
    });

    // Initialize interactive elements
    initializeUI();
});

function handleFileSelect(e) {
    const file = e.target.files[0];
    const reader = new FileReader();
    reader.onload = function(e) {
        const preview = document.getElementById('upload-preview');
        if (preview) {
            preview.src = e.target.result;
            preview.classList.remove('is-hidden');
        }
    };
    reader.readAsDataURL(file);
}

// ============ UTILITY FUNCTIONS ============
function initializeUI() {
    // Add smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });

    // Weak form validation (Vulnerability: easily bypassable)
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const password = form.querySelector('input[type="password"]');
            if (password && password.value.length < 1) {
                alert('Please enter a password');
                e.preventDefault();
            }
        });
    });
}

// ============ API HELPERS  ============
function makeAPIRequest(endpoint, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        }
    };
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    return fetch(endpoint, options).then(response => response.json());
}

function saveAPIKey(key) {
    localStorage.setItem('api_key', key);
}

function getAPIKey() {
    return localStorage.getItem('api_key');
}


// ============ DEBUGGING ============
function logAppInfo() {
    console.log('App Debug Info:');
    console.log('Current User ID:', new URLSearchParams(window.location.search).get('id'));
    console.log('Session Data:', document.cookie);
    console.log('Page URL:', window.location.href);
}

// ============ FILE UPLOAD ENHANCEMENT ============
document.addEventListener('DOMContentLoaded', function() {
    // Initialize upload areas for all forms (dashboard, feed, etc.)
    initializeUploadArea('dashboard');
    initializeUploadArea('feed');
    initializeUploadArea('profile');
});

function initializeUploadArea(formType) {
    const fileInput = document.getElementById(`file-upload-${formType}`);
    const uploadBtn = document.getElementById(`upload-btn-${formType}`);
    const uploadContainer = document.querySelector(`.upload-container`);
    
    if (!fileInput) return;
    
    // File input change handler
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            updateFileDisplay(e.target.files[0], formType);
        }
    });
    
    // Drag and drop functionality on the form container
    if (uploadContainer) {
        uploadContainer.addEventListener('dragover', (e) => {
            e.preventDefault();
            e.stopPropagation();
            uploadContainer.classList.add('dragover');
        });
        
        uploadContainer.addEventListener('dragleave', (e) => {
            e.preventDefault();
            e.stopPropagation();
            uploadContainer.classList.remove('dragover');
        });
        
        uploadContainer.addEventListener('drop', (e) => {
            e.preventDefault();
            e.stopPropagation();
            uploadContainer.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0 && files[0].type.startsWith('image/')) {
                fileInput.files = files;
                updateFileDisplay(files[0], formType);
            }
        });
    }
}

function updateFileDisplay(file, formType = 'dashboard') {
    const fileInfo = document.getElementById(`file-info-${formType}`);
    const fileName = document.getElementById(`file-name-${formType}`);
    const fileSize = document.getElementById(`file-size-${formType}`);
    const preview = document.getElementById(`upload-preview-${formType}`);
    
    if (fileInfo && fileName && fileSize) {
        // Update file info display
        fileName.textContent = file.name;
        fileSize.textContent = formatFileSize(file.size);
        fileInfo.classList.remove('is-hidden');
        
        // Show image preview if it's an image
        if (file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = (e) => {
                preview.src = e.target.result;
                preview.classList.remove('is-hidden');
            };
            reader.readAsDataURL(file);
        } else {
            preview.classList.add('is-hidden');
        }
    }
}

function clearFileUpload(formType = 'dashboard') {
    const fileInput = document.getElementById(`file-upload-${formType}`);
    const fileInfo = document.getElementById(`file-info-${formType}`);
    const preview = document.getElementById(`upload-preview-${formType}`);
    
    if (fileInput) fileInput.value = '';
    if (fileInfo) fileInfo.classList.add('is-hidden');
    if (preview) preview.classList.add('is-hidden');
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}

// ============ PROFILE PHOTO UPLOAD ============
function uploadProfilePhoto(fileInput) {
    if (!fileInput.files || fileInput.files.length === 0) return;
    
    const file = fileInput.files[0];
    
    // Get user ID from data attribute or URL parameter
    let userId = document.querySelector('.profile-avatar-wrapper')?.getAttribute('data-user-id');
    
    if (!userId) {
        const urlParams = new URLSearchParams(window.location.search);
        userId = urlParams.get('id');
    }
    
    if (!userId) {
        alert('Error: Could not determine user ID');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    // Show loading state
    const avatar = document.getElementById('profile-avatar');
    const editBtn = document.querySelector('.profile-avatar-edit');
    if (editBtn) editBtn.classList.add('is-loading');
    
    fetch(`/api/users/${userId}/upload-photo`, {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update avatar image with cache buster
            if (avatar) {
                avatar.src = `/static/${data.photo_path}?t=${Date.now()}`;
            }
            // Reset file input
            fileInput.value = '';
            alert('Profile photo updated successfully!');
        } else {
            alert(`Error: ${data.error}`);
        }
        if (editBtn) editBtn.classList.remove('is-loading');
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to upload profile photo');
        if (editBtn) editBtn.classList.remove('is-loading');
    });
}

// ============ BACKGROUND PHOTO UPLOAD ============
function uploadBackgroundPhoto(fileInput) {
    if (!fileInput.files || fileInput.files.length === 0) return;
    
    const file = fileInput.files[0];
    
    // Get user ID from data attribute or URL parameter
    let userId = document.querySelector('.profile-avatar-wrapper')?.getAttribute('data-user-id');
    
    if (!userId) {
        const urlParams = new URLSearchParams(window.location.search);
        userId = urlParams.get('id');
    }
    
    if (!userId) {
        alert('Error: Could not determine user ID');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    // Show loading state
    const banner = document.querySelector('.profile-banner');
    const editBtn = document.querySelector('.banner-edit-btn');
    if (editBtn) editBtn.classList.add('is-loading');
    
    fetch(`/api/users/${userId}/upload-background`, {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update banner background image with cache buster
            if (banner) {
                banner.style.backgroundImage = `url('/static/${data.photo_path}?t=${Date.now()}')`;
                banner.classList.add('custom-banner');
                banner.classList.remove('gradient-banner');
            }
            // Reset file input
            fileInput.value = '';
            alert('Background photo updated successfully!');
        } else {
            alert(`Error: ${data.error}`);
        }
        if (editBtn) editBtn.classList.remove('is-loading');
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to upload background photo');
        if (editBtn) editBtn.classList.remove('is-loading');
    });
}

// ============ AUTO-GROW TEXTAREA ============
function autoGrowTextarea(textarea) {
    textarea.style.height = 'auto';
    textarea.style.height = textarea.scrollHeight + 'px';
}

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all textareas with auto-grow (only those opting-in with `.auto-grow`)
    const textareas = document.querySelectorAll('textarea.auto-grow');
    textareas.forEach(textarea => {
        // Set initial height
        autoGrowTextarea(textarea);
        // Add event listener for input
        textarea.addEventListener('input', function() {
            autoGrowTextarea(this);
        });
    });
});

// ============ API DOCS NAVIGATION ============
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.docs-section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Remove active class from all tabs
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Show selected section
    document.getElementById(sectionId).classList.add('active');
    
    // Add active class to clicked tab
    if (event && event.target) {
        event.target.classList.add('active');
    }
    
    // Scroll to top
    window.scrollTo(0, 0);
}

// ============ PROFILE BACKUP & RESTORE ============
function backupProfile() {
    fetch('/api/backup-profile')
        .then(response => response.blob())
        .then(blob => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `profile_backup_${Date.now()}.pkl`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            alert('Profile backed up successfully!');
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Failed to backup profile');
        });
}

function toggleImportModal() {
    const modal = document.getElementById('import-profile-modal');
    if (modal) {
        modal.classList.toggle('is-hidden');
    }
}

function submitImport() {
    const fileInput = document.getElementById('import-file');
    const file = fileInput.files[0];
    
    if (!file) {
        alert('Please select a file');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    // Determine import endpoint based on file type
    const endpoint = file.name.endsWith('.pkl') ? '/api/restore-profile' : '/api/import-profile-data';
    
    fetch(endpoint, {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.status || data.status === 'Profile imported successfully') {
            alert(`Import successful! ${data.vulnerability_note || ''}`);
            toggleImportModal();
            setTimeout(() => window.location.reload(), 500);
        } else {
            alert(`Error: ${data.error || 'Import failed'}`);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Import failed');
    });
}

// ============ BIO TEMPLATE PREVIEW ============
function updateBioPreview() {
    const bioText = document.getElementById('bio').value;
    const previewSection = document.getElementById('bio-preview');
    const previewText = document.getElementById('bio-preview-text');
    
    if (bioText.includes('{{') || bioText.includes('{username}')) {
        previewSection.classList.remove('is-hidden');
        // Send to backend for template rendering
        fetch('/api/users/preview-bio', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: 'bio=' + encodeURIComponent(bioText)
        })
        .then(response => response.json())
        .then(data => {
            if (data.preview) {
                previewText.textContent = data.preview;
            }
        })
        .catch(error => {
            previewText.textContent = 'Template preview not available';
        });
    } else {
        previewSection.classList.add('is-hidden');
    }
}

// Add event listener to bio textarea
document.addEventListener('DOMContentLoaded', function() {
    const bioTextarea = document.getElementById('bio');
    if (bioTextarea) {
        bioTextarea.addEventListener('keyup', updateBioPreview);
    }
});


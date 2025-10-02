let activeDownloads = {};

function startDownload() {
    const urlInput = document.getElementById('urlInput').value.trim();
    const quality = document.getElementById('qualitySelect').value;
    const format = document.getElementById('formatSelect').value;
    const downloadBtn = document.getElementById('downloadBtn');
    const btnText = document.getElementById('btnText');
    const btnSpinner = document.getElementById('btnSpinner');

    if (!urlInput) {
        alert('Please enter at least one video URL');
        return;
    }

    const urls = urlInput.split(/[\n,]+/).map(url => url.trim()).filter(url => url);

    if (urls.length === 0) {
        alert('Please enter valid URLs');
        return;
    }

    downloadBtn.disabled = true;
    btnText.classList.add('d-none');
    btnSpinner.classList.remove('d-none');

    fetch('/download', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            urls: urls,
            quality: quality,
            format: format
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            alert('Error: ' + data.error);
            downloadBtn.disabled = false;
            btnText.classList.remove('d-none');
            btnSpinner.classList.add('d-none');
            return;
        }

        data.download_ids.forEach((id, index) => {
            activeDownloads[id] = {
                url: urls[index],
                quality: quality,
                format: format
            };
            createStatusCard(id, urls[index]);
            checkStatus(id);
        });

        downloadBtn.disabled = false;
        btnText.classList.remove('d-none');
        btnSpinner.classList.add('d-none');
    })
    .catch(error => {
        alert('Error starting download: ' + error);
        downloadBtn.disabled = false;
        btnText.classList.remove('d-none');
        btnSpinner.classList.add('d-none');
    });
}

function createStatusCard(downloadId, url) {
    const container = document.getElementById('statusContainer');
    const card = document.createElement('div');
    card.className = 'status-card';
    card.id = `status-${downloadId}`;
    card.innerHTML = `
        <div class="status-header">
            <strong>Video Download</strong>
            <span class="badge badge-status badge-processing" id="badge-${downloadId}">Processing</span>
        </div>
        <div class="status-url">${url}</div>
        <div class="status-message" id="message-${downloadId}">Initializing...</div>
        <div class="progress">
            <div class="progress-bar progress-bar-striped progress-bar-animated" 
                 id="progress-${downloadId}" 
                 role="progressbar" 
                 style="width: 0%">
            </div>
        </div>
        <div id="download-link-${downloadId}"></div>
    `;
    container.insertBefore(card, container.firstChild);
}

function checkStatus(downloadId) {
    fetch(`/status/${downloadId}`)
        .then(response => response.json())
        .then(data => {
            updateStatusCard(downloadId, data);

            if (data.status === 'downloading' || data.status === 'processing') {
                setTimeout(() => checkStatus(downloadId), 1000);
            } else if (data.status === 'completed') {
                showDownloadLink(downloadId, data.title);
            }
        })
        .catch(error => {
            console.error('Error checking status:', error);
        });
}

function updateStatusCard(downloadId, data) {
    const badge = document.getElementById(`badge-${downloadId}`);
    const message = document.getElementById(`message-${downloadId}`);
    const progressBar = document.getElementById(`progress-${downloadId}`);

    message.textContent = data.message || 'Processing...';
    progressBar.style.width = (data.progress || 0) + '%';

    badge.className = 'badge badge-status';
    
    if (data.status === 'completed') {
        badge.classList.add('badge-completed');
        badge.textContent = 'Completed';
        progressBar.classList.remove('progress-bar-animated', 'progress-bar-striped');
        progressBar.classList.add('bg-success');
    } else if (data.status === 'downloading') {
        badge.classList.add('badge-downloading');
        badge.textContent = 'Downloading';
    } else if (data.status === 'processing') {
        badge.classList.add('badge-processing');
        badge.textContent = 'Processing';
    } else if (data.status === 'error') {
        badge.classList.add('badge-error');
        badge.textContent = 'Error';
        progressBar.classList.remove('progress-bar-animated', 'progress-bar-striped');
        progressBar.classList.add('bg-danger');
    }
}

function showDownloadLink(downloadId, title) {
    const linkContainer = document.getElementById(`download-link-${downloadId}`);
    linkContainer.innerHTML = `
        <a href="/download-file/${downloadId}" class="btn btn-success btn-sm download-link">
            💾 Download File
        </a>
    `;
}

document.getElementById('qualitySelect').addEventListener('change', function() {
    const formatSelect = document.getElementById('formatSelect');
    if (this.value === 'mp3') {
        formatSelect.value = 'default';
        formatSelect.disabled = true;
    } else {
        formatSelect.disabled = false;
    }
});

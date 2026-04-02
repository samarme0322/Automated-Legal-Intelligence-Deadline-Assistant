let currentDocId = null;
let charts = [];

document.addEventListener('DOMContentLoaded', () => {
    fetchDocuments();

    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const loadingState = document.getElementById('loading-state');
    const skeletonLoader = document.getElementById('skeleton-loader');

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => { e.preventDefault(); dropZone.classList.add('dragover'); });
    });
    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => { e.preventDefault(); dropZone.classList.remove('dragover'); });
    });

    dropZone.addEventListener('drop', (e) => { if (e.dataTransfer.files.length) handleUpload(e.dataTransfer.files[0]); });
    fileInput.addEventListener('change', (e) => { if (e.target.files.length) handleUpload(e.target.files[0]); });

    async function handleUpload(file) {
        if (!file.name.toLowerCase().endsWith('.pdf')) { alert('Please upload a PDF.'); return; }
        dropZone.classList.add('hidden');
        loadingState.classList.remove('hidden');
        skeletonLoader.classList.remove('hidden');
        
        const formData = new FormData(); formData.append('file', file);
        try {
            const res = await fetch('/api/upload', { method: 'POST', body: formData });
            const data = await res.json();
            if (data.status === 'success') { await fetchDocuments(); openModal(data.doc_id); }
            else { alert('Upload failed: ' + data.error); }
        } catch (error) { alert('Network error processing heavy RAG vectorization.'); } 
        finally {
            fileInput.value = ''; dropZone.classList.remove('hidden');
            loadingState.classList.add('hidden'); skeletonLoader.classList.add('hidden');
        }
    }

    async function fetchDocuments() {
        const grid = document.getElementById('documents-grid');
        try {
            const res = await fetch('/api/documents');
            const data = await res.json();
            grid.innerHTML = skeletonLoader.outerHTML;

            data.documents.forEach((doc, index) => {
                setTimeout(() => {
                    const card = document.createElement('div');
                    card.className = 'glass-panel doc-card';
                    card.onclick = () => openModal(doc.id);
                    card.innerHTML = `
                        <div class="card-header">
                            <h3 class="doc-title">${doc.filename}</h3>
                            <span class="status-badge ${doc.status === 'Safe' ? 'status-safe' : 'status-overdue'}">${doc.status}</span>
                        </div>
                        <div class="metadata">${doc.metadata_basic || ''}</div>
                        <div class="summary-box">${doc.summary}</div>
                        <div class="footer">
                            <div class="deadline-text">Target:<span class="deadline-date">${doc.deadline_str}</span></div>
                            <div class="deadline-text" style="font-size:0.75rem">${doc.created_at.substring(0,10)}</div>
                        </div>
                    `;
                    grid.appendChild(card);
                }, index * 50);
            });
        } catch (e) { console.error(e); }
    }
});

async function openModal(docId) {
    currentDocId = docId;
    document.getElementById('analysis-modal').classList.remove('hidden');
    document.getElementById('chat-window').innerHTML = '<div class="chat-bubble ai">Connecting to Local Vector Pipeline... I have embedded this document into my memory. Ask me anything!</div>';
    
    try {
        const res = await fetch(`/api/document/${docId}`);
        const data = await res.json();
        const doc = data.document;
        document.getElementById('modal-title').innerText = doc.filename;
        document.getElementById('modal-summary').innerHTML = marked.parse(doc.summary || '');
        renderCharts(doc.metadata);
    } catch(e) { console.error(e); }
}

window.closeModal = function() {
    document.getElementById('analysis-modal').classList.add('hidden');
    charts.forEach(c => c.destroy());
    charts = [];
}

function renderCharts(meta) {
    charts.forEach(c => c.destroy());
    charts = [];
    if(!meta) {
        document.getElementById('chart-section').classList.add('hidden');
        document.getElementById('empty-data-state').classList.remove('hidden');
        return;
    }

    const orgs = meta.organizations || [];
    const locs = meta.locations || [];
    const dates = meta.dates_found || [];
    const currencies = meta.currencies_found || [];

    const isEmpty = (orgs.length === 0 && locs.length === 0 && dates.length === 0 && currencies.length === 0);
    if (isEmpty) {
        document.getElementById('chart-section').classList.add('hidden');
        document.getElementById('empty-data-state').classList.remove('hidden');
        return;
    } else {
        document.getElementById('chart-section').classList.remove('hidden');
        document.getElementById('empty-data-state').classList.add('hidden');
    }

    // Entity Chart
    const ctx1 = document.getElementById('entityChart').getContext('2d');
    charts.push(new Chart(ctx1, {
        type: 'bar',
        data: {
            labels: orgs.map(o => o.name),
            datasets: [{ label: 'Entity Frequency', data: orgs.map(o => o.value), backgroundColor: '#6366f1', borderRadius: 6 }]
        },
        options: { 
            responsive: true, 
            plugins: { legend: { display: false }, title: { display: true, text: 'Top Extracted Entities', color: '#cbd5e1' } }, 
            scales: { y: { ticks: { color: '#94a3b8'} }, x: { ticks: { color: '#94a3b8'} } } 
        }
    }));

    // Geo Chart
    const ctx2 = document.getElementById('locationChart').getContext('2d');
    charts.push(new Chart(ctx2, {
        type: 'doughnut',
        data: {
            labels: locs.map(l => l.name),
            datasets: [{ data: locs.map(l => l.value), backgroundColor: ['#8b5cf6', '#ec4899', '#10b981', '#f59e0b', '#3b82f6'], borderWidth: 0 }]
        },
        options: { responsive: true, plugins: { title: { display: true, text: 'Geographical Locations', color: '#cbd5e1' }, legend: { position: 'right', labels: { color: '#f8fafc' } } } }
    }));

    // Pivot Table
    const tbody = document.querySelector('#pivot-table tbody');
    tbody.innerHTML = '';
    const maxLen = Math.max((meta.dates_found || []).length, (meta.currencies_found || []).length, 1);
    
    if (meta.dates_found.length === 0 && meta.currencies_found.length === 0) {
        tbody.innerHTML = `<tr><td colspan="2" style="text-align:center">No substantial data found matching parameters.</td></tr>`;
    } else {
        for(let i=0; i<maxLen; i++) {
            const row = document.createElement('tr');
            const d = (meta.dates_found && meta.dates_found[i]) ? meta.dates_found[i] : '-';
            const c = (meta.currencies_found && meta.currencies_found[i]) ? meta.currencies_found[i] : '-';
            row.innerHTML = `<td>${d}</td><td>${c}</td>`;
            tbody.appendChild(row);
        }
    }
}

window.sendRAGQuery = async function() {
    const input = document.getElementById('chat-input');
    const query = input.value.trim();
    if(!query || !currentDocId) return;
    
    const win = document.getElementById('chat-window');
    win.innerHTML += `<div class="chat-bubble user">${query}</div>`;
    input.value = '';
    
    const typing = document.createElement('div');
    typing.className = 'chat-bubble ai';
    typing.innerHTML = '<span class="chat-typing">Analyzing Vector Bindings...</span>';
    win.appendChild(typing);
    win.scrollTop = win.scrollHeight;

    const fd = new FormData();
    fd.append('query', query);
    fd.append('doc_id', currentDocId);

    try {
        const res = await fetch('/api/chat', { method: 'POST', body: fd });
        const data = await res.json();
        win.removeChild(typing);
        const mdText = data.answer || data.error || '';
        win.innerHTML += `<div class="chat-bubble ai">${marked.parse(mdText)}</div>`;
    } catch(e) {
        win.removeChild(typing);
        win.innerHTML += `<div class="chat-bubble ai" style="color:#ef4444">Connection error with AI Engine.</div>`;
    }
    win.scrollTop = win.scrollHeight;
}

// JavaScript for Document Similarity Calculator

let documents = [];
let loadingModal;

document.addEventListener('DOMContentLoaded', function() {
    loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
    loadDocuments();
});

// API Helper Functions
async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        }
    };
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(endpoint, options);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        showAlert('Error: ' + error.message, 'danger');
        throw error;
    }
}

// Document Management
async function loadDocuments() {
    try {
        showLoading();
        documents = await apiCall('/api/documents');
        renderDocuments();
        updateDocumentSelects();
        updateDocumentCheckboxes();
        hideLoading();
    } catch (error) {
        hideLoading();
        console.error('Failed to load documents:', error);
    }
}

function renderDocuments() {
    const container = document.getElementById('documentsList');
    container.innerHTML = '';
    
    if (documents.length === 0) {
        container.innerHTML = `
            <div class="col-12">
                <div class="alert alert-info text-center">
                    <i class="fas fa-info-circle me-2"></i>
                    No documents found. Upload some documents to get started!
                </div>
            </div>
        `;
        return;
    }
    
    documents.forEach((doc, index) => {
        const docCard = document.createElement('div');
        docCard.className = 'col-md-6 col-lg-4';
        docCard.innerHTML = `
            <div class="document-card fade-in">
                <h5 class="card-title">${escapeHtml(doc.title)}</h5>
                <p class="card-text">${escapeHtml(doc.content.substring(0, 100))}${doc.content.length > 100 ? '...' : ''}</p>
                <small class="text-muted">
                    <i class="fas fa-calendar me-1"></i>
                    ${new Date(doc.created_at).toLocaleDateString()}
                </small>
            </div>
        `;
        container.appendChild(docCard);
    });
}

function updateDocumentSelects() {
    const doc1Select = document.getElementById('doc1Select');
    const doc2Select = document.getElementById('doc2Select');
    
    // Clear existing options
    doc1Select.innerHTML = '<option value="">Select a document</option>';
    doc2Select.innerHTML = '<option value="">Select a document</option>';
    
    documents.forEach((doc, index) => {
        const option1 = document.createElement('option');
        option1.value = index;
        option1.textContent = doc.title;
        doc1Select.appendChild(option1);
        
        const option2 = document.createElement('option');
        option2.value = index;
        option2.textContent = doc.title;
        doc2Select.appendChild(option2);
    });
}

function updateDocumentCheckboxes() {
    updateBatchCheckboxes();
    updateClusterCheckboxes();
}

function updateBatchCheckboxes() {
    const container = document.getElementById('batchDocumentCheckboxes');
    container.innerHTML = '';
    
    documents.forEach((doc, index) => {
        const checkboxDiv = document.createElement('div');
        checkboxDiv.className = 'col-md-6 col-lg-4 mb-2';
        checkboxDiv.innerHTML = `
            <div class="form-check">
                <input class="form-check-input" type="checkbox" value="${index}" id="batchDoc${index}">
                <label class="form-check-label" for="batchDoc${index}">
                    ${escapeHtml(doc.title)}
                </label>
            </div>
        `;
        container.appendChild(checkboxDiv);
    });
}

function updateClusterCheckboxes() {
    const container = document.getElementById('clusterDocumentCheckboxes');
    container.innerHTML = '';
    
    documents.forEach((doc, index) => {
        const checkboxDiv = document.createElement('div');
        checkboxDiv.className = 'col-md-6 col-lg-4 mb-2';
        checkboxDiv.innerHTML = `
            <div class="form-check">
                <input class="form-check-input" type="checkbox" value="${index}" id="clusterDoc${index}">
                <label class="form-check-label" for="clusterDoc${index}">
                    ${escapeHtml(doc.title)}
                </label>
            </div>
        `;
        container.appendChild(checkboxDiv);
    });
}

// Document Operations
async function addDocument() {
    const title = document.getElementById('documentTitle').value.trim();
    const content = document.getElementById('documentContent').value.trim();
    
    if (!title || !content) {
        showAlert('Please enter both title and content', 'warning');
        return;
    }
    
    try {
        showLoading();
        await apiCall('/api/documents', 'POST', { title, content });
        document.getElementById('documentTitle').value = '';
        document.getElementById('documentContent').value = '';
        await loadDocuments();
        showAlert('Document added successfully!', 'success');
        hideLoading();
    } catch (error) {
        hideLoading();
        console.error('Failed to add document:', error);
    }
}

async function uploadFiles() {
    const fileInput = document.getElementById('fileUpload');
    const files = fileInput.files;
    
    if (files.length === 0) {
        showAlert('Please select files to upload', 'warning');
        return;
    }
    
    try {
        showLoading();
        const formData = new FormData();
        for (let file of files) {
            formData.append('files', file);
        }
        
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        fileInput.value = '';
        await loadDocuments();
        showAlert(`Successfully uploaded ${result.uploaded_documents.length} files!`, 'success');
        hideLoading();
    } catch (error) {
        hideLoading();
        console.error('Failed to upload files:', error);
    }
}

async function initializeSampleData() {
    try {
        showLoading();
        await apiCall('/api/initialize-sample-data', 'POST');
        await loadDocuments();
        showAlert('Sample data initialized successfully!', 'success');
        hideLoading();
    } catch (error) {
        hideLoading();
        console.error('Failed to initialize sample data:', error);
    }
}

// Comparison Operations
async function compareTwoDocuments() {
    const doc1Index = document.getElementById('doc1Select').value;
    const doc2Index = document.getElementById('doc2Select').value;
    const method = document.getElementById('methodSelect').value;
    
    if (doc1Index === '' || doc2Index === '') {
        showAlert('Please select both documents to compare', 'warning');
        return;
    }
    
    if (doc1Index === doc2Index) {
        showAlert('Please select different documents to compare', 'warning');
        return;
    }
    
    try {
        showLoading();
        const result = await apiCall('/api/compare', 'POST', {
            doc1: documents[doc1Index].content,
            doc2: documents[doc2Index].content,
            method: method
        });
        
        displayComparisonResult(result, documents[doc1Index], documents[doc2Index]);
        hideLoading();
    } catch (error) {
        hideLoading();
        console.error('Failed to compare documents:', error);
    }
}

function displayComparisonResult(result, doc1, doc2) {
    const container = document.getElementById('comparisonResult');
    const score = result.similarity_score;
    const scoreClass = score > 0.7 ? 'similarity-high' : score > 0.4 ? 'similarity-medium' : 'similarity-low';
    
    container.innerHTML = `
        <div class="result-card fade-in">
            <h4><i class="fas fa-chart-line me-2"></i>Comparison Result</h4>
            <div class="row">
                <div class="col-md-6">
                    <div class="metric-card">
                        <div class="metric-value">${(score * 100).toFixed(1)}%</div>
                        <div class="metric-label">Similarity Score</div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="metric-card">
                        <div class="metric-value">${result.method}</div>
                        <div class="metric-label">Method Used</div>
                    </div>
                </div>
            </div>
            <div class="row mt-3">
                <div class="col-md-6">
                    <h6>Document 1: ${escapeHtml(doc1.title)}</h6>
                    <p class="text-muted">${escapeHtml(doc1.content.substring(0, 200))}${doc1.content.length > 200 ? '...' : ''}</p>
                </div>
                <div class="col-md-6">
                    <h6>Document 2: ${escapeHtml(doc2.title)}</h6>
                    <p class="text-muted">${escapeHtml(doc2.content.substring(0, 200))}${doc2.content.length > 200 ? '...' : ''}</p>
                </div>
            </div>
        </div>
    `;
    container.style.display = 'block';
}

async function batchCompareDocuments() {
    const selectedDocs = getSelectedDocuments('batch');
    const method = document.getElementById('batchMethodSelect').value;
    
    if (selectedDocs.length < 2) {
        showAlert('Please select at least 2 documents for batch comparison', 'warning');
        return;
    }
    
    try {
        showLoading();
        const docTexts = selectedDocs.map(index => documents[index].content);
        const result = await apiCall('/api/batch-compare', 'POST', {
            documents: docTexts,
            method: method
        });
        
        displayBatchComparisonResult(result, selectedDocs);
        hideLoading();
    } catch (error) {
        hideLoading();
        console.error('Failed to batch compare documents:', error);
    }
}

function displayBatchComparisonResult(result, selectedDocs) {
    const container = document.getElementById('batchComparisonResult');
    
    let matrixHtml = '<div class="similarity-matrix"><h5>Similarity Matrix</h5><div class="table-responsive"><table class="table table-sm">';
    
    // Header row
    matrixHtml += '<thead><tr><th></th>';
    selectedDocs.forEach(index => {
        matrixHtml += `<th>Doc ${index + 1}</th>`;
    });
    matrixHtml += '</tr></thead><tbody>';
    
    // Data rows
    selectedDocs.forEach((index1, i) => {
        matrixHtml += `<tr><th>Doc ${index1 + 1}</th>`;
        selectedDocs.forEach((index2, j) => {
            const score = result.similarity_matrix[i][j];
            const scoreClass = score > 0.7 ? 'similarity-high' : score > 0.4 ? 'similarity-medium' : 'similarity-low';
            matrixHtml += `<td class="similarity-cell ${scoreClass}">${(score * 100).toFixed(1)}%</td>`;
        });
        matrixHtml += '</tr>';
    });
    matrixHtml += '</tbody></table></div></div>';
    
    let topPairsHtml = '<div class="mt-3"><h5>Most Similar Pairs</h5>';
    result.most_similar_pairs.forEach((pair, index) => {
        const [i, j, score] = pair;
        const doc1Title = documents[selectedDocs[i]].title;
        const doc2Title = documents[selectedDocs[j]].title;
        topPairsHtml += `
            <div class="alert alert-info">
                <strong>${index + 1}.</strong> ${escapeHtml(doc1Title)} & ${escapeHtml(doc2Title)} 
                <span class="badge bg-primary ms-2">${(score * 100).toFixed(1)}%</span>
            </div>
        `;
    });
    topPairsHtml += '</div>';
    
    container.innerHTML = `
        <div class="result-card fade-in">
            <h4><i class="fas fa-chart-bar me-2"></i>Batch Comparison Results</h4>
            <div class="row mb-3">
                <div class="col-md-4">
                    <div class="metric-card">
                        <div class="metric-value">${result.document_count}</div>
                        <div class="metric-label">Documents Compared</div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="metric-card">
                        <div class="metric-value">${(result.average_similarity * 100).toFixed(1)}%</div>
                        <div class="metric-label">Average Similarity</div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="metric-card">
                        <div class="metric-value">${result.method}</div>
                        <div class="metric-label">Method Used</div>
                    </div>
                </div>
            </div>
            ${matrixHtml}
            ${topPairsHtml}
        </div>
    `;
    container.style.display = 'block';
}

async function clusterDocuments() {
    const selectedDocs = getSelectedDocuments('cluster');
    const method = document.getElementById('clusterMethodSelect').value;
    const nClusters = parseInt(document.getElementById('clusterCount').value);
    
    if (selectedDocs.length < 3) {
        showAlert('Please select at least 3 documents for clustering', 'warning');
        return;
    }
    
    try {
        showLoading();
        const docTexts = selectedDocs.map(index => documents[index].content);
        const result = await apiCall('/api/cluster', 'POST', {
            documents: docTexts,
            n_clusters: nClusters,
            method: method
        });
        
        displayClusteringResult(result, selectedDocs);
        hideLoading();
    } catch (error) {
        hideLoading();
        console.error('Failed to cluster documents:', error);
    }
}

function displayClusteringResult(result, selectedDocs) {
    const container = document.getElementById('clusteringResult');
    
    let clustersHtml = '<div class="row">';
    Object.entries(result.clusters).forEach(([clusterId, docs]) => {
        clustersHtml += `
            <div class="col-md-6 col-lg-4 mb-3">
                <div class="cluster-card">
                    <h5><i class="fas fa-layer-group me-2"></i>Cluster ${clusterId}</h5>
                    <p class="mb-2">${docs.length} document(s)</p>
        `;
        
        docs.forEach(doc => {
            const originalIndex = selectedDocs[doc.index];
            const docTitle = documents[originalIndex].title;
            clustersHtml += `
                <div class="cluster-document">
                    <strong>${escapeHtml(docTitle)}</strong>
                    <br><small>${escapeHtml(doc.content)}</small>
                </div>
            `;
        });
        
        clustersHtml += '</div></div>';
    });
    clustersHtml += '</div>';
    
    container.innerHTML = `
        <div class="result-card fade-in">
            <h4><i class="fas fa-sitemap me-2"></i>Clustering Results</h4>
            <div class="row mb-3">
                <div class="col-md-4">
                    <div class="metric-card">
                        <div class="metric-value">${result.n_clusters}</div>
                        <div class="metric-label">Clusters Created</div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="metric-card">
                        <div class="metric-value">${selectedDocs.length}</div>
                        <div class="metric-label">Documents Clustered</div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="metric-card">
                        <div class="metric-value">${result.method}</div>
                        <div class="metric-label">Method Used</div>
                    </div>
                </div>
            </div>
            ${clustersHtml}
        </div>
    `;
    container.style.display = 'block';
}

// Utility Functions
function getSelectedDocuments(prefix) {
    const checkboxes = document.querySelectorAll(`input[id^="${prefix}Doc"]:checked`);
    return Array.from(checkboxes).map(cb => parseInt(cb.value));
}

function showLoading() {
    loadingModal.show();
}

function hideLoading() {
    loadingModal.hide();
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at the top of the container
    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

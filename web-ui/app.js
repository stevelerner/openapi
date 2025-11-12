// API Base URLs
const GATEWAY_URL = 'http://localhost:8000';
const API_URLS = {
    products: 'http://localhost:8001',
    users: 'http://localhost:8002',
    orders: 'http://localhost:8003'
};

// State
let catalog = null;
let currentEndpoints = {};

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeTabs();
    checkGatewayHealth();
    loadCatalog();
    loadStatistics();
    setupTestingPanel();
    
    // Refresh data every 30 seconds
    setInterval(() => {
        checkGatewayHealth();
        loadCatalog();
        loadStatistics();
    }, 30000);
});

// Tab Navigation
function initializeTabs() {
    const tabs = document.querySelectorAll('.tab');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const targetTab = tab.dataset.tab;
            
            // Update active states
            tabs.forEach(t => t.classList.remove('active'));
            tabContents.forEach(tc => tc.classList.remove('active'));
            
            tab.classList.add('active');
            document.getElementById(targetTab).classList.add('active');
        });
    });
}

// Gateway Health Check
async function checkGatewayHealth() {
    const indicator = document.getElementById('gatewayStatus');
    const text = document.getElementById('gatewayStatusText');
    
    try {
        const response = await fetch(`${GATEWAY_URL}/health`);
        if (response.ok) {
            indicator.className = 'status-indicator healthy';
            text.textContent = 'Gateway Healthy';
        } else {
            indicator.className = 'status-indicator unhealthy';
            text.textContent = 'Gateway Unhealthy';
        }
    } catch (error) {
        indicator.className = 'status-indicator unhealthy';
        text.textContent = 'Gateway Offline';
    }
}

// Load API Catalog
async function loadCatalog() {
    try {
        const response = await fetch(`${GATEWAY_URL}/catalog`);
        catalog = await response.json();
        displayServices(catalog.services);
    } catch (error) {
        console.error('Error loading catalog:', error);
        document.getElementById('serviceCards').innerHTML = 
            '<div class="error">Failed to load API catalog</div>';
    }
}

// Display Services
function displayServices(services) {
    const container = document.getElementById('serviceCards');
    
    container.innerHTML = services.map(service => `
        <div class="service-card">
            <div class="service-card-header">
                <h3>${service.name}</h3>
                <span class="service-badge ${service.status}">${service.status}</span>
            </div>
            <p>${service.description}</p>
            <p><strong>Version:</strong> ${service.version}</p>
            <div class="service-links">
                <a href="${service.docs_url}" target="_blank" class="service-link">
                    API Docs
                </a>
                <a href="${service.openapi_url}" target="_blank" class="service-link">
                    OpenAPI Spec
                </a>
            </div>
        </div>
    `).join('');
}

// Load Statistics
async function loadStatistics() {
    try {
        const response = await fetch(`${GATEWAY_URL}/stats`);
        const stats = await response.json();
        displayStatistics(stats);
        
        // Load health monitor
        const servicesResponse = await fetch(`${GATEWAY_URL}/services`);
        const services = await servicesResponse.json();
        displayHealthMonitor(services);
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

// Display Statistics
function displayStatistics(stats) {
    const container = document.getElementById('statsCards');
    
    container.innerHTML = `
        <div class="stat-card">
            <div class="stat-value">${stats.total_services}</div>
            <div class="stat-label">Total Services</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${stats.healthy_services}</div>
            <div class="stat-label">Healthy Services</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${stats.unhealthy_services}</div>
            <div class="stat-label">Unhealthy Services</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">100%</div>
            <div class="stat-label">Gateway Uptime</div>
        </div>
    `;
}

// Display Health Monitor
function displayHealthMonitor(services) {
    const container = document.getElementById('healthMonitor');
    
    container.innerHTML = services.map(service => `
        <div class="health-item">
            <span class="health-item-name">${service.name}</span>
            <span class="health-status ${service.status}">${service.status}</span>
        </div>
    `).join('');
}

// Setup Testing Panel
function setupTestingPanel() {
    const apiSelect = document.getElementById('apiSelect');
    const endpointSelect = document.getElementById('endpointSelect');
    const testButton = document.getElementById('testButton');
    const clearButton = document.getElementById('clearButton');
    
    // Populate API select
    Object.keys(API_URLS).forEach(key => {
        const option = document.createElement('option');
        option.value = key;
        option.textContent = `${key.charAt(0).toUpperCase() + key.slice(1)} API`;
        apiSelect.appendChild(option);
    });
    
    // Handle API selection
    apiSelect.addEventListener('change', async (e) => {
        const selectedApi = e.target.value;
        if (!selectedApi) {
            endpointSelect.disabled = true;
            endpointSelect.innerHTML = '<option value="">-- Select an endpoint --</option>';
            return;
        }
        
        await loadEndpoints(selectedApi);
    });
    
    // Handle endpoint selection
    endpointSelect.addEventListener('change', (e) => {
        const selectedEndpoint = e.target.value;
        if (selectedEndpoint) {
            displayEndpointDetails(selectedEndpoint);
            testButton.disabled = false;
        } else {
            testButton.disabled = true;
        }
    });
    
    // Handle test button
    testButton.addEventListener('click', async () => {
        const api = apiSelect.value;
        const endpoint = endpointSelect.value;
        if (api && endpoint) {
            await testEndpoint(api, endpoint);
        }
    });
    
    // Handle clear button
    clearButton.addEventListener('click', () => {
        document.getElementById('responseStatus').innerHTML = '';
        document.getElementById('responseBody').textContent = 'Make a request to see the response';
    });
}

// Load Endpoints for Selected API
async function loadEndpoints(api) {
    const endpointSelect = document.getElementById('endpointSelect');
    endpointSelect.innerHTML = '<option value="">Loading...</option>';
    
    try {
        const response = await fetch(`${API_URLS[api]}/openapi.json`);
        const spec = await response.json();
        
        currentEndpoints[api] = spec.paths;
        
        endpointSelect.innerHTML = '<option value="">-- Select an endpoint --</option>';
        
        Object.keys(spec.paths).forEach(path => {
            const methods = Object.keys(spec.paths[path]);
            methods.forEach(method => {
                if (method !== 'parameters') {
                    const operation = spec.paths[path][method];
                    const option = document.createElement('option');
                    option.value = `${method.toUpperCase()} ${path}`;
                    option.textContent = `${method.toUpperCase()} ${path}`;
                    endpointSelect.appendChild(option);
                }
            });
        });
        
        endpointSelect.disabled = false;
    } catch (error) {
        console.error('Error loading endpoints:', error);
        endpointSelect.innerHTML = '<option value="">Error loading endpoints</option>';
    }
}

// Display Endpoint Details
function displayEndpointDetails(endpoint) {
    const [method, path] = endpoint.split(' ', 2);
    const api = document.getElementById('apiSelect').value;
    
    const endpoints = currentEndpoints[api];
    if (!endpoints || !endpoints[path]) return;
    
    const operation = endpoints[path][method.toLowerCase()];
    const details = document.getElementById('endpointDetails');
    
    details.innerHTML = `
        <p><strong>Method:</strong> ${method}</p>
        <p><strong>Path:</strong> ${path}</p>
        <p><strong>Description:</strong> ${operation.summary || operation.description || 'No description'}</p>
        <p><strong>Full URL:</strong> ${API_URLS[api]}${path}</p>
    `;
    
    // Generate and display curl command
    generateCurlCommand(api, method, path);
}

// Generate cURL Command
function generateCurlCommand(api, method, path) {
    const url = `${API_URLS[api]}${path}`;
    const curlPre = document.getElementById('curlCommand');
    const copyBtn = document.getElementById('copyCurlButton');
    
    let curlCmd = `curl -X ${method} "${url}"`;
    
    // Add headers for POST/PUT/PATCH methods
    if (['POST', 'PUT', 'PATCH'].includes(method)) {
        curlCmd += ' \\\n  -H "Content-Type: application/json"';
        curlCmd += ' \\\n  -d \'{"example": "data"}\'';
    }
    
    curlPre.textContent = curlCmd;
    copyBtn.style.display = 'inline-block';
    
    // Setup copy button
    copyBtn.onclick = () => {
        navigator.clipboard.writeText(curlCmd).then(() => {
            const originalText = copyBtn.textContent;
            copyBtn.textContent = 'Copied!';
            setTimeout(() => {
                copyBtn.textContent = originalText;
            }, 2000);
        });
    };
}

// Test Endpoint
async function testEndpoint(api, endpoint) {
    const [method, path] = endpoint.split(' ', 2);
    const url = `${API_URLS[api]}${path}`;
    
    const statusDiv = document.getElementById('responseStatus');
    const bodyPre = document.getElementById('responseBody');
    
    statusDiv.innerHTML = 'Loading...';
    bodyPre.textContent = 'Sending request...';
    
    try {
        const response = await fetch(url, { method });
        const data = await response.json();
        
        statusDiv.className = `response-status ${response.ok ? 'success' : 'error'}`;
        statusDiv.textContent = `${response.status} ${response.statusText}`;
        
        bodyPre.textContent = JSON.stringify(data, null, 2);
    } catch (error) {
        statusDiv.className = 'response-status error';
        statusDiv.textContent = 'Request Failed';
        bodyPre.textContent = `Error: ${error.message}`;
    }
}


/**
 * MockBank UI - JavaScript Application
 * Handles all client-side logic for the banking demo app
 */

// Configuration
const API_BASE_URL = 'http://localhost:8000';

// State
let authToken = null;
let currentUser = null;

// DOM Elements
const pages = {
    login: document.getElementById('login-page'),
    register: document.getElementById('register-page'),
    dashboard: document.getElementById('dashboard-page')
};

const panels = {
    beneficiaries: document.getElementById('beneficiaries-panel'),
    transfer: document.getElementById('transfer-panel'),
    history: document.getElementById('history-panel')
};

// ============== Utility Functions ==============

async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    if (authToken) {
        headers['Authorization'] = `Bearer ${authToken}`;
    }

    const response = await fetch(url, {
        ...options,
        headers
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
        throw new Error(data?.detail || `Request failed: ${response.status}`);
    }

    return data;
}

function showPage(pageName) {
    Object.values(pages).forEach(page => page.classList.remove('active'));
    pages[pageName].classList.add('active');
}

function showPanel(panelName) {
    Object.values(panels).forEach(panel => panel.classList.add('hidden'));
    panels[panelName].classList.remove('hidden');
}

function hideAllPanels() {
    Object.values(panels).forEach(panel => panel.classList.add('hidden'));
}

function showError(elementId, message) {
    const el = document.getElementById(elementId);
    el.textContent = message;
    el.classList.remove('hidden');
}

function hideError(elementId) {
    const el = document.getElementById(elementId);
    el.classList.add('hidden');
}

function showSuccess(elementId, message) {
    const el = document.getElementById(elementId);
    el.textContent = message;
    el.classList.remove('hidden');
    setTimeout(() => el.classList.add('hidden'), 3000);
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// ============== Authentication ==============

async function login(username, password) {
    try {
        hideError('login-error');
        const data = await apiRequest('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ username, password })
        });

        authToken = data.access_token;
        localStorage.setItem('authToken', authToken);

        await loadUserProfile();
        showPage('dashboard');
        await loadDashboardData();
    } catch (error) {
        showError('login-error', error.message);
    }
}

async function register(username, email, password) {
    try {
        hideError('register-error');
        await apiRequest('/auth/register', {
            method: 'POST',
            body: JSON.stringify({ username, email, password })
        });

        showSuccess('register-success', 'Account created! Please sign in.');
        document.getElementById('register-form').reset();
    } catch (error) {
        showError('register-error', error.message);
    }
}

function logout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('authToken');
    showPage('login');
    hideAllPanels();
}

async function loadUserProfile() {
    currentUser = await apiRequest('/auth/me');
    document.getElementById('nav-username').textContent = currentUser.username;
    document.getElementById('balance-display').textContent = formatCurrency(currentUser.balance);
}

// ============== Dashboard ==============

async function loadDashboardData() {
    await Promise.all([
        loadBeneficiaries(),
        loadTransactions()
    ]);
}

// ============== Beneficiaries ==============

async function loadBeneficiaries() {
    try {
        const beneficiaries = await apiRequest('/beneficiaries');
        renderBeneficiariesList(beneficiaries);
        populateBeneficiarySelect(beneficiaries);
    } catch (error) {
        console.error('Failed to load beneficiaries:', error);
    }
}

function renderBeneficiariesList(beneficiaries) {
    const container = document.getElementById('beneficiaries-list');

    if (beneficiaries.length === 0) {
        container.innerHTML = '<p style="color: var(--text-muted);">No beneficiaries added yet.</p>';
        return;
    }

    container.innerHTML = beneficiaries.map(b => `
        <div class="beneficiary-item" data-id="${b.id}">
            <div class="beneficiary-info">
                <div class="beneficiary-name">${b.name}</div>
                <div class="beneficiary-account">${b.account_number} • ${b.bank_code}</div>
            </div>
            <button class="beneficiary-delete" onclick="deleteBeneficiary(${b.id})" title="Delete">🗑️</button>
        </div>
    `).join('');
}

function populateBeneficiarySelect(beneficiaries) {
    const select = document.getElementById('transfer-beneficiary');
    select.innerHTML = '<option value="">Choose beneficiary...</option>' +
        beneficiaries.map(b => `<option value="${b.id}">${b.name} (${b.account_number})</option>`).join('');
}

async function addBeneficiary(name, accountNumber, bankCode) {
    try {
        hideError('beneficiary-error');
        await apiRequest('/beneficiaries', {
            method: 'POST',
            body: JSON.stringify({
                name,
                account_number: accountNumber,
                bank_code: bankCode
            })
        });

        showSuccess('beneficiary-success', 'Beneficiary added successfully!');
        document.getElementById('beneficiary-form').reset();
        await loadBeneficiaries();
    } catch (error) {
        showError('beneficiary-error', error.message);
    }
}

async function deleteBeneficiary(id) {
    if (!confirm('Are you sure you want to delete this beneficiary?')) return;

    try {
        await apiRequest(`/beneficiaries/${id}`, { method: 'DELETE' });
        await loadBeneficiaries();
    } catch (error) {
        alert('Failed to delete beneficiary: ' + error.message);
    }
}

// ============== Transfers ==============

async function createTransfer(beneficiaryId, amount, description) {
    try {
        hideError('transfer-error');
        await apiRequest('/transfers', {
            method: 'POST',
            body: JSON.stringify({
                beneficiary_id: parseInt(beneficiaryId),
                amount: parseFloat(amount),
                description: description || null
            })
        });

        showSuccess('transfer-success', 'Transfer completed successfully!');
        document.getElementById('transfer-form').reset();

        // Refresh data
        await loadUserProfile();
        await loadTransactions();
    } catch (error) {
        showError('transfer-error', error.message);
    }
}

// ============== Transactions ==============

async function loadTransactions() {
    try {
        const transactions = await apiRequest('/transactions');
        renderTransactionsList(transactions);
    } catch (error) {
        console.error('Failed to load transactions:', error);
    }
}

function renderTransactionsList(transactions) {
    const container = document.getElementById('transactions-list');

    if (transactions.length === 0) {
        container.innerHTML = '<p style="color: var(--text-muted);">No transactions yet.</p>';
        return;
    }

    container.innerHTML = transactions.map(t => `
        <div class="transaction-item">
            <div class="transaction-details">
                <div class="transaction-description">${t.description}</div>
                <div class="transaction-date">${formatDate(t.created_at)}</div>
            </div>
            <div class="transaction-amount ${t.type}">
                ${t.type === 'debit' ? '-' : '+'}${formatCurrency(t.amount)}
            </div>
        </div>
    `).join('');
}

// ============== Event Listeners ==============

// Login form
document.getElementById('login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;
    await login(username, password);
});

// Register form
document.getElementById('register-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('register-username').value;
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;
    await register(username, email, password);
});

// Navigation between login/register
document.getElementById('show-register').addEventListener('click', (e) => {
    e.preventDefault();
    showPage('register');
});

document.getElementById('show-login').addEventListener('click', (e) => {
    e.preventDefault();
    showPage('login');
});

// Logout
document.getElementById('logout-button').addEventListener('click', logout);

// Action cards
document.getElementById('action-transfer').addEventListener('click', () => {
    showPanel('transfer');
});

document.getElementById('action-beneficiary').addEventListener('click', () => {
    showPanel('beneficiaries');
});

document.getElementById('action-history').addEventListener('click', () => {
    showPanel('history');
    loadTransactions();
});

// Beneficiary form
document.getElementById('beneficiary-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('beneficiary-name').value;
    const accountNumber = document.getElementById('account-number').value;
    const bankCode = document.getElementById('bank-code').value;
    await addBeneficiary(name, accountNumber, bankCode);
});

// Transfer form
document.getElementById('transfer-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const beneficiaryId = document.getElementById('transfer-beneficiary').value;
    const amount = document.getElementById('transfer-amount').value;
    const description = document.getElementById('transfer-description').value;
    await createTransfer(beneficiaryId, amount, description);
});

// ============== Initialization ==============

async function init() {
    // Check for existing token
    const savedToken = localStorage.getItem('authToken');
    if (savedToken) {
        authToken = savedToken;
        try {
            await loadUserProfile();
            showPage('dashboard');
            await loadDashboardData();
        } catch (error) {
            // Token expired or invalid
            logout();
        }
    } else {
        showPage('login');
    }
}

// Start the app
init();

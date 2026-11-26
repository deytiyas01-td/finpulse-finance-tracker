"""
Vercel Serverless Entrypoint for FinPulse.
Flask application exposing REST endpoints and the responsive web dashboard.
"""

import os
import sys
from pathlib import Path

# Ensure root package is in Python path for Vercel Serverless execution
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from flask import Flask, jsonify, request, render_template_string, Response
from finpulse.services.finance_service import FinanceService
from finpulse.core.models import Transaction, Budget, SavingsGoal
from finpulse.core.financial_math import calculate_compound_interest
from finpulse.services.exporter import export_transactions_to_csv, export_transactions_to_json
from finpulse.config import (
    APP_NAME,
    INCOME_CATEGORIES,
    EXPENSE_CATEGORIES,
    PAYMENT_METHODS,
)

app = Flask(__name__)
service = FinanceService()
service.seed_initial_demo_data()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>FinPulse — Personal Finance & Budget Analytics</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <script>
    tailwind.config = {
      theme: {
        extend: {
          colors: {
            brand: { 50: '#f0f9ff', 500: '#0284c7', 600: '#0369a1', 700: '#075985' }
          }
        }
      }
    }
  </script>
</head>
<body class="bg-slate-50 text-slate-800 font-sans min-h-screen flex flex-col">

  <!-- Header -->
  <header class="bg-white border-b border-slate-200 sticky top-0 z-40 shadow-sm">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
      <div class="flex items-center space-x-3">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-sky-600 to-emerald-500 flex items-center justify-center text-white shadow">
          <i class="fa-solid fa-wallet text-lg"></i>
        </div>
        <div>
          <h1 class="text-xl font-bold bg-gradient-to-r from-sky-600 to-emerald-600 bg-clip-text text-transparent">FinPulse</h1>
          <p class="text-xs text-slate-500 -mt-0.5">Deterministic Financial Intelligence (Zero ML)</p>
        </div>
      </div>
      <div class="flex items-center space-x-3">
        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-100 text-emerald-800">
          <span class="w-1.5 h-1.5 mr-1.5 rounded-full bg-emerald-500 animate-pulse"></span> Vercel Live
        </span>
        <a href="https://github.com/deytiyas01-td/finpulse-finance-tracker" target="_blank" class="text-slate-500 hover:text-slate-800 transition">
          <i class="fa-brands fa-github text-xl"></i>
        </a>
      </div>
    </div>
  </header>

  <!-- Navigation Tabs -->
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-6 w-full">
    <div class="flex space-x-2 border-b border-slate-200 pb-2 overflow-x-auto">
      <button onclick="switchTab('dashboard')" id="tab-dashboard" class="px-4 py-2 font-medium text-sm rounded-lg bg-sky-600 text-white shadow-sm flex items-center space-x-2">
        <i class="fa-solid fa-chart-pie"></i><span>Executive Dashboard</span>
      </button>
      <button onclick="switchTab('ledger')" id="tab-ledger" class="px-4 py-2 font-medium text-sm rounded-lg text-slate-600 hover:bg-slate-100 flex items-center space-x-2">
        <i class="fa-solid fa-receipt"></i><span>Transaction Ledger</span>
      </button>
      <button onclick="switchTab('budgets')" id="tab-budgets" class="px-4 py-2 font-medium text-sm rounded-lg text-slate-600 hover:bg-slate-100 flex items-center space-x-2">
        <i class="fa-solid fa-bullseye"></i><span>Budget Envelopes</span>
      </button>
      <button onclick="switchTab('anomalies')" id="tab-anomalies" class="px-4 py-2 font-medium text-sm rounded-lg text-slate-600 hover:bg-slate-100 flex items-center space-x-2">
        <i class="fa-solid fa-shield-halved"></i><span>Statistical Anomaly Audit</span>
      </button>
      <button onclick="switchTab('calculator')" id="tab-calculator" class="px-4 py-2 font-medium text-sm rounded-lg text-slate-600 hover:bg-slate-100 flex items-center space-x-2">
        <i class="fa-solid fa-calculator"></i><span>Wealth Projections</span>
      </button>
    </div>
  </div>

  <!-- Content Container -->
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 w-full flex-grow">

    <!-- 1. Executive Dashboard -->
    <div id="view-dashboard" class="space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-5 gap-4">
        <div class="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <p class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Total Income</p>
          <h3 id="stat-income" class="text-2xl font-bold text-slate-900 mt-1">$0.00</h3>
          <span class="text-xs text-emerald-600 font-medium">All active streams</span>
        </div>
        <div class="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <p class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Total Expenses</p>
          <h3 id="stat-expense" class="text-2xl font-bold text-slate-900 mt-1">$0.00</h3>
          <span class="text-xs text-rose-500 font-medium">Accumulated debits</span>
        </div>
        <div class="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <p class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Net Cash Flow</p>
          <h3 id="stat-cashflow" class="text-2xl font-bold text-sky-600 mt-1">$0.00</h3>
          <span class="text-xs text-slate-500">Income minus expenses</span>
        </div>
        <div class="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <p class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Savings Rate</p>
          <h3 id="stat-savings-rate" class="text-2xl font-bold text-emerald-600 mt-1">0%</h3>
          <span class="text-xs text-slate-500">Target > 20%</span>
        </div>
        <div class="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <p class="text-xs font-semibold text-slate-500 uppercase tracking-wider">Emergency Runway</p>
          <h3 id="stat-runway" class="text-2xl font-bold text-purple-600 mt-1">0 Mo</h3>
          <span class="text-xs text-slate-500">Living expense coverage</span>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
          <h4 class="font-bold text-slate-800 mb-4 flex items-center space-x-2">
            <i class="fa-solid fa-chart-pie text-sky-600"></i><span>Expense Breakdown by Category</span>
          </h4>
          <div class="h-64 flex items-center justify-center">
            <canvas id="categoryChart"></canvas>
          </div>
        </div>
        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
          <h4 class="font-bold text-slate-800 mb-4 flex items-center space-x-2">
            <i class="fa-solid fa-arrow-trend-up text-emerald-600"></i><span>Recent Transaction Velocity</span>
          </h4>
          <div class="h-64 flex items-center justify-center">
            <canvas id="timelineChart"></canvas>
          </div>
        </div>
      </div>
    </div>

    <!-- 2. Transaction Ledger -->
    <div id="view-ledger" class="space-y-6 hidden">
      <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <h4 class="font-bold text-slate-800 mb-4">Record New Transaction</h4>
        <form id="txForm" onsubmit="handleCreateTransaction(event)" class="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label class="block text-xs font-medium text-slate-600 mb-1">Date</label>
            <input type="date" id="txDate" required class="w-full text-sm border border-slate-300 rounded-lg p-2 focus:ring-2 focus:ring-sky-500 outline-none">
          </div>
          <div>
            <label class="block text-xs font-medium text-slate-600 mb-1">Type</label>
            <select id="txType" onchange="updateCategorySelect()" class="w-full text-sm border border-slate-300 rounded-lg p-2 focus:ring-2 focus:ring-sky-500 outline-none">
              <option value="EXPENSE">Expense</option>
              <option value="INCOME">Income</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-medium text-slate-600 mb-1">Category</label>
            <select id="txCategory" class="w-full text-sm border border-slate-300 rounded-lg p-2 focus:ring-2 focus:ring-sky-500 outline-none"></select>
          </div>
          <div>
            <label class="block text-xs font-medium text-slate-600 mb-1">Amount ($)</label>
            <input type="number" id="txAmount" step="0.01" min="0.01" required placeholder="0.00" class="w-full text-sm border border-slate-300 rounded-lg p-2 focus:ring-2 focus:ring-sky-500 outline-none">
          </div>
          <div class="md:col-span-2">
            <label class="block text-xs font-medium text-slate-600 mb-1">Description</label>
            <input type="text" id="txDesc" placeholder="e.g. Grocery items, SaaS subscription" class="w-full text-sm border border-slate-300 rounded-lg p-2 focus:ring-2 focus:ring-sky-500 outline-none">
          </div>
          <div>
            <label class="block text-xs font-medium text-slate-600 mb-1">Payment Method</label>
            <select id="txPayment" class="w-full text-sm border border-slate-300 rounded-lg p-2 focus:ring-2 focus:ring-sky-500 outline-none">
              <option value="Bank Transfer">Bank Transfer</option>
              <option value="Credit Card">Credit Card</option>
              <option value="Debit Card">Debit Card</option>
              <option value="UPI / Instant Pay">UPI / Instant Pay</option>
              <option value="Cash">Cash</option>
            </select>
          </div>
          <div class="flex items-end">
            <button type="submit" class="w-full bg-sky-600 hover:bg-sky-700 text-white font-medium py-2 px-4 rounded-lg shadow-sm text-sm transition">
              <i class="fa-solid fa-plus mr-1"></i> Add Transaction
            </button>
          </div>
        </form>
      </div>

      <div class="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div class="p-4 border-b border-slate-200 flex flex-wrap items-center justify-between gap-3 bg-slate-50">
          <h4 class="font-bold text-slate-800">Transaction History</h4>
          <div class="flex space-x-2">
            <a href="/api/export/csv" class="px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 text-slate-700 rounded-lg hover:bg-slate-100 flex items-center space-x-1">
              <i class="fa-solid fa-file-csv text-emerald-600"></i><span>Export CSV</span>
            </a>
            <a href="/api/export/json" class="px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 text-slate-700 rounded-lg hover:bg-slate-100 flex items-center space-x-1">
              <i class="fa-solid fa-file-code text-amber-600"></i><span>Export JSON</span>
            </a>
          </div>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full text-left text-sm text-slate-600">
            <thead class="bg-slate-100 text-slate-700 uppercase text-xs font-semibold">
              <tr>
                <th class="py-3 px-4">Date</th>
                <th class="py-3 px-4">Type</th>
                <th class="py-3 px-4">Category</th>
                <th class="py-3 px-4">Description</th>
                <th class="py-3 px-4">Payment</th>
                <th class="py-3 px-4 text-right">Amount</th>
                <th class="py-3 px-4 text-center">Action</th>
              </tr>
            </thead>
            <tbody id="txTableBody" class="divide-y divide-slate-200"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 3. Budget Envelopes -->
    <div id="view-budgets" class="space-y-6 hidden">
      <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <h4 class="font-bold text-slate-800 mb-4">Set Category Monthly Budget</h4>
        <form id="budgetForm" onsubmit="handleSetBudget(event)" class="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label class="block text-xs font-medium text-slate-600 mb-1">Month (YYYY-MM)</label>
            <input type="month" id="budgetMonth" required class="w-full text-sm border border-slate-300 rounded-lg p-2 outline-none">
          </div>
          <div>
            <label class="block text-xs font-medium text-slate-600 mb-1">Category</label>
            <select id="budgetCategory" class="w-full text-sm border border-slate-300 rounded-lg p-2 outline-none"></select>
          </div>
          <div>
            <label class="block text-xs font-medium text-slate-600 mb-1">Monthly Limit ($)</label>
            <input type="number" id="budgetLimit" step="10" min="1" required placeholder="500.00" class="w-full text-sm border border-slate-300 rounded-lg p-2 outline-none">
          </div>
          <div class="flex items-end">
            <button type="submit" class="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-medium py-2 px-4 rounded-lg shadow-sm text-sm transition">
              <i class="fa-solid fa-floppy-disk mr-1"></i> Save Budget
            </button>
          </div>
        </form>
      </div>

      <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <h4 class="font-bold text-slate-800 mb-4">Current Month Envelope Utilization</h4>
        <div id="budgetList" class="space-y-4"></div>
      </div>
    </div>

    <!-- 4. Statistical Anomaly Audit -->
    <div id="view-anomalies" class="space-y-6 hidden">
      <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <h4 class="font-bold text-slate-800 text-lg">Statistical Outlier & Anomaly Audit</h4>
            <p class="text-sm text-slate-500 mt-1">
              Evaluates expense entries using <strong>Interquartile Range (IQR)</strong> and <strong>Z-Score Standard Deviation</strong> ($|Z| \ge 2.5$). 100% deterministic mathematical audit (Zero ML).
            </p>
          </div>
          <button onclick="loadAnomalies()" class="bg-purple-600 hover:bg-purple-700 text-white font-medium py-2 px-4 rounded-lg shadow-sm text-sm transition flex items-center space-x-1">
            <i class="fa-solid fa-rotate-right"></i><span>Run Audit</span>
          </button>
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
          <h5 class="font-bold text-slate-800 mb-3 flex items-center space-x-2">
            <span class="w-2.5 h-2.5 rounded-full bg-amber-500"></span>
            <span>IQR Outlier Detections ($Q_3 + 1.5 \times \text{IQR}$)</span>
          </h5>
          <div id="iqrList" class="space-y-3"></div>
        </div>

        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
          <h5 class="font-bold text-slate-800 mb-3 flex items-center space-x-2">
            <span class="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
            <span>Z-Score Standard Deviation Outliers ($Z \ge 2.5$)</span>
          </h5>
          <div id="zscoreList" class="space-y-3"></div>
        </div>
      </div>
    </div>

    <!-- 5. Wealth Projections -->
    <div id="view-calculator" class="space-y-6 hidden">
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm lg:col-span-1">
          <h4 class="font-bold text-slate-800 mb-4">Compound Wealth Calculator</h4>
          <div class="space-y-3">
            <div>
              <label class="block text-xs font-medium text-slate-600 mb-1">Initial Principal ($)</label>
              <input type="number" id="calcPrincipal" value="5000" step="500" class="w-full text-sm border border-slate-300 rounded-lg p-2 outline-none">
            </div>
            <div>
              <label class="block text-xs font-medium text-slate-600 mb-1">Annual Interest Rate (%)</label>
              <input type="number" id="calcRate" value="8.0" step="0.5" class="w-full text-sm border border-slate-300 rounded-lg p-2 outline-none">
            </div>
            <div>
              <label class="block text-xs font-medium text-slate-600 mb-1">Horizon (Years)</label>
              <input type="number" id="calcYears" value="10" min="1" max="40" class="w-full text-sm border border-slate-300 rounded-lg p-2 outline-none">
            </div>
            <div>
              <label class="block text-xs font-medium text-slate-600 mb-1">Annual Additional Contribution ($)</label>
              <input type="number" id="calcContribution" value="2400" step="200" class="w-full text-sm border border-slate-300 rounded-lg p-2 outline-none">
            </div>
            <button onclick="calculateProjections()" class="w-full bg-sky-600 hover:bg-sky-700 text-white font-medium py-2 rounded-lg text-sm transition mt-2">
              Compute Future Value
            </button>
          </div>
        </div>

        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm lg:col-span-2">
          <h4 class="font-bold text-slate-800 mb-4">Actuarial Accumulation Growth</h4>
          <div class="grid grid-cols-3 gap-4 mb-4">
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <p class="text-xs text-slate-500">Future Value</p>
              <h5 id="projFV" class="text-xl font-bold text-sky-600 mt-0.5">$0.00</h5>
            </div>
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <p class="text-xs text-slate-500">Total Invested</p>
              <h5 id="projInvested" class="text-xl font-bold text-slate-800 mt-0.5">$0.00</h5>
            </div>
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <p class="text-xs text-slate-500">Compound Interest</p>
              <h5 id="projInterest" class="text-xl font-bold text-emerald-600 mt-0.5">$0.00</h5>
            </div>
          </div>
          <div class="h-64 flex items-center justify-center">
            <canvas id="growthChart"></canvas>
          </div>
        </div>
      </div>
    </div>

  </main>

  <footer class="bg-white border-t border-slate-200 py-4 mt-auto text-center text-xs text-slate-500">
    FinPulse Platform &bull; Developed by Tiyas Dey (<a href="https://github.com/deytiyas01-td" class="text-sky-600 hover:underline">@deytiyas01-td</a>) &bull; Built with Pure Python
  </footer>

  <script>
    const incomeCategories = {{ income_categories | tojson }};
    const expenseCategories = {{ expense_categories | tojson }};
    let catChartInstance = null;
    let timelineChartInstance = null;
    let growthChartInstance = null;

    document.getElementById('txDate').valueAsDate = new Date();
    document.getElementById('budgetMonth').value = new Date().toISOString().slice(0, 7);

    function updateCategorySelect() {
      const type = document.getElementById('txType').value;
      const catSelect = document.getElementById('txCategory');
      catSelect.innerHTML = '';
      const list = type === 'INCOME' ? incomeCategories : expenseCategories;
      list.forEach(c => {
        const opt = document.createElement('option');
        opt.value = c;
        opt.textContent = c;
        catSelect.appendChild(opt);
      });
    }

    function initBudgetSelect() {
      const bSelect = document.getElementById('budgetCategory');
      bSelect.innerHTML = '';
      expenseCategories.forEach(c => {
        const opt = document.createElement('option');
        opt.value = c;
        opt.textContent = c;
        bSelect.appendChild(opt);
      });
    }

    function switchTab(tab) {
      ['dashboard', 'ledger', 'budgets', 'anomalies', 'calculator'].forEach(t => {
        document.getElementById(`view-${t}`).classList.add('hidden');
        document.getElementById(`tab-${t}`).className = 'px-4 py-2 font-medium text-sm rounded-lg text-slate-600 hover:bg-slate-100 flex items-center space-x-2';
      });
      document.getElementById(`view-${tab}`).classList.remove('hidden');
      document.getElementById(`tab-${tab}`).className = 'px-4 py-2 font-medium text-sm rounded-lg bg-sky-600 text-white shadow-sm flex items-center space-x-2';

      if (tab === 'dashboard') loadDashboard();
      if (tab === 'ledger') loadLedger();
      if (tab === 'budgets') loadBudgets();
      if (tab === 'anomalies') loadAnomalies();
      if (tab === 'calculator') calculateProjections();
    }

    async function loadDashboard() {
      const res = await fetch('/api/summary');
      const data = await res.json();
      document.getElementById('stat-income').textContent = `$${data.total_income.toLocaleString('en-US', {minimumFractionDigits: 2})}`;
      document.getElementById('stat-expense').textContent = `$${data.total_expense.toLocaleString('en-US', {minimumFractionDigits: 2})}`;
      document.getElementById('stat-cashflow').textContent = `$${data.net_cash_flow.toLocaleString('en-US', {minimumFractionDigits: 2})}`;
      document.getElementById('stat-savings-rate').textContent = `${data.savings_rate_pct}%`;
      document.getElementById('stat-runway').textContent = `${data.emergency_runway_months} Mo`;

      // Render Donut Chart
      const cats = Object.keys(data.category_breakdown);
      const vals = Object.values(data.category_breakdown);
      if (catChartInstance) catChartInstance.destroy();
      const ctxCat = document.getElementById('categoryChart').getContext('2d');
      catChartInstance = new Chart(ctxCat, {
        type: 'doughnut',
        data: {
          labels: cats,
          datasets: [{
            data: vals,
            backgroundColor: ['#0284c7', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#64748b']
          }]
        },
        options: { responsive: true, maintainAspectRatio: false }
      });

      // Load velocity chart
      const txRes = await fetch('/api/transactions');
      const txs = await txRes.json();
      const dates = txs.slice(0, 10).reverse().map(t => t.transaction_date);
      const amounts = txs.slice(0, 10).reverse().map(t => t.amount);

      if (timelineChartInstance) timelineChartInstance.destroy();
      const ctxTime = document.getElementById('timelineChart').getContext('2d');
      timelineChartInstance = new Chart(ctxTime, {
        type: 'bar',
        data: {
          labels: dates,
          datasets: [{
            label: 'Transaction Amount ($)',
            data: amounts,
            backgroundColor: '#0284c7',
            borderRadius: 6
          }]
        },
        options: { responsive: true, maintainAspectRatio: false }
      });
    }

    async function loadLedger() {
      const res = await fetch('/api/transactions');
      const txs = await res.json();
      const tbody = document.getElementById('txTableBody');
      tbody.innerHTML = '';
      txs.forEach(t => {
        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-50 transition border-b border-slate-100';
        const typeBadge = t.transaction_type === 'INCOME'
          ? '<span class="px-2 py-0.5 text-xs font-semibold rounded bg-emerald-100 text-emerald-700">INCOME</span>'
          : '<span class="px-2 py-0.5 text-xs font-semibold rounded bg-rose-100 text-rose-700">EXPENSE</span>';
        tr.innerHTML = `
          <td class="py-3 px-4 font-mono text-xs">${t.transaction_date}</td>
          <td class="py-3 px-4">${typeBadge}</td>
          <td class="py-3 px-4 font-medium text-slate-800">${t.category}</td>
          <td class="py-3 px-4 text-slate-500">${t.description || '-'}</td>
          <td class="py-3 px-4 text-xs text-slate-500">${t.payment_method}</td>
          <td class="py-3 px-4 text-right font-semibold ${t.transaction_type === 'INCOME' ? 'text-emerald-600' : 'text-slate-800'}">$${t.amount.toFixed(2)}</td>
          <td class="py-3 px-4 text-center">
            <button onclick="handleDeleteTransaction(${t.id})" class="text-slate-400 hover:text-rose-600 transition"><i class="fa-solid fa-trash-can text-xs"></i></button>
          </td>
        `;
        tbody.appendChild(tr);
      });
    }

    async function handleCreateTransaction(e) {
      e.preventDefault();
      const payload = {
        transaction_date: document.getElementById('txDate').value,
        transaction_type: document.getElementById('txType').value,
        category: document.getElementById('txCategory').value,
        amount: parseFloat(document.getElementById('txAmount').value),
        description: document.getElementById('txDesc').value,
        payment_method: document.getElementById('txPayment').value
      };
      await fetch('/api/transactions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      document.getElementById('txDesc').value = '';
      document.getElementById('txAmount').value = '';
      loadLedger();
    }

    async function handleDeleteTransaction(id) {
      if (confirm('Delete transaction #' + id + '?')) {
        await fetch('/api/transactions/' + id, { method: 'DELETE' });
        loadLedger();
      }
    }

    async function loadBudgets() {
      const month = document.getElementById('budgetMonth').value;
      const res = await fetch('/api/budgets?month=' + month);
      const data = await res.json();
      const list = document.getElementById('budgetList');
      list.innerHTML = '';
      if (!data.reports || data.reports.length === 0) {
        list.innerHTML = '<p class="text-sm text-slate-500">No active category envelopes for this month.</p>';
        return;
      }
      data.reports.forEach(r => {
        const pct = Math.min(100, r.utilization_pct);
        let color = 'bg-emerald-500';
        let badge = '<span class="text-xs px-2 py-0.5 rounded font-bold bg-emerald-100 text-emerald-800">ON TRACK</span>';
        if (r.status === 'NEAR_LIMIT') {
          color = 'bg-amber-500';
          badge = '<span class="text-xs px-2 py-0.5 rounded font-bold bg-amber-100 text-amber-800">NEAR LIMIT</span>';
        } else if (r.status === 'EXCEEDED') {
          color = 'bg-rose-500';
          badge = '<span class="text-xs px-2 py-0.5 rounded font-bold bg-rose-100 text-rose-800">EXCEEDED</span>';
        }

        const div = document.createElement('div');
        div.className = 'p-4 rounded-lg border border-slate-200 bg-slate-50';
        div.innerHTML = `
          <div class="flex items-center justify-between mb-2">
            <div>
              <span class="font-bold text-slate-800">${r.category}</span>
              <span class="text-xs text-slate-500 ml-2">Spent: $${r.actual_spend.toFixed(2)} of $${r.monthly_limit.toFixed(2)}</span>
            </div>
            ${badge}
          </div>
          <div class="w-full bg-slate-200 h-2.5 rounded-full overflow-hidden">
            <div class="${color} h-2.5 rounded-full transition-all" style="width: ${pct}%"></div>
          </div>
        `;
        list.appendChild(div);
      });
    }

    async function handleSetBudget(e) {
      e.preventDefault();
      const payload = {
        month: document.getElementById('budgetMonth').value,
        category: document.getElementById('budgetCategory').value,
        monthly_limit: parseFloat(document.getElementById('budgetLimit').value)
      };
      await fetch('/api/budgets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      loadBudgets();
    }

    async function loadAnomalies() {
      const res = await fetch('/api/anomalies');
      const data = await res.json();
      const iqrBox = document.getElementById('iqrList');
      const zBox = document.getElementById('zscoreList');
      iqrBox.innerHTML = '';
      zBox.innerHTML = '';

      if (data.iqr_outliers.length === 0) {
        iqrBox.innerHTML = '<p class="text-sm text-emerald-600 font-medium">✅ Zero statistical anomalies detected via IQR.</p>';
      } else {
        data.iqr_outliers.forEach(o => {
          const card = document.createElement('div');
          card.className = 'p-3 rounded-lg border border-amber-200 bg-amber-50 text-xs';
          card.innerHTML = `<strong>${o.category} - $${o.amount}</strong><br><span class="text-slate-600">${o.reason}</span>`;
          iqrBox.appendChild(card);
        });
      }

      if (data.zscore_outliers.length === 0) {
        zBox.innerHTML = '<p class="text-sm text-emerald-600 font-medium">✅ Zero deviations exceeding |Z| ≥ 2.5.</p>';
      } else {
        data.zscore_outliers.forEach(o => {
          const card = document.createElement('div');
          card.className = 'p-3 rounded-lg border border-rose-200 bg-rose-50 text-xs';
          card.innerHTML = `<strong>${o.category} - $${o.amount}</strong> (Z=${o.z_score})<br><span class="text-slate-600">${o.reason}</span>`;
          zBox.appendChild(card);
        });
      }
    }

    async function calculateProjections() {
      const p = parseFloat(document.getElementById('calcPrincipal').value) || 0;
      const r = parseFloat(document.getElementById('calcRate').value) || 0;
      const y = parseInt(document.getElementById('calcYears').value) || 1;
      const c = parseFloat(document.getElementById('calcContribution').value) || 0;

      const res = await fetch('/api/compound', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ principal: p, annual_rate: r, years: y, annual_contribution: c })
      });
      const data = await res.json();

      document.getElementById('projFV').textContent = `$${data.final_balance.toLocaleString('en-US', {minimumFractionDigits: 2})}`;
      document.getElementById('projInvested').textContent = `$${(data.total_principal + data.total_contributions).toLocaleString('en-US', {minimumFractionDigits: 2})}`;
      document.getElementById('projInterest').textContent = `$${data.total_interest.toLocaleString('en-US', {minimumFractionDigits: 2})}`;

      const labels = data.yearly_schedule.map(s => 'Yr ' + s.year);
      const fvData = data.yearly_schedule.map(s => s.future_value);
      const invData = data.yearly_schedule.map(s => s.total_invested);

      if (growthChartInstance) growthChartInstance.destroy();
      const ctxGrowth = document.getElementById('growthChart').getContext('2d');
      growthChartInstance = new Chart(ctxGrowth, {
        type: 'line',
        data: {
          labels: labels,
          datasets: [
            { label: 'Projected Value ($)', data: fvData, borderColor: '#0284c7', backgroundColor: 'rgba(2, 132, 199, 0.1)', fill: true, tension: 0.3 },
            { label: 'Cumulative Invested ($)', data: invData, borderColor: '#64748b', borderDash: [5, 5], fill: false }
          ]
        },
        options: { responsive: true, maintainAspectRatio: false }
      });
    }

    // Init
    updateCategorySelect();
    initBudgetSelect();
    loadDashboard();
  </script>
</body>
</html>
"""

@app.route("/")
@app.route("/api")
@app.route("/api/")
@app.route("/api/index")
@app.route("/api/index.py")
def index():
    return render_template_string(
        HTML_TEMPLATE,
        income_categories=INCOME_CATEGORIES,
        expense_categories=EXPENSE_CATEGORIES,
    )

@app.errorhandler(404)
def handle_404(e):
    if not request.path.startswith("/api/"):
        return render_template_string(
            HTML_TEMPLATE,
            income_categories=INCOME_CATEGORIES,
            expense_categories=EXPENSE_CATEGORIES,
        ), 200
    return jsonify({"error": "Resource not found", "path": request.path}), 404

@app.route("/api/summary", methods=["GET"])
@app.route("/summary", methods=["GET"])
def api_summary():
    month = request.args.get("month")
    return jsonify(service.get_financial_summary(month))

@app.route("/api/transactions", methods=["GET"])
@app.route("/transactions", methods=["GET"])
def api_get_transactions():
    txs = service.list_transactions()
    return jsonify([
        {
            "id": t.id,
            "transaction_date": t.transaction_date,
            "transaction_type": t.transaction_type,
            "category": t.category,
            "amount": t.amount,
            "description": t.description,
            "payment_method": t.payment_method,
            "tags": t.tags,
        }
        for t in txs
    ])

@app.route("/api/transactions", methods=["POST"])
@app.route("/transactions", methods=["POST"])
def api_create_transaction():
    data = request.json or {}
    tx = Transaction(
        transaction_date=data.get("transaction_date"),
        transaction_type=data.get("transaction_type", "EXPENSE"),
        category=data.get("category", "Miscellaneous"),
        amount=float(data.get("amount", 0.0)),
        description=data.get("description", ""),
        payment_method=data.get("payment_method", "Bank Transfer"),
        tags=data.get("tags", ""),
    )
    tx_id = service.record_transaction(tx)
    return jsonify({"success": True, "id": tx_id}), 201

@app.route("/api/transactions/<int:tx_id>", methods=["DELETE"])
@app.route("/transactions/<int:tx_id>", methods=["DELETE"])
def api_delete_transaction(tx_id: int):
    success = service.remove_transaction(tx_id)
    return jsonify({"success": success})

@app.route("/api/budgets", methods=["GET"])
@app.route("/budgets", methods=["GET"])
def api_get_budgets():
    month = request.args.get("month", "2026-11")
    return jsonify(service.get_budget_health(month))

@app.route("/api/budgets", methods=["POST"])
@app.route("/budgets", methods=["POST"])
def api_set_budget():
    data = request.json or {}
    b = Budget(
        category=data.get("category"),
        month=data.get("month"),
        monthly_limit=float(data.get("monthly_limit", 0.0)),
    )
    b_id = service.upsert_budget(b)
    return jsonify({"success": True, "id": b_id}), 201

@app.route("/api/anomalies", methods=["GET"])
@app.route("/anomalies", methods=["GET"])
def api_get_anomalies():
    return jsonify(service.run_anomaly_audit())

@app.route("/api/compound", methods=["POST"])
@app.route("/compound", methods=["POST"])
def api_calculate_compound():
    data = request.json or {}
    p = float(data.get("principal", 0.0))
    r = float(data.get("annual_rate", 0.0))
    y = int(data.get("years", 1))
    c = float(data.get("annual_contribution", 0.0))
    return jsonify(calculate_compound_interest(p, r, y, 12, c))

@app.route("/api/export/csv", methods=["GET"])
@app.route("/export/csv", methods=["GET"])
def api_export_csv():
    txs = service.list_transactions()
    csv_str = export_transactions_to_csv(txs)
    return Response(
        csv_str,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=finpulse_transactions.csv"}
    )

@app.route("/api/export/json", methods=["GET"])
@app.route("/export/json", methods=["GET"])
def api_export_json():
    txs = service.list_transactions()
    json_str = export_transactions_to_json(txs)
    return Response(
        json_str,
        mimetype="application/json",
        headers={"Content-Disposition": "attachment;filename=finpulse_transactions.json"}
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)

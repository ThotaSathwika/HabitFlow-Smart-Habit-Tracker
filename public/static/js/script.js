// Global chart instances & interactive visualization state
const chartInstances = {};
let activeVizState = null;

function getThemeColors() {
    const isLight = document.documentElement.getAttribute('data-theme') === 'light';
    return {
        text: isLight ? '#475569' : '#94a3b8',
        grid: isLight ? 'rgba(15, 23, 42, 0.08)' : 'rgba(255, 255, 255, 0.07)',
        tooltipBg: isLight ? 'rgba(255, 255, 255, 0.95)' : 'rgba(10, 18, 36, 0.95)',
        tooltipText: isLight ? '#0f172a' : '#ffffff',
        cyan: isLight ? '#0284c7' : '#00d2ff',
        cyanFill: isLight ? 'rgba(2, 132, 199, 0.16)' : 'rgba(0, 210, 255, 0.16)',
        green: '#00e676',
    };
}

// Toast Notification Helper
function showToast(message, category = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const iconMap = {
        success: 'fa-circle-check text-success',
        warning: 'fa-triangle-exclamation text-warning',
        danger: 'fa-circle-xmark text-danger',
        info: 'fa-circle-info text-primary-glow',
    };
    const toastEl = document.createElement('div');
    toastEl.className = 'toast glass-toast align-items-center border-0 mb-2';
    toastEl.setAttribute('role', 'alert');
    toastEl.innerHTML = `
        <div class="d-flex">
            <div class="toast-body d-flex align-items-center gap-2">
                <i class="fa-solid ${iconMap[category] || iconMap.info}"></i>
                <span>${message}</span>
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    container.appendChild(toastEl);
    const bsToast = new bootstrap.Toast(toastEl, { delay: 4500 });
    bsToast.show();
    toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
}

// Animated SVG Progress Rings
function updateProgressRing(circleEl, percent) {
    if (!circleEl) return;
    const radius = parseFloat(circleEl.getAttribute('r')) || 26;
    const circumference = 2 * Math.PI * radius;
    const clamped = Math.max(0, Math.min(100, Number(percent) || 0));
    circleEl.style.strokeDasharray = `${circumference} ${circumference}`;
    circleEl.style.strokeDashoffset = circumference - (clamped / 100) * circumference;
}

function initAllProgressRings() {
    document.querySelectorAll('.progress-ring-fill').forEach((circle) => {
        const radius = parseFloat(circle.getAttribute('r')) || 26;
        const circumference = 2 * Math.PI * radius;
        circle.style.strokeDasharray = `${circumference} ${circumference}`;
        circle.style.strokeDashoffset = circumference;
        const pct = circle.dataset.pct || 0;
        requestAnimationFrame(() => updateProgressRing(circle, pct));
    });
}

// Build & render interactive Progress Visualizations (Control Center + Analytics)
function renderVizSuite() {
    if (!activeVizState) return;
    const { viz, canvasIds, hiddenHabitIds, showGoals, chartTypes, monthlyCompleted, monthlyMissed } = activeVizState;
    const colors = getThemeColors();
    Chart.defaults.color = colors.text;
    Chart.defaults.font.family = 'Inter';

    const visibleHabits = (viz.habit_series || []).filter((h) => !hiddenHabitIds.has(h.id));
    const numDays = Math.max(viz.num_days || viz.trend_labels.length || 1, 1);

    // Recompute trend daily sums for visible habits
    const visibleTrendCounts = (viz.trend_labels || []).map((_, dayIdx) =>
        visibleHabits.reduce((acc, h) => acc + ((h.daily && h.daily[dayIdx]) || 0), 0)
    );
    const weeklyOffset = Math.max(visibleTrendCounts.length - 7, 0);
    const visibleWeeklyCounts =
        visibleHabits.length === (viz.habit_series || []).length
            ? viz.weekly_counts
            : (viz.weekly_labels || []).map((_, idx) => visibleTrendCounts[weeklyOffset + idx] || 0);

    const visibleTarget = visibleHabits.length;

    // Render Legend Chips
    const legendContainer = document.getElementById('vizLegendContainer');
    if (legendContainer) {
        const labelHtml = '<span class="neo-label me-1 mb-0">LEGEND:</span>';
        const pillsHtml = (viz.habit_series || [])
            .map((h) => {
                const isHidden = hiddenHabitIds.has(h.id);
                return `
                    <button type="button" class="viz-legend-pill ${isHidden ? 'is-hidden' : ''}" data-viz-habit-id="${h.id}">
                        <span class="viz-legend-dot" style="background: ${h.color};"></span>
                        <span>${h.name}</span>
                    </button>
                `;
            })
            .join('');
        legendContainer.innerHTML = labelHtml + (pillsHtml || '<span class="small text-muted-custom">No active protocols</span>');
        legendContainer.querySelectorAll('.viz-legend-pill').forEach((btn) => {
            btn.addEventListener('click', () => {
                const hid = Number(btn.dataset.vizHabitId);
                if (hiddenHabitIds.has(hid)) hiddenHabitIds.delete(hid);
                else hiddenHabitIds.add(hid);
                renderVizSuite();
            });
        });
    }

    // Render Goal Progress Chips
    const goalContainer = document.getElementById('vizGoalPillsContainer');
    if (goalContainer) {
        goalContainer.innerHTML = visibleHabits
            .map(
                (h) => `
                <div class="viz-goal-pill">
                    <span class="viz-legend-dot" style="background: ${h.color};"></span>
                    <span class="fw-semibold">${h.name}</span>
                    <span class="text-primary-glow fw-bold">${h.goal_pct}%</span>
                </div>
            `
            )
            .join('');
    }

    // Update Analytics KPI cards if present
    const totalComp = visibleTrendCounts.reduce((a, b) => a + b, 0);
    const weekSum = visibleWeeklyCounts.reduce((a, b) => a + b, 0);
    const consistency = visibleTarget ? Math.round((totalComp / (visibleTarget * numDays)) * 100) : 0;
    const kpiTotal = document.getElementById('kpiTotalCompletions');
    const kpiWeek = document.getElementById('kpiThisWeek');
    const kpiActive = document.getElementById('kpiActiveHabits');
    const kpiCons = document.getElementById('kpiConsistencyPct');
    if (kpiTotal) kpiTotal.textContent = totalComp;
    if (kpiWeek) kpiWeek.textContent = weekSum;
    if (kpiActive) kpiActive.textContent = visibleTarget;
    if (kpiCons) kpiCons.textContent = consistency;

    // 1. Weekly Progress Chart (Bar or Line)
    const weeklyCtx = document.getElementById(canvasIds.weeklyCanvasId);
    if (weeklyCtx) {
        if (chartInstances.vizWeekly) chartInstances.vizWeekly.destroy();
        const wType = chartTypes.weekly || 'bar';
        const datasets = [{
            label: 'Completions',
            data: visibleWeeklyCounts,
            borderColor: colors.cyan,
            backgroundColor: wType === 'bar' ? 'rgba(0, 210, 255, 0.72)' : colors.cyanFill,
            borderRadius: wType === 'bar' ? 6 : 0,
            borderWidth: wType === 'line' ? 2.5 : 0,
            fill: wType === 'line',
            tension: 0.35,
        }];
        if (showGoals && visibleTarget > 0) {
            datasets.push({
                label: 'Daily Goal',
                type: 'line',
                data: (viz.weekly_labels || []).map(() => visibleTarget),
                borderColor: 'rgba(0, 230, 118, 0.75)',
                borderDash: [5, 5],
                borderWidth: 1.5,
                pointRadius: 0,
                fill: false,
            });
        }
        chartInstances.vizWeekly = new Chart(weeklyCtx, {
            type: wType,
            data: { labels: viz.weekly_labels, datasets },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: { backgroundColor: colors.tooltipBg, titleColor: colors.tooltipText, bodyColor: colors.cyan },
                },
                scales: {
                    y: { beginAtZero: true, ticks: { stepSize: 1 }, grid: { color: colors.grid } },
                    x: { grid: { display: false } },
                },
            },
        });
    }

    // 2. 30-Day Trend Chart (Line or Bar)
    const trendCtx = document.getElementById(canvasIds.trendCanvasId);
    if (trendCtx) {
        if (chartInstances.vizTrend) chartInstances.vizTrend.destroy();
        const tType = chartTypes.trend || 'line';
        const datasets = [{
            label: 'Daily Completions',
            data: visibleTrendCounts,
            borderColor: colors.cyan,
            backgroundColor: tType === 'bar' ? 'rgba(0, 210, 255, 0.65)' : colors.cyanFill,
            borderWidth: tType === 'line' ? 2.5 : 0,
            borderRadius: tType === 'bar' ? 4 : 0,
            pointRadius: tType === 'line' ? 2.5 : 0,
            fill: tType === 'line',
            tension: 0.35,
        }];
        if (showGoals && visibleTarget > 0) {
            datasets.push({
                label: 'Goal Target',
                type: 'line',
                data: (viz.trend_labels || []).map(() => visibleTarget),
                borderColor: 'rgba(0, 230, 118, 0.75)',
                borderDash: [5, 5],
                borderWidth: 1.5,
                pointRadius: 0,
                fill: false,
            });
        }
        chartInstances.vizTrend = new Chart(trendCtx, {
            type: tType,
            data: { labels: viz.trend_labels, datasets },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: { backgroundColor: colors.tooltipBg, titleColor: colors.tooltipText, bodyColor: colors.cyan },
                },
                scales: {
                    y: { beginAtZero: true, ticks: { stepSize: 1 }, grid: { color: colors.grid } },
                    x: { ticks: { maxTicksLimit: 7 }, grid: { color: colors.grid } },
                },
            },
        });
    }

    // 3. Habit Distribution Chart (Habits Pie/Doughnut OR Monthly Completed vs Missed)
    const distCtx = document.getElementById(canvasIds.distCanvasId);
    if (distCtx) {
        if (chartInstances.vizDist) chartInstances.vizDist.destroy();
        const mode = chartTypes.dist || 'doughnut';
        let labels, values, bgColors;
        if (mode === 'consistency') {
            const comp = monthlyCompleted || 0;
            const miss = monthlyMissed || 0;
            labels = ['Completed', 'Missed'];
            values = comp === 0 && miss === 0 ? [1, 0] : [comp, miss];
            bgColors = ['#00e676', '#ff6b35'];
        } else {
            const nonZero = visibleHabits.filter((h) => h.total > 0);
            if (nonZero.length) {
                labels = nonZero.map((h) => h.name);
                values = nonZero.map((h) => h.total);
                bgColors = nonZero.map((h) => h.color);
            } else {
                labels = ['No Completions Yet'];
                values = [1];
                bgColors = ['rgba(148, 163, 184, 0.35)'];
            }
        }
        chartInstances.vizDist = new Chart(distCtx, {
            type: 'doughnut',
            data: {
                labels,
                datasets: [{ data: values, backgroundColor: bgColors, borderWidth: 0, hoverOffset: 6 }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '64%',
                plugins: {
                    legend: { position: 'bottom', labels: { padding: 12, usePointStyle: true, boxWidth: 10 } },
                },
            },
        });
    }
}

async function fetchAndUpdateViz() {
    if (!activeVizState) return;
    const startEl = document.getElementById('vizStartDate');
    const endEl = document.getElementById('vizEndDate');
    const habitEl = document.getElementById('vizHabitFilter');
    const catEl = document.getElementById('vizCategoryFilter');
    const params = new URLSearchParams();
    if (startEl && startEl.value) params.set('start', startEl.value);
    if (endEl && endEl.value) params.set('end', endEl.value);
    if (habitEl && habitEl.value) params.set('habit_id', habitEl.value);
    if (catEl && catEl.value) params.set('category', catEl.value);

    try {
        const res = await fetch(`/api/progress-visualizations?${params.toString()}`);
        if (!res.ok) return;
        activeVizState.viz = await res.json();
        activeVizState.hiddenHabitIds.clear();
        renderVizSuite();
    } catch (err) {
        console.error('Failed to refresh visualizations:', err);
    }
}

function initInteractiveVisualizations(payload, canvasIds) {
    activeVizState = {
        viz: payload.viz,
        monthlyCompleted: payload.monthlyCompleted || 0,
        monthlyMissed: payload.monthlyMissed || 0,
        canvasIds,
        hiddenHabitIds: new Set(),
        showGoals: true,
        chartTypes: { weekly: 'bar', trend: 'line', dist: 'doughnut' },
    };

    renderVizSuite();

    ['vizStartDate', 'vizEndDate', 'vizHabitFilter', 'vizCategoryFilter'].forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.addEventListener('change', fetchAndUpdateViz);
    });

    const goalsBtn = document.getElementById('vizGoalsToggle');
    if (goalsBtn) {
        goalsBtn.addEventListener('click', () => {
            activeVizState.showGoals = !activeVizState.showGoals;
            goalsBtn.classList.toggle('active-filter', activeVizState.showGoals);
            renderVizSuite();
        });
    }

    const showAllBtn = document.getElementById('vizShowAllBtn');
    const hideAllBtn = document.getElementById('vizHideAllBtn');
    if (showAllBtn) {
        showAllBtn.addEventListener('click', () => {
            activeVizState.hiddenHabitIds.clear();
            renderVizSuite();
        });
    }
    if (hideAllBtn) {
        hideAllBtn.addEventListener('click', () => {
            (activeVizState.viz.habit_series || []).forEach((h) => activeVizState.hiddenHabitIds.add(h.id));
            renderVizSuite();
        });
    }

    document.querySelectorAll('.viz-type-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
            const chartKey = btn.dataset.chart;
            const nextType = btn.dataset.type;
            activeVizState.chartTypes[chartKey] = nextType;
            document.querySelectorAll(`.viz-type-btn[data-chart="${chartKey}"]`).forEach((b) => {
                b.classList.toggle('active', b === btn);
            });
            renderVizSuite();
        });
    });

    window.refreshInteractiveVisualizations = fetchAndUpdateViz;
}

// Analytics Category & Habit Comparison Charts
function initAnalyticsCharts(data) {
    const colors = getThemeColors();
    Chart.defaults.color = colors.text;
    Chart.defaults.font.family = 'Inter';

    const categoryCtx = document.getElementById('categoryChart');
    if (categoryCtx) {
        chartInstances.category = new Chart(categoryCtx, {
            type: 'bar',
            data: {
                labels: data.categoryLabels.length ? data.categoryLabels : ['No Data'],
                datasets: [{
                    label: 'Completion %',
                    data: data.categoryRates.length ? data.categoryRates : [0],
                    backgroundColor: ['#00d2ff', '#3a7bd5', '#00e676', '#818cf8', '#ffb300'],
                    borderRadius: 6,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: { beginAtZero: true, max: 100, grid: { color: colors.grid } },
                    x: { grid: { display: false } },
                },
            },
        });
    }

    const habitCtx = document.getElementById('habitComparisonChart');
    if (habitCtx) {
        chartInstances.habitCompare = new Chart(habitCtx, {
            type: 'bar',
            data: {
                labels: data.habitLabels.length ? data.habitLabels : ['No Habits'],
                datasets: [{
                    label: '30-Day Rate (%)',
                    data: data.habitRates.length ? data.habitRates : [0],
                    backgroundColor: 'rgba(0, 230, 118, 0.75)',
                    borderRadius: 6,
                }],
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    x: { beginAtZero: true, max: 100, grid: { color: colors.grid } },
                    y: { grid: { display: false } },
                },
            },
        });
    }
}

document.addEventListener('DOMContentLoaded', () => {
    initAllProgressRings();

    // Mobile Sidebar Drawer
    const sidebar = document.getElementById('appSidebar');
    const backdrop = document.getElementById('sidebarBackdrop');
    const openBtn = document.getElementById('openSidebarBtn');
    const closeBtn = document.getElementById('closeSidebarBtn');

    function setSidebar(open) {
        if (!sidebar || !backdrop) return;
        sidebar.classList.toggle('open', open);
        backdrop.classList.toggle('show', open);
    }

    if (openBtn) openBtn.addEventListener('click', () => setSidebar(true));
    if (closeBtn) closeBtn.addEventListener('click', () => setSidebar(false));
    if (backdrop) backdrop.addEventListener('click', () => setSidebar(false));

    // Quick Theme Toggle
    const themeToggleBtn = document.getElementById('quickThemeToggle');
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', async () => {
            try {
                const res = await fetch('/api/theme', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({}),
                });
                const data = await res.json();
                if (data.success) {
                    document.documentElement.setAttribute('data-theme', data.theme);
                    const icon = document.getElementById('themeToggleIcon');
                    const text = document.getElementById('themeToggleText');
                    if (icon) icon.className = `fa-solid ${data.theme === 'dark' ? 'fa-sun' : 'fa-moon'}`;
                    if (text) text.textContent = data.theme === 'dark' ? 'Light Mode' : 'Dark Mode';
                    if (typeof renderVizSuite === 'function') renderVizSuite();
                    showToast(`Switched to ${data.theme} theme`, 'info');
                }
            } catch (err) {
                console.error('Theme toggle failed:', err);
            }
        });
    }

    // Habit Toggle AJAX
    document.querySelectorAll('.toggle-habit-btn').forEach((btn) => {
        btn.addEventListener('click', async function () {
            const habitItem = this.closest('.habit-item');
            const habitId = habitItem.dataset.habitId;

            try {
                const res = await fetch(`/api/habits/${habitId}/toggle`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({}),
                });
                const data = await res.json();
                if (!data.success) return;

                if (data.completed) {
                    this.classList.remove('glass-btn');
                    this.classList.add('btn-success-glow');
                    this.textContent = 'Completed';
                    habitItem.classList.add('protocol-done');
                    showToast('Habit completed! +20 XP earned.', 'success');
                } else {
                    this.classList.remove('btn-success-glow');
                    this.classList.add('glass-btn');
                    this.textContent = 'Mark Complete';
                    habitItem.classList.remove('protocol-done');
                    showToast('Habit marked incomplete.', 'info');
                }

                // Update streak in card
                const streakEl = habitItem.querySelector('.habit-streak-val');
                if (streakEl) streakEl.textContent = data.habit_streak;

                // Update Habits page snapshot
                const completedCount = document.getElementById('completedCount');
                const snapshotPct = document.getElementById('habitsSnapshotPct');
                const snapshotRing = document.getElementById('habitsSnapshotRing');
                if (completedCount) completedCount.textContent = data.completed_today;
                if (snapshotPct) snapshotPct.textContent = `${data.daily_rate}%`;
                if (snapshotRing) updateProgressRing(snapshotRing, data.daily_rate);

                // Update Control Center hero stats & rings
                const dashCompleted = document.getElementById('completedTodayStat');
                const dashRingText = document.getElementById('dailyRingText');
                const dashRing = document.getElementById('dailyRingCircle');
                const dashStreak = document.getElementById('currentStreakStat');
                const heroLevel = document.getElementById('heroLevelStat');
                const heroXp = document.getElementById('heroXpStat');
                const dashLevelBadge = document.getElementById('dashLevelBadge');
                const dashXpInLevel = document.getElementById('dashXpInLevel');
                const dashXpTotal = document.getElementById('dashXpTotal');
                const dashXpBar = document.getElementById('dashXpBar');
                if (dashCompleted) dashCompleted.textContent = data.completed_today;
                if (dashRingText) dashRingText.textContent = `${data.daily_rate}%`;
                if (dashRing) updateProgressRing(dashRing, data.daily_rate);
                if (dashStreak) dashStreak.textContent = data.overall_streak;
                if (heroLevel) heroLevel.textContent = data.level;
                if (heroXp) heroXp.textContent = data.xp;
                if (dashLevelBadge) dashLevelBadge.textContent = data.level;
                if (dashXpInLevel) dashXpInLevel.textContent = data.xp_in_level;
                if (dashXpTotal) dashXpTotal.textContent = data.xp;
                if (dashXpBar) dashXpBar.style.width = `${data.xp_in_level}%`;

                // Update Sidebar XP/Level
                const sideLevel = document.getElementById('sidebarLevel');
                const sideXp = document.getElementById('sidebarXp');
                const sideXpInLevel = document.getElementById('sidebarXpInLevel');
                const sideBar = document.getElementById('sidebarXpBar');
                const sideNeeded = document.getElementById('sidebarXpNeeded');
                if (sideLevel) sideLevel.textContent = data.level;
                if (sideXp) sideXp.textContent = data.xp;
                if (sideXpInLevel) sideXpInLevel.textContent = data.xp_in_level;
                if (sideBar) sideBar.style.width = `${data.xp_in_level}%`;
                if (sideNeeded) sideNeeded.textContent = 100 - data.xp_in_level;

                if (typeof window.refreshInteractiveVisualizations === 'function') {
                    window.refreshInteractiveVisualizations();
                }

                if (data.unlocked_achievements && data.unlocked_achievements.length) {
                    data.unlocked_achievements.forEach((name) => {
                        showToast(`Achievement Unlocked: ${name}!`, 'warning');
                    });
                }
            } catch (err) {
                console.error('Error toggling habit:', err);
                showToast('Could not update habit. Please try again.', 'danger');
            }
        });
    });

    // Populate Edit Habit Modal
    document.querySelectorAll('.edit-habit-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
            const form = document.getElementById('editHabitForm');
            form.action = `/habits/${btn.dataset.id}/edit`;
            document.getElementById('editHabitName').value = btn.dataset.name || '';
            document.getElementById('editHabitCategory').value = btn.dataset.category || 'Other';
            document.getElementById('editHabitGoal').value = btn.dataset.goal || 'Streak';
            document.getElementById('editHabitTarget').value = btn.dataset.target || '';
            document.getElementById('editHabitReminder').value = btn.dataset.reminder || '';
        });
    });

    // Auto-dismiss flash toasts
    document.querySelectorAll('.toast.show').forEach((toastEl) => {
        setTimeout(() => {
            const bsToast = bootstrap.Toast.getOrCreateInstance(toastEl);
            bsToast.hide();
        }, 4500);
    });
});

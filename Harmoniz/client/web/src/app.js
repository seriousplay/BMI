// Main application logic for Harmoniz Web App

class HarmonizApp {
    constructor() {
        this.currentUser = null;
        this.currentPage = 'login';
        this.init();
    }

    async init() {
        // Check if user is already authenticated
        const token = localStorage.getItem('authToken');
        const savedUser = localStorage.getItem('currentUser');
        
        if (token) {
            apiService.setToken(token);
            
            try {
                // Try to use saved user data first
                if (savedUser) {
                    this.currentUser = JSON.parse(savedUser);
                    this.updateUserDisplay();
                }
                
                // Load fresh user data from API
                await this.loadCurrentUser();
                this.showPage('dashboard');
            } catch (error) {
                console.error('Failed to load user:', error);
                // Clear invalid token and redirect to login
                this.logout();
                window.location.href = './login.html';
                return;
            }
        } else {
            // No token, redirect to login page
            window.location.href = './login.html';
            return;
        }

        this.bindEvents();
        this.setupFormValidation();
    }

    bindEvents() {
        // Login form
        const loginForm = document.getElementById('login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }

        // Register form
        const registerForm = document.getElementById('register-form');
        if (registerForm) {
            registerForm.addEventListener('submit', (e) => this.handleRegister(e));
        }

        // PERMA assessment form
        const permaForm = document.getElementById('perma-form');
        if (permaForm) {
            permaForm.addEventListener('submit', (e) => this.handlePermaSubmit(e));
        }

        // Profile form
        const profileForm = document.getElementById('profile-form');
        if (profileForm) {
            profileForm.addEventListener('submit', (e) => this.handleProfileUpdate(e));
        }

        // Add goal form
        const addGoalForm = document.getElementById('add-goal-form');
        if (addGoalForm) {
            addGoalForm.addEventListener('submit', (e) => this.handleAddGoal(e));
        }

        // PERMA weight inputs
        const weightInputs = document.querySelectorAll('.perma-weight');
        weightInputs.forEach(input => {
            input.addEventListener('input', this.updateWeightTotal);
        });

        // Report period selector
        const reportPeriod = document.getElementById('report-period');
        if (reportPeriod) {
            reportPeriod.addEventListener('change', () => this.generateReport());
        }
    }

    setupFormValidation() {
        // Real-time validation for forms
        const forms = document.querySelectorAll('form');
        forms.forEach(form => {
            const inputs = form.querySelectorAll('input[required]');
            inputs.forEach(input => {
                input.addEventListener('blur', () => {
                    this.validateField(input);
                });
                input.addEventListener('input', () => {
                    if (input.classList.contains('is-invalid')) {
                        this.validateField(input);
                    }
                });
            });
        });
    }

    validateField(field) {
        const value = field.value.trim();
        const type = field.type;
        const name = field.name || field.id;

        let isValid = true;
        let message = '';

        if (field.hasAttribute('required') && !value) {
            isValid = false;
            message = '此字段为必填项';
        } else if (type === 'email' && value && !FormValidator.email(value)) {
            isValid = false;
            message = '请输入有效的邮箱地址';
        } else if (type === 'password' && value && !FormValidator.password(value)) {
            isValid = false;
            message = '密码至少需要6个字符';
        } else if (name === 'register-confirm-password') {
            const password = document.getElementById('register-password').value;
            if (value && value !== password) {
                isValid = false;
                message = '密码确认不匹配';
            }
        }

        if (isValid) {
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
            const feedback = field.parentElement.querySelector('.invalid-feedback');
            if (feedback) feedback.remove();
        } else {
            field.classList.remove('is-valid');
            field.classList.add('is-invalid');
            let feedback = field.parentElement.querySelector('.invalid-feedback');
            if (!feedback) {
                feedback = document.createElement('div');
                feedback.className = 'invalid-feedback';
                field.parentElement.appendChild(feedback);
            }
            feedback.textContent = message;
        }

        return isValid;
    }

    async handleLogin(e) {
        e.preventDefault();
        
        const form = e.target;
        const submitBtn = form.querySelector('button[type="submit"]');
        const email = document.getElementById('login-email').value.trim();
        const password = document.getElementById('login-password').value;

        // Validate form
        let isValid = true;
        const fields = ['login-email', 'login-password'];
        fields.forEach(fieldId => {
            const field = document.getElementById(fieldId);
            if (!this.validateField(field)) {
                isValid = false;
            }
        });

        if (!isValid) return;

        try {
            LoadingManager.showButton(submitBtn, '登录中...');
            
            const response = await apiService.login(email, password);
            
            if (response.user || response.token) {
                this.currentUser = response.user;
                toast.success('登录成功！');
                this.showPage('dashboard');
            } else {
                throw new Error('登录响应格式错误');
            }
        } catch (error) {
            console.error('Login failed:', error);
            toast.error(error.message || '登录失败，请检查邮箱和密码');
        } finally {
            LoadingManager.hideButton(submitBtn);
        }
    }

    async handleRegister(e) {
        e.preventDefault();
        
        const form = e.target;
        const submitBtn = form.querySelector('button[type="submit"]');
        const name = document.getElementById('register-name').value.trim();
        const email = document.getElementById('register-email').value.trim();
        const password = document.getElementById('register-password').value;
        const confirmPassword = document.getElementById('register-confirm-password').value;

        // Validate form
        let isValid = true;
        const fields = ['register-name', 'register-email', 'register-password', 'register-confirm-password'];
        fields.forEach(fieldId => {
            const field = document.getElementById(fieldId);
            if (!this.validateField(field)) {
                isValid = false;
            }
        });

        if (password !== confirmPassword) {
            isValid = false;
            toast.error('密码确认不匹配');
        }

        if (!isValid) return;

        try {
            LoadingManager.showButton(submitBtn, '注册中...');
            
            const response = await apiService.register(name, email, password);
            
            if (response.user || response.token) {
                this.currentUser = response.user;
                toast.success('注册成功！欢迎使用 Harmoniz');
                this.showPage('dashboard');
            } else {
                throw new Error('注册响应格式错误');
            }
        } catch (error) {
            console.error('Register failed:', error);
            toast.error(error.message || '注册失败，请稍后重试');
        } finally {
            LoadingManager.hideButton(submitBtn);
        }
    }

    async handlePermaSubmit(e) {
        e.preventDefault();
        
        const form = e.target;
        const submitBtn = form.querySelector('button[type="submit"]');
        
        const permaData = {
            positiveEmotion: parseInt(document.getElementById('positive-emotion').value),
            engagement: parseInt(document.getElementById('engagement').value),
            relationships: parseInt(document.getElementById('relationships').value),
            meaning: parseInt(document.getElementById('meaning').value),
            accomplishment: parseInt(document.getElementById('accomplishment').value),
            notes: document.getElementById('notes').value.trim()
        };

        try {
            LoadingManager.showButton(submitBtn, '保存中...');
            
            await apiService.updatePermaData(permaData);
            
            toast.success('PERMA评估已保存！');
            
            // Refresh dashboard data
            if (this.currentPage === 'perma-assessment') {
                setTimeout(() => {
                    this.showPage('dashboard');
                }, 1000);
            }
        } catch (error) {
            console.error('PERMA submit failed:', error);
            toast.error(error.message || '保存失败，请稍后重试');
        } finally {
            LoadingManager.hideButton(submitBtn);
        }
    }

    async handleProfileUpdate(e) {
        e.preventDefault();
        
        const form = e.target;
        const submitBtn = form.querySelector('button[type="submit"]');
        
        const profileData = {
            name: document.getElementById('profile-name').value.trim(),
            email: document.getElementById('profile-email').value.trim(),
            permaWeights: {
                positiveEmotion: parseInt(document.getElementById('weight-positive-emotion').value),
                engagement: parseInt(document.getElementById('weight-engagement').value),
                relationships: parseInt(document.getElementById('weight-relationships').value),
                meaning: parseInt(document.getElementById('weight-meaning').value),
                accomplishment: parseInt(document.getElementById('weight-accomplishment').value)
            }
        };

        // Validate weights sum to 100
        const totalWeight = Object.values(profileData.permaWeights).reduce((sum, weight) => sum + weight, 0);
        if (totalWeight !== 100) {
            toast.error('PERMA权重总和必须为100%');
            return;
        }

        try {
            LoadingManager.showButton(submitBtn, '保存中...');
            
            await apiService.updateProfile(profileData);
            
            toast.success('个人资料已更新！');
            this.currentUser = { ...this.currentUser, ...profileData };
            this.updateUserDisplay();
        } catch (error) {
            console.error('Profile update failed:', error);
            toast.error(error.message || '更新失败，请稍后重试');
        } finally {
            LoadingManager.hideButton(submitBtn);
        }
    }

    async handleAddGoal(e) {
        e.preventDefault();
        
        const form = e.target;
        const modal = bootstrap.Modal.getInstance(document.getElementById('addGoalModal'));
        
        const goalData = {
            title: document.getElementById('goal-title').value.trim(),
            description: document.getElementById('goal-description').value.trim(),
            category: document.getElementById('goal-category').value,
            targetValue: parseInt(document.getElementById('goal-target').value),
            currentValue: parseInt(document.getElementById('goal-current').value),
            deadline: document.getElementById('goal-deadline').value
        };

        try {
            await apiService.createGoal(goalData);
            
            toast.success('目标已添加！');
            modal.hide();
            form.reset();
            
            // Refresh goals if on goals page
            if (this.currentPage === 'goals') {
                this.loadGoals();
            }
        } catch (error) {
            console.error('Add goal failed:', error);
            toast.error(error.message || '添加目标失败，请稍后重试');
        }
    }

    updateWeightTotal() {
        const weights = [
            'weight-positive-emotion',
            'weight-engagement', 
            'weight-relationships',
            'weight-meaning',
            'weight-accomplishment'
        ];

        const total = weights.reduce((sum, id) => {
            const value = parseInt(document.getElementById(id).value) || 0;
            return sum + value;
        }, 0);

        const totalField = document.getElementById('weight-total');
        if (totalField) {
            totalField.value = total;
            totalField.style.color = total === 100 ? '#10b981' : '#ef4444';
        }
    }

    updateSliderValue(sliderId) {
        const slider = document.getElementById(sliderId);
        const valueDisplay = document.getElementById(sliderId + '-value');
        if (slider && valueDisplay) {
            valueDisplay.textContent = slider.value;
        }
    }

    async loadCurrentUser() {
        try {
            // Try to get user from API, fallback to mock data
            this.currentUser = await apiService.getDataWithFallback(
                () => apiService.getCurrentUser(),
                {
                    id: 1,
                    name: '演示用户',
                    email: 'demo@harmoniz.com',
                    avatar: 'default-avatar.png'
                }
            );
            this.updateUserDisplay();
        } catch (error) {
            console.error('Failed to load current user:', error);
            throw error;
        }
    }

    updateUserDisplay() {
        if (this.currentUser) {
            const usernameElements = document.querySelectorAll('#username, #dashboard-username');
            usernameElements.forEach(el => {
                if (el) el.textContent = this.currentUser.name || '用户';
            });

            // Update profile form if on profile page
            if (this.currentPage === 'profile') {
                const nameField = document.getElementById('profile-name');
                const emailField = document.getElementById('profile-email');
                
                if (nameField) nameField.value = this.currentUser.name || '';
                if (emailField) emailField.value = this.currentUser.email || '';
            }
        }
    }

    async loadDashboardData() {
        try {
            // Load PERMA data
            const permaData = await apiService.getDataWithFallback(
                () => apiService.getPermaData(),
                apiService.getMockPermaData()
            );

            this.updateStatsCards(permaData);
            
            // Load activity chart
            const activityData = chartManager.generateMockActivityData();
            chartManager.createActivityChart('activityChart', activityData);
            
            // Load current goals
            this.loadCurrentGoals();
            
        } catch (error) {
            console.error('Failed to load dashboard data:', error);
            toast.error('加载数据失败');
        }
    }

    updateStatsCards(data) {
        const stats = [
            { id: 'positive-emotion', value: data.positiveEmotion },
            { id: 'engagement', value: data.engagement },
            { id: 'relationships', value: data.relationships },
            { id: 'meaning', value: data.meaning },
            { id: 'accomplishment', value: data.accomplishment }
        ];

        stats.forEach(stat => {
            const valueElement = document.getElementById(`stat-${stat.id}`);
            const changeElement = document.getElementById(`change-${stat.id}`);
            
            if (valueElement) {
                valueElement.textContent = stat.value || '--';
            }
            
            if (changeElement) {
                // Mock change data
                const change = Math.floor(Math.random() * 10) - 5;
                const isPositive = change >= 0;
                changeElement.textContent = `${isPositive ? '+' : ''}${change}%`;
                changeElement.className = `stat-change ${isPositive ? 'positive' : 'negative'}`;
            }
        });
    }

    async loadCurrentGoals() {
        try {
            const goals = await apiService.getDataWithFallback(
                () => apiService.getGoals(),
                apiService.getMockGoals()
            );

            const container = document.getElementById('current-goals');
            if (!container) return;

            if (goals.length === 0) {
                container.innerHTML = `
                    <div class="text-center text-muted">
                        <i class="fas fa-bullseye fa-2x mb-2"></i>
                        <p>暂无目标</p>
                        <button class="btn btn-sm btn-outline-primary" onclick="showPage('goals')">
                            添加目标
                        </button>
                    </div>
                `;
                return;
            }

            const activeGoals = goals.filter(goal => goal.status === 'active').slice(0, 3);
            container.innerHTML = activeGoals.map(goal => {
                const progress = NumberUtils.formatProgress(goal.currentValue, goal.targetValue);
                const color = ColorUtils.getPermaColor(goal.category);
                
                return `
                    <div class="mb-3">
                        <div class="d-flex justify-content-between align-items-center mb-1">
                            <span class="fw-bold">${goal.title}</span>
                            <small class="text-muted">${progress}%</small>
                        </div>
                        <div class="progress mb-2" style="height: 6px;">
                            <div class="progress-bar" style="width: ${progress}%; background-color: ${color};"></div>
                        </div>
                        <small class="text-muted">
                            ${goal.currentValue} / ${goal.targetValue}
                            ${goal.deadline ? `• ${DateUtils.daysAgo(goal.deadline)}` : ''}
                        </small>
                    </div>
                `;
            }).join('');

        } catch (error) {
            console.error('Failed to load current goals:', error);
        }
    }

    async loadGoals() {
        try {
            const goals = await apiService.getDataWithFallback(
                () => apiService.getGoals(),
                apiService.getMockGoals()
            );

            const container = document.getElementById('goals-container');
            if (!container) return;

            if (goals.length === 0) {
                container.innerHTML = `
                    <div class="col-12 text-center">
                        <div class="card">
                            <div class="card-body">
                                <i class="fas fa-bullseye fa-3x text-muted mb-3"></i>
                                <h4>还没有目标</h4>
                                <p class="text-muted">开始设定你的第一个PERMA目标吧！</p>
                                <button class="btn btn-primary" onclick="showAddGoalModal()">
                                    <i class="fas fa-plus me-2"></i>添加目标
                                </button>
                            </div>
                        </div>
                    </div>
                `;
                return;
            }

            container.innerHTML = goals.map(goal => {
                const progress = NumberUtils.formatProgress(goal.currentValue, goal.targetValue);
                const color = ColorUtils.getPermaColor(goal.category);
                const isOverdue = goal.deadline && DateUtils.isOverdue(goal.deadline);
                
                return `
                    <div class="col-md-6 mb-4">
                        <div class="goal-card">
                            <div class="goal-header">
                                <h5 class="goal-title">${goal.title}</h5>
                                <span class="goal-category" style="background-color: ${ColorUtils.hexToRgba(color, 0.2)}; color: ${color};">
                                    ${this.getCategoryName(goal.category)}
                                </span>
                            </div>
                            <p class="goal-description">${goal.description || '暂无描述'}</p>
                            <div class="goal-progress">
                                <div class="d-flex justify-content-between align-items-center mb-2">
                                    <small class="text-muted">进度</small>
                                    <small class="fw-bold">${goal.currentValue} / ${goal.targetValue} (${progress}%)</small>
                                </div>
                                <div class="progress">
                                    <div class="progress-bar" style="width: ${progress}%; background-color: ${color};"></div>
                                </div>
                            </div>
                            <div class="goal-meta">
                                <span class="text-muted">
                                    ${goal.deadline ? 
                                        `截止: ${DateUtils.formatDate(goal.deadline)} ${isOverdue ? '(已逾期)' : ''}` : 
                                        '无截止日期'
                                    }
                                </span>
                                <div class="goal-actions">
                                    <button class="btn btn-sm btn-outline-primary" onclick="updateGoal(${goal.id})">
                                        <i class="fas fa-edit"></i>
                                    </button>
                                    <button class="btn btn-sm btn-outline-danger" onclick="deleteGoal(${goal.id})">
                                        <i class="fas fa-trash"></i>
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                `;
            }).join('');

        } catch (error) {
            console.error('Failed to load goals:', error);
            toast.error('加载目标失败');
        }
    }

    getCategoryName(category) {
        const names = {
            'positive-emotion': '积极情绪',
            'engagement': '专注投入',
            'relationships': '人际关系',
            'meaning': '人生意义',
            'accomplishment': '成就感'
        };
        return names[category] || category;
    }

    async generateReport() {
        try {
            const period = document.getElementById('report-period').value;
            
            // Load PERMA data for radar chart
            const permaData = await apiService.getDataWithFallback(
                () => apiService.getPermaData(),
                apiService.getMockPermaData()
            );
            
            chartManager.createPermaRadarChart('permaRadarChart', permaData);
            
            // Load trend data
            const trendData = chartManager.generateMockTrendData();
            chartManager.createPermaTrendChart('permaTrendChart', trendData);
            
            // Load recommendations
            const recommendations = await apiService.getDataWithFallback(
                () => apiService.getPermaReport(period),
                { recommendations: apiService.getMockRecommendations() }
            );
            
            this.displayRecommendations(recommendations.recommendations || apiService.getMockRecommendations());
            
        } catch (error) {
            console.error('Failed to generate report:', error);
            toast.error('生成报告失败');
        }
    }

    displayRecommendations(recommendations) {
        const container = document.getElementById('recommendations');
        if (!container) return;

        container.innerHTML = recommendations.map((rec, index) => `
            <div class="recommendation-item mb-3 p-3" style="background: #f8f9fa; border-radius: 8px; border-left: 4px solid #4f46e5;">
                <i class="fas fa-lightbulb text-primary me-2"></i>
                ${rec}
            </div>
        `).join('');
    }

    showPage(pageId) {
        // Hide all pages
        document.querySelectorAll('.page').forEach(page => {
            page.classList.remove('active');
        });

        // Show target page
        const targetPage = document.getElementById(`${pageId}-page`);
        if (targetPage) {
            targetPage.classList.add('active');
            this.currentPage = pageId;
        }

        // Show/hide navigation
        const navbar = document.getElementById('navbar');
        if (navbar) {
            if (pageId === 'login' || pageId === 'register') {
                navbar.style.display = 'none';
            } else {
                navbar.style.display = 'block';
            }
        }

        // Update navbar active states
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });

        // Load page-specific data
        switch (pageId) {
            case 'dashboard':
                this.loadDashboardData();
                break;
            case 'goals':
                this.loadGoals();
                break;
            case 'reports':
                this.generateReport();
                break;
            case 'profile':
                this.loadProfile();
                break;
        }

        // Add fade-in animation
        if (targetPage) {
            AnimationUtils.fadeIn(targetPage);
        }
    }

    loadProfile() {
        if (this.currentUser) {
            // Populate profile form
            const fields = [
                { id: 'profile-name', value: this.currentUser.name },
                { id: 'profile-email', value: this.currentUser.email }
            ];

            fields.forEach(field => {
                const element = document.getElementById(field.id);
                if (element) element.value = field.value || '';
            });

            // Set default weights if available
            const weights = this.currentUser.permaWeights || {
                positiveEmotion: 20,
                engagement: 20,
                relationships: 20,
                meaning: 20,
                accomplishment: 20
            };

            Object.keys(weights).forEach(key => {
                const element = document.getElementById(`weight-${key.replace(/([A-Z])/g, '-$1').toLowerCase()}`);
                if (element) element.value = weights[key];
            });

            this.updateWeightTotal();
        }
    }

    showAddGoalModal() {
        const modal = new bootstrap.Modal(document.getElementById('addGoalModal'));
        modal.show();
    }

    showRecommendations() {
        this.showPage('reports');
    }

    exportReport() {
        // Mock PDF export
        toast.info('PDF导出功能正在开发中...');
    }

    logout() {
        apiService.logout();
        this.currentUser = null;
        chartManager.destroyAll();
        localStorage.removeItem('currentUser');
        window.location.href = './login.html';
    }
}

// Global functions for HTML onclick handlers
function showPage(pageId) {
    if (window.harmonizApp) {
        window.harmonizApp.showPage(pageId);
    }
}

function updateSliderValue(sliderId) {
    if (window.harmonizApp) {
        window.harmonizApp.updateSliderValue(sliderId);
    }
}

function showAddGoalModal() {
    if (window.harmonizApp) {
        window.harmonizApp.showAddGoalModal();
    }
}

function addGoal() {
    if (window.harmonizApp) {
        const form = document.getElementById('add-goal-form');
        if (form) {
            window.harmonizApp.handleAddGoal({ target: form, preventDefault: () => {} });
        }
    }
}

function generateReport() {
    if (window.harmonizApp) {
        window.harmonizApp.generateReport();
    }
}

function exportReport() {
    if (window.harmonizApp) {
        window.harmonizApp.exportReport();
    }
}

function showRecommendations() {
    if (window.harmonizApp) {
        window.harmonizApp.showRecommendations();
    }
}

function logout() {
    if (window.harmonizApp) {
        window.harmonizApp.logout();
    }
}

function updateGoal(goalId) {
    toast.info('目标更新功能正在开发中...');
}

function deleteGoal(goalId) {
    if (confirm('确定要删除这个目标吗？')) {
        toast.info('目标删除功能正在开发中...');
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.harmonizApp = new HarmonizApp();
});

// Handle page visibility changes
document.addEventListener('visibilitychange', () => {
    if (!document.hidden && window.harmonizApp && window.harmonizApp.currentPage === 'dashboard') {
        // Refresh dashboard data when user returns to the page
        setTimeout(() => {
            window.harmonizApp.loadDashboardData();
        }, 1000);
    }
});
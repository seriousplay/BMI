// API Service for Harmoniz Web App
class ApiService {
    constructor() {
        this.baseURL = 'http://localhost:5001/api';
        this.token = localStorage.getItem('authToken');
    }

    // Set auth token
    setToken(token) {
        this.token = token;
        if (token) {
            localStorage.setItem('authToken', token);
        } else {
            localStorage.removeItem('authToken');
        }
    }

    // Get auth headers
    getHeaders() {
        const headers = {
            'Content-Type': 'application/json',
        };
        
        if (this.token) {
            headers.Authorization = `Bearer ${this.token}`;
        }
        
        return headers;
    }

    // Generic API call method
    async apiCall(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: this.getHeaders(),
            ...options,
        };

        try {
            console.log(`Making ${config.method || 'GET'} request to:`, url);
            const response = await fetch(url, config);
            const data = await response.text();
            
            let parsedData;
            try {
                parsedData = JSON.parse(data);
            } catch (e) {
                parsedData = { message: data };
            }

            if (!response.ok) {
                throw new Error(parsedData.message || `HTTP error! status: ${response.status}`);
            }

            console.log('API Response:', parsedData);
            return parsedData;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // Auth methods
    async login(email, password) {
        const response = await this.apiCall('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password }),
        });
        
        if (response.token) {
            this.setToken(response.token);
        }
        
        return response;
    }

    async register(name, email, password) {
        const response = await this.apiCall('/auth/register', {
            method: 'POST',
            body: JSON.stringify({ name, email, password }),
        });
        
        if (response.token) {
            this.setToken(response.token);
        }
        
        return response;
    }

    async getCurrentUser() {
        return await this.apiCall('/auth/me');
    }

    async updateProfile(userData) {
        return await this.apiCall('/auth/update', {
            method: 'PUT',
            body: JSON.stringify(userData),
        });
    }

    logout() {
        this.setToken(null);
        localStorage.clear();
    }

    // PERMA methods
    async getPermaData() {
        return await this.apiCall('/perma');
    }

    async updatePermaData(permaData) {
        return await this.apiCall('/perma', {
            method: 'POST',
            body: JSON.stringify(permaData),
        });
    }

    async getPermaReport(period = 'week') {
        return await this.apiCall(`/perma/report?period=${period}`);
    }

    // Goals methods
    async getGoals() {
        return await this.apiCall('/goals');
    }

    async createGoal(goalData) {
        return await this.apiCall('/goals', {
            method: 'POST',
            body: JSON.stringify(goalData),
        });
    }

    async updateGoal(goalId, goalData) {
        return await this.apiCall(`/goals/${goalId}`, {
            method: 'PUT',
            body: JSON.stringify(goalData),
        });
    }

    async deleteGoal(goalId) {
        return await this.apiCall(`/goals/${goalId}`, {
            method: 'DELETE',
        });
    }

    // Check if user is authenticated
    isAuthenticated() {
        return !!this.token;
    }

    // Mock data for development when backend is not available
    getMockPermaData() {
        return {
            positiveEmotion: Math.floor(Math.random() * 40) + 60,
            engagement: Math.floor(Math.random() * 40) + 60,
            relationships: Math.floor(Math.random() * 40) + 60,
            meaning: Math.floor(Math.random() * 40) + 60,
            accomplishment: Math.floor(Math.random() * 40) + 60,
            date: new Date().toISOString().split('T')[0]
        };
    }

    getMockRecommendations() {
        return [
            "尝试每天记录3件让你感恩的事情，提升积极情绪",
            "设定每日专注时间，进行深度工作或学习",
            "每周安排一次与朋友或家人的高质量互动",
            "思考你的核心价值观，并在日常生活中体现它们",
            "设定具体的小目标，并在完成后给自己奖励"
        ];
    }

    getMockGoals() {
        return [
            {
                id: 1,
                title: "每日冥想练习",
                description: "建立稳定的冥想习惯，提升正念和专注力",
                category: "engagement",
                targetValue: 30,
                currentValue: 15,
                deadline: "2025-03-01",
                status: "active"
            },
            {
                id: 2,
                title: "增强社交联系",
                description: "每周至少与朋友见面或深度交流一次",
                category: "relationships", 
                targetValue: 12,
                currentValue: 8,
                deadline: "2025-04-01",
                status: "active"
            },
            {
                id: 3,
                title: "学习新技能",
                description: "完成在线课程，提升专业能力",
                category: "accomplishment",
                targetValue: 100,
                currentValue: 65,
                deadline: "2025-05-01",
                status: "active"
            }
        ];
    }

    async getDataWithFallback(apiCall, mockData) {
        try {
            return await apiCall();
        } catch (error) {
            console.warn('API call failed, using mock data:', error);
            return mockData;
        }
    }
}

// Create global instance
const apiService = new ApiService();
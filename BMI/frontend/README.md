# Bei Ming Intelligence Frontend

A modern Vue.js 3 frontend application for the BMI K12 personalized learning platform, designed for international school middle school students, teachers, and parents.

## 🚀 Features

### Core Features
- **Multi-Role Authentication**: Separate interfaces for students, teachers, and parents
- **AI Tutor Integration**: Real-time AI-powered learning assistance
- **Personalized Dashboards**: Role-specific views with relevant information
- **Progress Tracking**: Comprehensive learning analytics and progress visualization
- **Responsive Design**: Mobile-first approach supporting all device sizes
- **Accessibility**: WCAG 2.1 AA compliant interface

### Student Features
- Interactive AI tutor sessions
- Personalized learning paths
- Progress tracking and achievements
- Assignment management
- Course catalog and enrollment

### Teacher Features
- Class and student management
- Course design and publishing
- Student progress monitoring
- Assignment creation and grading
- Analytics dashboard

### Parent Features
- Child progress monitoring
- Communication with teachers
- Learning reports and insights
- Calendar integration

## 🛠 Tech Stack

- **Framework**: Vue.js 3 with Composition API
- **Language**: TypeScript
- **Build Tool**: Vite
- **UI Library**: Element Plus
- **Styling**: Tailwind CSS + Custom CSS
- **State Management**: Pinia
- **Charts**: ECharts
- **HTTP Client**: Axios
- **Router**: Vue Router 4

## 📁 Project Structure

```
frontend/
├── public/                 # Static assets
├── src/
│   ├── components/        # Reusable components
│   │   ├── common/       # Shared UI components
│   │   ├── layout/       # Layout components
│   │   ├── ai/           # AI tutor components
│   │   └── charts/       # Chart components
│   ├── views/            # Page components
│   │   ├── auth/         # Authentication pages
│   │   ├── student/      # Student dashboard pages
│   │   ├── teacher/      # Teacher dashboard pages
│   │   ├── parent/       # Parent dashboard pages
│   │   └── common/       # Shared pages
│   ├── stores/           # Pinia stores
│   ├── router/           # Vue Router configuration
│   ├── api/              # API service layer
│   ├── types/            # TypeScript type definitions
│   ├── utils/            # Utility functions
│   └── assets/           # Images, styles, etc.
├── package.json
├── vite.config.ts
├── tailwind.config.js
└── tsconfig.json
```

## 🚀 Getting Started

### Prerequisites

- Node.js 18+ 
- npm 8+ or yarn 1.22+

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd BMI/frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Setup environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` file with your configuration:
   ```env
   VITE_API_BASE_URL=http://localhost:8000/api
   VITE_APP_NAME=Bei Ming Intelligence
   # ... other variables
   ```

4. **Start development server**
   ```bash
   npm run dev
   ```

5. **Open in browser**
   ```
   http://localhost:5173
   ```

### Build for Production

```bash
npm run build
```

### Preview Production Build

```bash
npm run preview
```

## 🔧 Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run type-check` - Run TypeScript type checking
- `npm run lint` - Lint code with ESLint
- `npm run format` - Format code with Prettier

## 🎨 Design System

### Color Palette
- **Primary Blue**: `#667eea` (BMI Blue)
- **Primary Purple**: `#764ba2` (BMI Purple)  
- **Accent Cyan**: `#4facfe` (BMI Cyan)
- **Accent Light**: `#00f2fe` (BMI Light)

### Typography
- **Primary Font**: Inter
- **Fallback**: Microsoft YaHei, -apple-system, BlinkMacSystemFont

### Design Principles
- **Glassmorphism**: Modern glass-like UI elements
- **Gradient Aesthetics**: Subtle gradients throughout
- **Educational Focus**: Age-appropriate design for middle schoolers
- **Cultural Sensitivity**: International school considerations

## 📱 Responsive Breakpoints

- **Mobile**: < 768px
- **Tablet**: 768px - 1024px  
- **Desktop**: > 1024px
- **Large Desktop**: > 1400px

## 🔌 API Integration

The frontend integrates with the FastAPI backend through:

- **Base URL**: Configurable via `VITE_API_BASE_URL`
- **Authentication**: JWT tokens with automatic refresh
- **Error Handling**: Centralized error management
- **Request Interceptors**: Automatic token attachment
- **Response Interceptors**: Unified response processing

### API Services

```typescript
// Example API usage
import { authApi } from '@/api/auth'

const login = await authApi.login({
  email: 'user@example.com',
  password: 'password'
})
```

## 🤖 AI Tutor Integration

The AI Tutor component provides:

- **Real-time Chat**: WebSocket-based communication
- **Subject-specific Help**: Context-aware assistance
- **Session Management**: Save and restore conversations
- **Multi-format Support**: Text, code, math equations
- **Voice Input**: Speech-to-text capabilities (planned)

## 🧪 Demo Accounts

For testing purposes, use these demo accounts:

- **Student**: `student@bmi.demo` / `demo123`
- **Teacher**: `teacher@bmi.demo` / `demo123`  
- **Parent**: `parent@bmi.demo` / `demo123`

## 🌐 Internationalization

The platform supports:

- **English**: Primary language
- **Chinese**: For Chinese international schools
- **Auto-detection**: Based on user preferences

## ♿ Accessibility

- **WCAG 2.1 AA** compliance
- **Keyboard Navigation**: Full keyboard support
- **Screen Reader**: Optimized for assistive technologies
- **High Contrast**: Support for high contrast modes
- **Focus Management**: Clear focus indicators

## 🔒 Security

- **JWT Authentication**: Secure token-based auth
- **HTTPS Only**: All API calls over HTTPS
- **XSS Protection**: Content sanitization
- **CSRF Protection**: Anti-CSRF tokens
- **Input Validation**: Client-side validation

## 📈 Performance

- **Code Splitting**: Automatic route-based splitting
- **Lazy Loading**: Components loaded on demand
- **Image Optimization**: Responsive images
- **Bundle Analysis**: Webpack bundle analyzer
- **Caching**: Service worker caching (planned)

## 🧪 Testing

Testing setup (planned):

- **Unit Tests**: Vue Test Utils + Jest
- **Component Tests**: Testing Library
- **E2E Tests**: Playwright
- **Visual Tests**: Chromatic

## 📦 Deployment

### Docker Deployment

```dockerfile
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
```

### Static Hosting

The built files can be deployed to:

- **Netlify**: Automatic deployments
- **Vercel**: Edge network deployment
- **AWS S3**: S3 + CloudFront
- **GitHub Pages**: Free hosting option

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make your changes
4. Run tests: `npm run test`
5. Commit changes: `git commit -am 'Add new feature'`
6. Push to branch: `git push origin feature/new-feature`
7. Create a Pull Request

### Coding Standards

- **ESLint**: Follow configured rules
- **Prettier**: Use for code formatting  
- **TypeScript**: Strict mode enabled
- **Comments**: Document complex logic
- **Naming**: Use descriptive names

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Vue.js Team**: For the amazing framework
- **Element Plus**: For the comprehensive UI library
- **Tailwind CSS**: For the utility-first CSS framework
- **ECharts**: For beautiful charts and visualizations
- **International Schools**: For inspiring educational innovation

## 📞 Support

For support and questions:

- **Email**: support@bmi-edu.com
- **Documentation**: [docs.bmi-edu.com](https://docs.bmi-edu.com)
- **Issues**: GitHub Issues
- **Discord**: BMI Community Server

---

**Built with ❤️ for the future of education**
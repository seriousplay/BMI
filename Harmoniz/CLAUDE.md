# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Server (Node.js/Express)
```bash
cd server
npm install           # Install dependencies
npm run dev          # Start development server (uses nodemon)
npm start            # Start production server
npm test             # Run tests with Jest
npm run migrate      # Run database migrations
npm run seed         # Seed database with initial data
```

### Mobile Client (React Native)
```bash
cd client/mobile
npm install          # Install dependencies
npm start            # Start Metro bundler
npm run android      # Run on Android
npm run ios          # Run on iOS
npm test             # Run Jest tests
npm run lint         # Run ESLint
```

### Docker Development
```bash
docker-compose up --build  # Start all services (backend, PostgreSQL, Redis)
```

### Testing
Use the provided test script:
```bash
./run_tests.sh           # Run all tests
./run_tests.sh -b        # Run backend tests only
./run_tests.sh -f        # Run frontend tests only
```

## Architecture Overview

Harmoniz is a mental health and wellbeing tracking application based on the PERMA model (Positive emotions, Engagement, Relationships, Meaning, Accomplishment). The project follows a full-stack architecture with clear separation between client and server components.

### Core Components

**Backend (server/)**
- Node.js/Express REST API
- PostgreSQL with Sequelize ORM
- JWT authentication with bcrypt password hashing
- Controllers follow MVC pattern: `authController.js`, `permaController.js`
- Models: `User.js`, `Perma.js` 
- Middleware: authentication (`auth.js`)
- Database config uses environment variables

**Mobile Client (client/mobile/)**
- React Native with TypeScript
- Currently basic implementation with sample screens
- Redux for state management (as per documentation)
- Planned screens: Login, Register, Home, PERMA Report, Goal Setting, Community, Profile

**Database**
- PostgreSQL as primary database
- Redis for caching
- Migrations and seeders managed via Sequelize CLI

### Key Features (Per Documentation)
- PERMA model-based life balance assessment
- Personalized goal setting and tracking
- Social sharing and community features
- Push notifications
- Gamification with badges and points
- Mentor support system

### Configuration
- Environment variables configured via `.env` files
- Docker Compose orchestrates PostgreSQL, Redis, and backend services
- Default ports: Backend (5000), PostgreSQL (5432), Redis (6379)

## Development Notes

The mobile app currently contains only boilerplate React Native code. The actual PERMA-based features described in the documentation and templates are not yet implemented.

The server has basic authentication and PERMA API endpoints implemented, following the documented API structure for user registration/login and PERMA data management.
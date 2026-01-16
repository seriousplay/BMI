# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**天道决策 (Dao Decision)** is a divination and decision-making web application that combines traditional Chinese metaphysics (I Ching hexagrams, Bazi八字) with modern AI analysis. The app provides personalized spiritual guidance, fortune analysis, and decision tracking based on users' birth data and hexagram readings.

**Tech Stack:**
- Frontend: React 19 + TypeScript + Vite
- Styling: Tailwind CSS (custom design system with traditional Chinese aesthetics)
- Backend: Supabase (authentication, database)
- AI Services: Multiple providers (Tongyi/Qwen, Zhipu/GLM, DeepSeek, Gemini)
- Deployment: AWS EC2 with PM2/Nginx

## Development Commands

### Essential Commands

```bash
# Install dependencies
npm install

# Run development server (port 3000)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Deployment Commands

```bash
# Deploy to AWS EC2 (requires SSH key daodecision.pem)
./deploy.sh

# On server: start with PM2
pm2 start ecosystem.config.js

# On server: restart after updates
pm2 restart daodecision
```

## Code Architecture

### Core Application Flow

1. **App.tsx**: Main application orchestrator
   - Manages authentication state via `AuthContext`
   - Routes between six main views: divination, journal, timeline, profile, spiritual, followup
   - Orchestrates 7-step divination flow: onboarding → profile → scenario selection → question input → meditation → coin toss → AI analysis

2. **Multi-Step Divination Process**
   - Step 1-2: User onboarding and profile setup
   - Step 3: Scenario selection (career, wealth, relationship, health, general)
   - Step 4: Question formulation
   - Step 5: Meditation/energy synchronization animation
   - Step 6: Hexagram generation via coin toss (6 lines)
   - Step 7: AI-powered interpretation combining hexagram, Bazi, and historical references

### Service Layer Architecture

**AI Services** (`services/aiModelService.ts`)
- Factory pattern for multiple AI providers (Tongyi, Zhipu, DeepSeek, Gemini)
- Abstract `BaseAIService` class with provider-specific implementations
- Methods: `generate()`, `generateJSON()`, `streamGenerate()`
- Handles API key management and provider-specific request formats

**Bazi Calculation** (`services/baziService.ts`)
- Calculates Four Pillars of Destiny (年月日时) from birth data
- Uses `lunar-javascript` library for accurate Chinese calendar conversion
- Implements true solar time correction based on longitude
- Computes Wu Xing (五行) elements and their relationships
- Generates Da Yun (大运) fortune cycles (10-year periods)

**Storage Service** (`services/storageService.ts`)
- Supabase integration for persistent data
- Manages user profiles, divination records, and spiritual profiles
- Local caching strategy for offline support

**Energy Analysis Services**
- `energyAnalysisService.ts`: Calculates life energy curves based on Bazi and Da Yun
- `fortuneAnalysisService.ts`: Comprehensive fortune pattern analysis
- `fatePatternService.ts`: Identifies destiny patterns (strong/weak body, special formations)

**Decision Tracking** (`services/decisionFollowUpService.ts`)
- Creates follow-up records for divination decisions
- Tracks outcomes and user reflections over time

### Component Architecture

**Core Components:**
- `CoinToss.tsx`: Interactive hexagram line generation (6 lines via coin mechanics)
- `HexagramView.tsx`: Visual display of hexagram structure (solid/broken lines)
- `ReportView.tsx`: AI interpretation results with Markdown rendering
- `TimelineView.tsx`: Life energy curve visualization with Recharts
- `ProfileSettings.tsx`: User profile management with location/timezone support

**V2 Enhanced Components:**
- `FollowUpView.tsx`: Decision outcome tracking and reflection
- `SpiritualProfileView.tsx`: Personalized destiny chart and insights
- `FortuneAnalysisView.tsx`: Comprehensive life pattern analysis

### State Management

- **AuthContext**: Centralized authentication state (Supabase Auth)
- **ModalContext**: Global modal management for overlays
- **Component-level state**: React hooks for UI interactions
- **Local Storage**: Caching for user profiles and AI provider preferences

### Type System

**Core Types** (`types.ts`):
- `UserProfile`: Birth data (date, time, location coordinates, timezone)
- `BaziChart`: Four Pillars data structure with Wu Xing elements
- `DivinationState`: Current divination session state
- `DivinationRecord`: Historical divination records
- `DestinyEnergyPoint`: Energy curve data points
- `AIProviderConfig`: AI service configuration

## Environment Configuration

Required environment variables (see `.env.example`):

```bash
# Supabase
VITE_SUPABASE_URL=
VITE_SUPABASE_ANON_KEY=

# AI Providers (at least one required)
VITE_TONGYI_API_KEY=     # Alibaba Qwen
VITE_ZHIPU_API_KEY=      # GLM-4
VITE_DEEPSEEK_API_KEY=   # DeepSeek
VITE_GEMINI_API_KEY=     # Google Gemini

# Optional
VITE_SENTRY_DSN=         # Error tracking
```

## Development Principles

### Problem-Solving Approach
Following the project's philosophy (from parent CLAUDE.md):
- Don't rush to temporary solutions or fallbacks
- Understand the root cause first
- Form hypotheses and verify systematically
- Solve problems fundamentally, not with patches
- Never be superficial - trace issues to their source

### Code Standards
- TypeScript strict mode enabled
- Component composition over inheritance
- Services handle business logic, components handle UI
- Prefer functional components with hooks
- Use custom Tailwind classes for design system consistency
- Minimal external dependencies

### AI Integration Best Practices
- Always check API key availability before calls
- Handle provider-specific response formats
- Implement graceful fallbacks for AI failures
- Cache AI responses when appropriate
- Use structured JSON output for predictable parsing

## Important Implementation Notes

### Bazi Calculation Accuracy
- Always use true solar time correction (`getTrueSolarTime()`) for hour pillar accuracy
- Birth longitude affects time-based calculations significantly
- The `lunar-javascript` library handles complex calendar conversions

### Hexagram System
- Lines are generated bottom-to-top (line 1 at bottom, line 6 at top)
- Line values: 6 (Old Yin), 7 (Young Yang), 8 (Young Yin), 9 (Old Yang)
- Changing lines (6, 9) generate transformed hexagrams

### AI Prompt Engineering
- Prompts combine multiple data sources: hexagram, Bazi, historical references, user question
- Response format: structured JSON with Markdown analysis
- Context window management: limit input to essential data

### Performance Optimization
- Vite code-splitting configured in `vite.config.ts` (vendor chunks)
- Lazy load non-critical components
- Recharts: use lightweight configurations for timeline charts
- Image optimization: use modern formats (WebP) where possible

## Deployment Architecture

**Production Stack:**
- AWS EC2 instance (Ubuntu)
- PM2 for process management
- Nginx as reverse proxy (recommended for production)
- Static files served from `dist/` directory

**Key Files:**
- `ecosystem.config.js`: PM2 process configuration
- `deploy.sh`: Automated deployment script
- `DEPLOYMENT_GUIDE.md`: Complete deployment instructions

## Testing Strategy

While no formal test framework is configured:
- Manual testing for divination flow completion
- Bazi calculation validation against known birth data
- AI provider response verification
- Cross-browser compatibility checks
- Mobile responsiveness testing

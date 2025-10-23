# React + Vite + TypeScript + TailwindCSS Starter

A modern React frontend foundation with TypeScript, TailwindCSS, React Router, and state management.

## 🚀 Features

- ⚡️ **Vite** - Lightning fast build tool and dev server
- ⚛️ **React 18** - Modern React with hooks and concurrent features
- 🎨 **TailwindCSS** - Utility-first CSS framework with custom theme
- 📘 **TypeScript** - Type-safe development with full IntelliSense
- 🧭 **React Router** - Client-side routing
- 🐻 **Zustand** - Lightweight state management
- 📡 **Axios** - HTTP client with interceptors
- ✨ **ESLint + Prettier** - Code quality and consistent formatting
- 🪝 **Husky + lint-staged** - Git hooks for pre-commit validation
- 🎭 **Theme Support** - Light/dark mode with system preference detection

## 📁 Project Structure

```
src/
├── components/       # React components
│   ├── common/      # Reusable UI components (Button, Card, etc.)
│   └── layout/      # Layout components (Container, MainLayout)
├── pages/           # Page components
├── hooks/           # Custom React hooks
├── services/        # API services and external integrations
├── store/           # Global state management (Zustand)
├── types/           # TypeScript type definitions
├── utils/           # Utility functions
├── lib/             # Library configurations and providers
├── config/          # App configuration (env variables, etc.)
└── styles/          # Global styles and theme
```

## 🛠️ Getting Started

### Prerequisites

- Node.js 18+ and npm

### Installation

```bash
npm install
```

### Development

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

### Build

```bash
npm run build
```

### Preview Production Build

```bash
npm run preview
```

## 📜 Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint
- `npm run lint:fix` - Fix ESLint errors
- `npm run format` - Format code with Prettier
- `npm run format:check` - Check code formatting
- `npm run type-check` - Run TypeScript type checking

## 🎨 Styling

The project uses TailwindCSS with a custom theme configuration. Color tokens are defined using CSS variables for easy theming:

- `--primary`, `--secondary`, `--accent` - Brand colors
- `--background`, `--foreground` - Base colors
- `--muted`, `--card`, `--popover` - Surface colors
- `--destructive` - Error states
- `--border`, `--input`, `--ring` - UI element colors

## 🌐 Environment Variables

Create a `.env` file based on `.env.example`:

```env
VITE_API_BASE_URL=http://localhost:3000/api
VITE_APP_NAME=React Vite App
VITE_APP_ENV=development
```

Access environment variables in your code:

```typescript
import { env } from './config/env'

console.log(env.apiBaseUrl)
```

## 🔧 State Management

The app uses Zustand for state management. Example store is available at `src/store/useAppStore.ts`:

```typescript
import { useAppStore } from './store/useAppStore'

function Component() {
  const { user, setUser } = useAppStore()
  // Use state...
}
```

## 📡 API Client

An Axios-based API client is configured with interceptors:

```typescript
import { apiClient } from './services/api'

const data = await apiClient.get('/endpoint')
```

## 🎭 Theme

Toggle between light/dark themes:

```typescript
import { useTheme } from './lib/ThemeProvider'

function Component() {
  const { theme, setTheme } = useTheme()
  
  return (
    <button onClick={() => setTheme(theme === 'light' ? 'dark' : 'light')}>
      Toggle Theme
    </button>
  )
}
```

## 📝 Code Quality

Pre-commit hooks automatically:
- Lint and fix code with ESLint
- Format code with Prettier
- Validate TypeScript types

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Ensure all checks pass (`npm run lint`, `npm run type-check`)
4. Commit your changes (pre-commit hooks will run automatically)
5. Push and create a pull request

## 📄 License

MIT

# Architecture Overview

## Frontend Foundation

This project is a modern React application built with Vite, TypeScript, and TailwindCSS v4.

## Tech Stack

- **Vite 7**: Lightning-fast build tool and development server
- **React 18**: Modern React with concurrent features
- **TypeScript 5**: Type-safe development with strict mode
- **TailwindCSS v4**: Utility-first CSS framework with CSS-based configuration
- **React Router v7**: Declarative routing
- **Zustand**: Lightweight state management
- **Axios**: Promise-based HTTP client

## Project Structure

### `/src/components`
Reusable React components organized by purpose:
- **`/common`**: Generic UI components (Button, Card) used throughout the app
- **`/layout`**: Layout components (Container, MainLayout) for page structure

### `/src/pages`
Page-level components that map to routes:
- `HomePage.tsx` - Landing page
- `AboutPage.tsx` - About page

### `/src/hooks`
Custom React hooks for reusable logic:
- `useApi.ts` - Generic hook for API calls with loading states
- `useMediaQuery.ts` - Hook for responsive design queries

### `/src/services`
External service integrations:
- `api.ts` - Axios client with interceptors for auth and error handling

### `/src/store`
Zustand stores for global state:
- `useAppStore.ts` - Main application state (user, theme, auth)

### `/src/types`
TypeScript type definitions:
- Common interfaces for API responses, errors, pagination

### `/src/utils`
Utility functions:
- `cn.ts` - TailwindCSS class name merging utility

### `/src/lib`
Library configurations and providers:
- `ThemeProvider.tsx` - Theme context provider
- `useTheme.ts` - Theme hook

### `/src/config`
Application configuration:
- `env.ts` - Centralized environment variable access

## Styling Approach

### TailwindCSS v4
The project uses TailwindCSS v4, which has a new CSS-first configuration approach:

1. **CSS Configuration**: Theme is defined in `src/index.css` using `@theme` directive
2. **Semantic Colors**: Uses CSS variables for theme tokens (background, foreground, primary, etc.)
3. **Dark Mode**: Implemented via `prefers-color-scheme` media query
4. **Responsive Design**: Uses Tailwind's responsive utilities (sm:, md:, lg:, xl:)

### Theme System
- Light/dark mode support with system preference detection
- Customizable via ThemeProvider context
- Colors defined as HSL values for easy manipulation

## State Management

### Zustand
- Lightweight alternative to Redux
- Simple API with hooks
- Supports middleware (devtools, persist)
- Example store at `src/store/useAppStore.ts`

### Context API
- Used for cross-cutting concerns (theme)
- ThemeProvider wraps the app

## API Integration

### Axios Client
- Centralized API client in `src/services/api.ts`
- Request interceptor adds auth token
- Response interceptor handles 401 errors
- Base URL configured via environment variables

### Custom Hooks
- `useApi` hook for component-level API calls
- Manages loading, error, and success states
- Provides execute/reset functions

## Routing

React Router v7 for client-side routing:
- BrowserRouter for history-based routing
- Routes defined in App.tsx
- Nested routes supported via MainLayout

## Code Quality

### ESLint
- Flat config format (ESLint v9)
- TypeScript-aware rules
- React Hooks rules
- Prettier integration

### Prettier
- Enforces consistent code style
- Single quotes, no semicolons
- 100 character line width
- Integrated with ESLint

### Husky + lint-staged
- Pre-commit hooks run automatically
- Lints and formats staged files
- Prevents committing poorly formatted code

## Environment Variables

Vite uses `VITE_` prefix for environment variables:
- `VITE_API_BASE_URL` - API endpoint
- `VITE_APP_NAME` - Application name
- `VITE_APP_ENV` - Environment (development/production)

Access via `import.meta.env` or `src/config/env.ts`

## TypeScript Configuration

### Key Settings
- `verbatimModuleSyntax: true` - Requires type-only imports
- Strict mode enabled
- Path aliases could be added via `tsconfig.json`

### Type Imports
Always use `import type` for type-only imports:
```typescript
import type { ReactNode } from 'react'
```

## Development Workflow

1. **Start dev server**: `npm run dev`
2. **Make changes**: Hot module replacement (HMR) updates instantly
3. **Type checking**: `npm run type-check`
4. **Linting**: `npm run lint` or `npm run lint:fix`
5. **Formatting**: `npm run format`
6. **Commit**: Pre-commit hooks run automatically
7. **Build**: `npm run build` creates production bundle

## Performance Considerations

- Code splitting via dynamic imports (React.lazy)
- Tree shaking via ES modules
- CSS purging via TailwindCSS
- Vite's fast refresh for development
- Production builds are minified and optimized

## Future Enhancements

Consider adding:
- **Testing**: Vitest + React Testing Library
- **E2E Testing**: Playwright or Cypress
- **Storybook**: Component documentation
- **Error Boundary**: React error boundaries
- **Analytics**: Event tracking
- **PWA**: Service worker support
- **i18n**: Internationalization

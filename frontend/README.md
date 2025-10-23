# Frontend - React + Vite

React frontend application built with Vite.

## Setup

### Install Dependencies

```bash
npm install
```

## Running the Application

### Development Server

```bash
npm run dev
```

The application will be available at http://localhost:5173

### Production Build

Build the application:
```bash
npm run build
```

Preview the production build:
```bash
npm run preview
```

## Development

### Code Quality

Run ESLint:
```bash
npm run lint
```

Fix ESLint issues:
```bash
npm run lint:fix
```

Format code with Prettier:
```bash
npm run format
```

Check formatting:
```bash
npm run format:check
```

## Project Structure

```
frontend/
├── public/           # Static assets
│   └── vite.svg     # Vite logo
├── src/
│   ├── App.jsx      # Main application component
│   ├── App.css      # App styles
│   ├── main.jsx     # Application entry point
│   └── index.css    # Global styles
├── index.html       # HTML template
├── vite.config.js   # Vite configuration
├── .eslintrc.cjs    # ESLint configuration
├── .prettierrc      # Prettier configuration
├── package.json     # Dependencies and scripts
└── README.md        # This file
```

## API Integration

The frontend is configured to proxy API requests to the backend:
- API requests to `/api/*` are proxied to `http://localhost:8000`
- CORS is configured on the backend to allow requests from `http://localhost:5173`

Example API call:
```javascript
fetch('/api/endpoint')
  .then(res => res.json())
  .then(data => console.log(data))
```

## Technologies

- **React 18** - UI library
- **Vite 5** - Build tool and dev server
- **ESLint** - Linting
- **Prettier** - Code formatting

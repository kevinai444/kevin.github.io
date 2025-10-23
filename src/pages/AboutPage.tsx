import { Card, CardContent, CardHeader, CardTitle } from '../components/common/Card'

export function AboutPage() {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-4xl font-bold tracking-tight text-foreground">About</h1>
        <p className="mt-4 text-lg text-muted-foreground">
          Learn more about this React + Vite + TailwindCSS starter template
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Tech Stack</CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="space-y-2 text-sm text-muted-foreground">
            <li>⚡️ Vite - Lightning fast build tool</li>
            <li>⚛️ React 18 - Modern React with hooks</li>
            <li>🎨 TailwindCSS - Utility-first CSS framework</li>
            <li>📘 TypeScript - Type-safe development</li>
            <li>🧭 React Router - Client-side routing</li>
            <li>🐻 Zustand - Lightweight state management</li>
            <li>📡 Axios - HTTP client</li>
            <li>✨ ESLint + Prettier - Code quality and formatting</li>
          </ul>
        </CardContent>
      </Card>
    </div>
  )
}

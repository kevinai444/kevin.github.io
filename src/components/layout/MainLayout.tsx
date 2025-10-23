import type { ReactNode } from 'react'
import { Container } from './Container'

interface MainLayoutProps {
  children: ReactNode
}

export function MainLayout({ children }: MainLayoutProps) {
  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border">
        <Container>
          <div className="flex h-16 items-center justify-between">
            <div className="flex items-center">
              <h1 className="text-xl font-bold text-foreground">React Vite App</h1>
            </div>
            <nav className="flex items-center gap-4">
              <a href="/" className="text-sm font-medium text-foreground hover:text-primary">
                Home
              </a>
              <a href="/about" className="text-sm font-medium text-foreground hover:text-primary">
                About
              </a>
            </nav>
          </div>
        </Container>
      </header>
      <main className="flex-1">
        <Container className="py-8">{children}</Container>
      </main>
      <footer className="border-t border-border">
        <Container>
          <div className="flex h-16 items-center justify-center">
            <p className="text-sm text-muted-foreground">
              © 2024 React Vite App. All rights reserved.
            </p>
          </div>
        </Container>
      </footer>
    </div>
  )
}

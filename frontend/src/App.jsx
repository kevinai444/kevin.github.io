import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetch('/api/')
      .then((res) => res.json())
      .then((data) => {
        setMessage(data.message)
        setLoading(false)
      })
      .catch((error) => {
        console.error('Error fetching data:', error)
        setLoading(false)
      })
  }, [])

  return (
    <div className="app">
      <header className="app-header">
        <h1>Full-Stack Application</h1>
        <p>FastAPI + React + Vite</p>
      </header>
      <main className="app-main">
        {loading ? (
          <p>Loading...</p>
        ) : (
          <div className="api-response">
            <h2>API Response:</h2>
            <p>{message || 'No message received'}</p>
          </div>
        )}
      </main>
    </div>
  )
}

export default App

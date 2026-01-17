import { useState } from 'react'
import ChatInterface from './components/ChatInterface'
import './App.css'

function App() {
    return (
        <div className="app-container">
            <header className="app-header">
                <h1>凡人修仙传 · 韩立 AI</h1>
            </header>
            <main>
                <ChatInterface />
            </main>
        </div>
    )
}

export default App

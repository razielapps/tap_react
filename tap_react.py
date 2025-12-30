#!/usr/bin/env python3
import subprocess
from pathlib import Path

# ------------------------------
# Define paths
# ------------------------------
CURRENT_DIR = Path.cwd()
FRONTEND = CURRENT_DIR / "frontend"
SRC = FRONTEND / "src"

def run(cmd, cwd=None):
    print(f"→ {cmd}")
    subprocess.check_call(cmd, shell=True, cwd=cwd)

# ------------------------------
# INIT VITE (TS + SWC)
# ------------------------------
if FRONTEND.exists():
    print("⚠️ 'frontend' folder exists. Remove or rename it before running this script.")
    exit(1)

run("npm create vite@latest frontend -- --template react-swc-ts", cwd=CURRENT_DIR)
run("npm install", cwd=FRONTEND)

# ------------------------------
# CORE DEPENDENCIES
# ------------------------------
# Updated dependencies to include @tailwindcss/postcss for Tailwind v4+
deps = [
    "@mui/material",
    "@mui/icons-material",
    "@emotion/react",
    "@emotion/styled",
    "tailwindcss@^4.0.0",
    "@tailwindcss/postcss@^4.0.0",  # Required for Tailwind v4 with PostCSS
    "postcss",
    "autoprefixer",
    "zustand",
    "@tanstack/react-query",
    "react-hook-form",
    "@hookform/resolvers",
    "zod",
    "ag-grid-react",
    "ag-grid-community",
    "recharts",
    "react-router-dom",
    "jwt-decode",
    "@formkit/auto-animate",
    "lucide-react",
    "axios",
]

dev_deps = [
    "vite-plugin-checker",
    "vite-tsconfig-paths",
    "vitest",
    "@testing-library/react",
    "@testing-library/jest-dom",
    "eslint",
    "prettier",
]

run(f"npm install {' '.join(deps)}", cwd=FRONTEND)
run(f"npm install -D {' '.join(dev_deps)}", cwd=FRONTEND)

# ------------------------------
# TAILWIND CONFIG (UPDATED FOR v4+)
# ------------------------------
SRC.mkdir(parents=True, exist_ok=True)

# tailwind.config.js - Updated for v4
(FRONTEND / "tailwind.config.js").write_text("""
/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: { extend: {} },
  plugins: [],
}
""")

# postcss.config.cjs - Updated to use @tailwindcss/postcss
(FRONTEND / "postcss.config.cjs").write_text("""
module.exports = {
  plugins: {
    '@tailwindcss/postcss': {},
    'autoprefixer': {},
  }
}
""")

# index.css
(SRC / "index.css").write_text("""
@import 'tailwindcss';

/* Custom base styles if needed */
@layer base {
  /* Add custom base styles here */
}

@layer components {
  /* Add custom component classes here */
}

@layer utilities {
  /* Add custom utility classes here */
}
""")

# ------------------------------
# VITE CONFIG (PRODUCTION) - UPDATED WITH CSS OPTIMIZATION
# ------------------------------
(FRONTEND / "vite.config.ts").write_text("""
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'
import tsconfigPaths from 'vite-tsconfig-paths'

export default defineConfig({
  plugins: [
    react(),
    tsconfigPaths()
  ],
  build: {
    outDir: 'dist',
    sourcemap: false,
    chunkSizeWarningLimit: 1600,
    cssMinify: true,
  },
  server: {
    port: 5173,
    strictPort: true
  },
  css: {
    postcss: './postcss.config.cjs'
  }
})
""")

# ------------------------------
# ROUTER / QUERY / AUTH BOOTSTRAP
# ------------------------------
(SRC / "main.tsx").write_text("""
import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from './App'
import './index.css'

const queryClient = new QueryClient()

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </QueryClientProvider>
  </React.StrictMode>
)
""")

(SRC / "App.tsx").write_text("""
import { Routes, Route } from 'react-router-dom'
import Home from './components/Home/Home'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
    </Routes>
  )
}
""")

# ------------------------------
# COMPONENT CONVENTION
# ------------------------------
HOME = SRC / "components/Home"
HOME.mkdir(parents=True, exist_ok=True)

(HOME / "Home.tsx").write_text("""
export default function Home() {
  return (
    <div className="p-6 text-xl font-semibold">
      Production Ready Vite + React Frontend
    </div>
  )
}
""")

(HOME / "Home.css").write_text("""
/* Component scoped styles */
""")

# ------------------------------
# AXIOS + AUTH CLIENT
# ------------------------------
(SRC / "lib").mkdir(exist_ok=True)

(SRC / "lib/api.ts").write_text("""
import axios from 'axios'

export const api = axios.create({
  baseURL: '/api/',
  withCredentials: true,
})
""")

# ------------------------------
# ADD PACKAGE.JSON SCRIPTS UPDATE TO HANDLE TAILWIND v4
# ------------------------------
import json

# Read the existing package.json
package_json_path = FRONTEND / "package.json"
with open(package_json_path, 'r') as f:
    package_data = json.load(f)

# Update scripts to ensure proper build process
package_data['scripts'] = {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "lint": "eslint . --ext ts,tsx --report-unused-disable-directives --max-warnings 0",
    "test": "vitest"
}

# Write back the updated package.json
with open(package_json_path, 'w') as f:
    json.dump(package_data, f, indent=2)

# ------------------------------
# ADDITIONAL CONFIGURATION FILES FOR BETTER ERROR HANDLING
# ------------------------------

# Create a .browserslistrc for better autoprefixer compatibility
(FRONTEND / ".browserslistrc").write_text("""
defaults
last 2 versions
not dead
not < 0.5%
not ie 11
""")

# ------------------------------
# DJANGO INTEGRATION README
# ------------------------------
(CURRENT_DIR / "README.md").write_text("""
# Django + Vite Frontend

## Development
cd frontend
npm run dev

## Build for Production
cd frontend
npm run build

## Django settings.py Configuration
STATICFILES_DIRS = [BASE_DIR / "frontend/dist"]
TEMPLATES DIR should point to index.html
Use Whitenoise for static file serving

## urls.py Configuration
re_path(r'^.*$', TemplateView.as_view(template_name='index.html'))

## Notes
- Tailwind CSS v4+ is configured with @tailwindcss/postcss plugin
- PostCSS configuration uses CommonJS format for compatibility
- All builds are optimized for production with minified CSS
""")

# ------------------------------
# TEST BUILD WITH ERROR HANDLING
# ------------------------------
print("\n🚀 Running production build...")
try:
    run("npm run build", cwd=FRONTEND)
    print("\n✅ Frontend bootstrap complete!")
    print("✅ Production build successful!")
    print("➡ Project available at ./frontend")
    print("➡ Django will serve ./frontend/dist automatically if STATICFILES_DIRS is set")
    print("➡ Developers can now focus on building components and features")
except subprocess.CalledProcessError as e:
    print(f"\n⚠️  Build failed with error: {e}")
    print("\nTroubleshooting steps:")
    print("1. Check Node.js version (requires Node 18+): node --version")
    print("2. Try manually installing dependencies:")
    print("   cd frontend && npm install")
    print("3. If Tailwind CSS issues persist, try:")
    print("   cd frontend && npm install tailwindcss@latest @tailwindcss/postcss@latest")
    print("4. Run build manually to see detailed errors:")
    print("   cd frontend && npm run build")
    exit(1)

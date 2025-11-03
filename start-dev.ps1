# CCNS - Development Startup Script (Windows PowerShell)
# Run this with: .\start-dev.ps1

Write-Host "🚀 Starting CCNS Development Environment..." -ForegroundColor Cyan
Write-Host ""

# Check if .env file exists
if (-not (Test-Path .env)) {
    Write-Host "⚠️  No .env file found. Creating from .env.example..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✅ Created .env file. Please configure it with your settings." -ForegroundColor Green
    Write-Host ""
}

# Backend setup
Write-Host "📦 Setting up Django backend..." -ForegroundColor Blue
python manage.py makemigrations
python manage.py migrate
Write-Host "✅ Database migrations complete" -ForegroundColor Green
Write-Host ""

# Check if frontend dependencies are installed
if (-not (Test-Path frontend/node_modules)) {
    Write-Host "📦 Installing frontend dependencies..." -ForegroundColor Blue
    Set-Location frontend
    npm install
    Set-Location ..
    Write-Host "✅ Frontend dependencies installed" -ForegroundColor Green
    Write-Host ""
}

# Start both servers
Write-Host "🌐 Starting servers..." -ForegroundColor Blue
Write-Host ""
Write-Host "Backend will run on: http://localhost:8000" -ForegroundColor Cyan
Write-Host "Frontend will run on: http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop both servers" -ForegroundColor Yellow
Write-Host ""

# Start Django backend in a new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "python manage.py runserver"

# Wait a moment for backend to start
Start-Sleep -Seconds 2

# Start React frontend in a new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm start"

Write-Host "✅ Both servers started in separate windows" -ForegroundColor Green
Write-Host "Close the PowerShell windows to stop the servers" -ForegroundColor Yellow

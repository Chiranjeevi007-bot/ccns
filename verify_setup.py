#!/usr/bin/env python3
"""
CCNS Setup Verification Script
Checks if the environment is properly configured for running the application
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.9+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        return False, f"Python 3.9+ required, found {version.major}.{version.minor}"
    return True, f"Python {version.major}.{version.minor}.{version.micro} ✓"

def check_django():
    """Check if Django is installed"""
    try:
        import django
        return True, f"Django {django.get_version()} ✓"
    except ImportError:
        return False, "Django not installed. Run: pip install -r requirements.txt"

def check_env_file():
    """Check if .env file exists"""
    if Path('.env').exists():
        return True, ".env file exists ✓"
    else:
        return False, ".env file missing. Run: cp .env.example .env"

def check_database():
    """Check if database is migrated"""
    if Path('db.sqlite3').exists():
        return True, "Database file exists ✓"
    else:
        return False, "Database not found. Run: python manage.py migrate"

def check_frontend_deps():
    """Check if frontend node_modules exists"""
    if Path('frontend/node_modules').exists():
        return True, "Frontend dependencies installed ✓"
    else:
        return False, "Frontend deps missing. Run: cd frontend && npm install"

def check_requirements():
    """Check if all required packages are installed"""
    required = [
        ('django', 'Django'),
        ('rest_framework', 'Django REST Framework'),
        ('corsheaders', 'django-cors-headers'),
        ('cryptography', 'cryptography'),
    ]
    
    missing = []
    for module, name in required:
        try:
            __import__(module)
        except ImportError:
            missing.append(name)
    
    if missing:
        return False, f"Missing packages: {', '.join(missing)}"
    return True, "All required packages installed ✓"

def main():
    print("=" * 60)
    print("CCNS Setup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Django Installation", check_django),
        ("Environment File", check_env_file),
        ("Database Setup", check_database),
        ("Python Packages", check_requirements),
        ("Frontend Dependencies", check_frontend_deps),
    ]
    
    all_passed = True
    
    for name, check_func in checks:
        passed, message = check_func()
        status = "✓" if passed else "✗"
        print(f"{status} {name}: {message}")
        if not passed:
            all_passed = False
    
    print()
    print("=" * 60)
    
    if all_passed:
        print("✓ All checks passed! You're ready to run the application.")
        print()
        print("To start the development servers:")
        print()
        print("  Windows:  .\\start-dev.ps1")
        print("  Unix/Mac: ./start-dev.sh")
        print()
        print("Or manually:")
        print("  Terminal 1: python manage.py runserver")
        print("  Terminal 2: cd frontend && npm start")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())

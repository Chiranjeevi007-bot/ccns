# 🚀 CCNS Quick Start Guide

## Start in 3 Steps

### Step 1: Install Frontend Dependencies
```powershell
cd frontend
npm install
cd ..
```

### Step 2: Verify Setup
```powershell
python verify_setup.py
```

### Step 3: Start the Application

**Option A - Automated (Opens 2 Windows):**
```powershell
.\start-dev.ps1
```

**Option B - Manual (2 Separate Terminals):**

Terminal 1 (Backend):
```powershell
python manage.py runserver
```

Terminal 2 (Frontend):
```powershell
cd frontend
npm start
```

## Access Points
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/api/
- **Admin Panel**: http://localhost:8000/admin/

## Test the Application

1. **Register**: Create a new account at http://localhost:3000/register
2. **Check Email**: Public key will be sent to your email (check console if email not configured)
3. **Login**: Sign in with your credentials
4. **Explore**: Try uploading files, sending messages, managing keys

## Need Help?

- Read `VERIFICATION_REPORT.md` for detailed analysis
- Read `README_PRODUCTION.md` for full documentation
- Check `.env` file for configuration
- Run `python verify_setup.py` to diagnose issues

## Common Issues

**Issue**: npm command not found
**Fix**: Install Node.js from https://nodejs.org/

**Issue**: PowerShell execution policy error
**Fix**: Run as admin: `Set-ExecutionPolicy RemoteSigned`

**Issue**: Port 8000 or 3000 already in use
**Fix**: Kill the process or use different ports

## Features to Test

✅ User Registration & Login
✅ File Upload (Encrypted)
✅ File Download
✅ Send Encrypted Message
✅ View Inbox
✅ Manage Contacts
✅ Update Public Key
✅ View Audit Log

---

**🎉 Enjoy Your Secure Communication Platform!**

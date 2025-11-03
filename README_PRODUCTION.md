# CCNS - Confidential Communication and Network Security

## 🔐 Enterprise-Grade Secure File & Message Sharing Platform

A production-ready, full-stack web application for confidential file and message exchange with end-to-end encryption, implementing industry-standard cryptographic protocols.

---

## ✨ Key Features

### 🛡️ Hybrid Encryption System
- **AES-256-GCM**: Content encryption with authenticated encryption
- **RSA-2048-OAEP**: Secure key wrapping per recipient
- **Ed25519**: Digital signatures for integrity verification
- **Zero-knowledge architecture**: Server never sees plaintext or decryption keys

### 🔑 Advanced Key Management
- Automatic RSA key pair generation on signup
- Public key delivered via email automatically
- Key version management with rollback capability
- Contact-based public key directory
- Seamless key rotation with compatibility warnings

### 📁 Secure File Sharing
- Client-side encryption before upload
- Chunked processing for large files (1MB chunks)
- Policy-based access control
- Group sharing capabilities
- Tamper-evident file integrity checks

### 💬 Encrypted Messaging
- End-to-end encrypted messages
- Message expiration support
- Read receipts and status tracking
- Signature verification for authenticity

### 🔍 Tamper-Evident Audit Trail
- Hash-chained audit logs (blockchain-inspired)
- Records all uploads, shares, accesses, and revocations
- Cryptographic integrity verification
- Immutable activity tracking

### 🎨 Modern Production UI
- **Design**: Glass-morphism, gradients, smooth animations
- **Framework**: React 18 + TypeScript
- **Styling**: Tailwind CSS with custom design system
- **Responsive**: Mobile-first, works on all devices
- **UX**: Intuitive interface, consistent branding

---

## 🏗️ Architecture

### Backend (Django 4.2)
```
- Django REST Framework for RESTful APIs
- SQLite (dev) / PostgreSQL (production ready)
- Token-based authentication
- Custom User model with cryptographic fields
- CORS support for frontend integration
- Whitenoise for static file serving
```

### Frontend (React 18 + TypeScript)
```
- TypeScript for type safety
- React Router for navigation
- Context API for state management
- Axios for API communication
- CryptoJS for client-side encryption
- Heroicons for beautiful icons
```

### Security Architecture
```
┌─────────────┐         ┌─────────────┐         ┌─────────────┐
│   Client    │         │   Server    │         │  Database   │
│             │         │             │         │             │
│ 1. Encrypt  │────────▶│ 2. Store    │────────▶│ 3. Save     │
│    with AES │         │    wrapped  │         │    ciphertext│
│             │         │    key only │         │             │
│ 4. Wrap AES │         │             │         │             │
│    with RSA │         │             │         │             │
└─────────────┘         └─────────────┘         └─────────────┘
```

**Key Points:**
- Plaintext never leaves the client
- Server stores only ciphertext
- Private keys stored server-side (secured)
- Public keys shared via email & contacts

---

## 🚀 Quick Start

### Prerequisites
```bash
- Python 3.9+
- Node.js 16+
- npm or yarn
```

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ccns
```

2. **Configure environment variables**
```bash
# Copy .env.example to .env and configure
cp .env.example .env

# Edit .env with your settings:
# - SECRET_KEY (generate a strong random key)
# - EMAIL_HOST_USER (your Gmail)
# - EMAIL_HOST_PASSWORD (Gmail app password)
```

3. **Backend Setup**
```bash
# Install Python dependencies
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

4. **Frontend Setup**
```bash
cd frontend
npm install
cd ..
```

### Running the Application

#### Option 1: Automated (Recommended)

**Windows:**
```powershell
.\start-dev.ps1
```

**Unix/Mac/Linux:**
```bash
chmod +x start-dev.sh
./start-dev.sh
```

#### Option 2: Manual

**Terminal 1 (Backend):**
```bash
python manage.py runserver
# Runs on http://localhost:8000
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm start
# Runs on http://localhost:3000
```

### Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/api/
- **Django Admin**: http://localhost:8000/admin/

---

## 📚 API Documentation

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register new user + generate keys |
| POST | `/api/auth/login/` | Login and get auth token |
| POST | `/api/auth/logout/` | Logout and invalidate token |
| GET | `/api/auth/me/` | Get current user details |
| GET | `/api/auth/public-key/` | Get user's public key |

### File Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/files/upload/` | Upload encrypted file |
| GET | `/api/files/` | List user's files |
| POST | `/api/files/download/` | Download encrypted file |
| POST | `/api/files/share/` | Share file with user |
| GET | `/api/files/shares/` | List file shares |

### Messaging

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/messages/send/` | Send encrypted message |
| GET | `/api/messages/` | List received messages |
| GET | `/api/messages/{id}/` | Get message details |

### Key Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/contacts/` | List contacts |
| POST | `/api/contacts/` | Add contact |
| PUT | `/api/contacts/{id}/` | Update contact |
| POST | `/api/keys/update/` | Update public key |
| POST | `/api/keys/revert/` | Revert to previous key |
| GET | `/api/keys/versions/` | List key versions |

### Audit & Security

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/audit/` | List audit logs |
| GET | `/api/audit/verify/` | Verify audit trail integrity |

---

## 🔒 Security Considerations

### What's Protected
✅ All files encrypted client-side before upload  
✅ All messages encrypted end-to-end  
✅ AES keys wrapped with recipient's RSA public key  
✅ Digital signatures verify message authenticity  
✅ Audit trail is tamper-evident (hash-chained)  
✅ Private keys secured server-side  

### Best Practices Implemented
✅ No hardcoded secrets (use .env)  
✅ CORS properly configured  
✅ Token-based authentication  
✅ Input validation on all endpoints  
✅ Error handling without information leakage  
✅ Secure session cookies (HTTPS in production)  

### Production Checklist
- [ ] Change `SECRET_KEY` in .env
- [ ] Set `DEBUG=False` in .env
- [ ] Use PostgreSQL instead of SQLite
- [ ] Configure proper email SMTP
- [ ] Enable HTTPS
- [ ] Set `SESSION_COOKIE_SECURE=True`
- [ ] Set `CSRF_COOKIE_SECURE=True`
- [ ] Configure firewall rules
- [ ] Set up backup strategy
- [ ] Enable rate limiting
- [ ] Add logging and monitoring

---

## 🎯 User Workflow

### 1. Registration
- User signs up with email and password
- System generates RSA-2048 and Ed25519 key pairs
- Public key sent to user's email
- Private key stored securely on server

### 2. Add Contacts
- Import contact's public key
- Verify key fingerprint
- Add to trusted contacts list

### 3. Upload Files
- Select file to share
- File encrypted with AES-256-GCM client-side
- AES key wrapped with recipient's RSA public key
- Upload ciphertext + wrapped key to server
- Recipient can decrypt with their private key

### 4. Send Messages
- Compose message
- Encrypt with AES, wrap key with RSA
- Sign with Ed25519
- Send to recipient
- Recipient decrypts and verifies signature

### 5. Key Management
- Update public key when needed
- System shows warning about compatibility
- Revert to previous version if issues
- All key versions tracked with audit trail

---

## 🛠️ Development

### Project Structure
```
ccns/
├── ccns_backend/          # Django project settings
│   ├── settings.py        # Configuration
│   ├── urls.py            # URL routing
│   └── wsgi.py            # WSGI server
├── users/                 # User management app
│   ├── models.py          # User & Profile models
│   ├── views.py           # Auth endpoints
│   └── serializers.py     # DRF serializers
├── crypto/                # Encryption & file management
│   ├── models.py          # File, Message, Audit models
│   ├── views.py           # Crypto endpoints
│   ├── crypto_utils.py    # Encryption utilities
│   └── serializers.py     # DRF serializers
├── frontend/              # React application
│   ├── public/            # Static assets
│   └── src/
│       ├── pages/         # Page components
│       ├── components/    # Reusable components
│       ├── contexts/      # React contexts
│       └── App.tsx        # Main app
├── requirements.txt       # Python dependencies
├── .env.example           # Environment template
├── start-dev.ps1          # Windows startup script
└── start-dev.sh           # Unix startup script
```

### Running Tests
```bash
# Backend tests
python manage.py test

# Frontend tests
cd frontend
npm test
```

### Code Quality
```bash
# Python linting
flake8 .

# Type checking
mypy .

# Frontend linting
cd frontend
npm run lint
```

---

## 📊 Technology Stack

### Backend
- **Framework**: Django 4.2.7
- **API**: Django REST Framework 3.14.0
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **Cryptography**: cryptography 41.0.7
- **Authentication**: Token-based (DRF)
- **CORS**: django-cors-headers 4.3.1

### Frontend
- **Framework**: React 18.2.0
- **Language**: TypeScript 4.9+
- **Routing**: React Router 6.8+
- **Styling**: Tailwind CSS 3.2+
- **HTTP Client**: Axios 1.3+
- **Encryption**: CryptoJS 4.1+
- **Icons**: Heroicons 2.0+
- **Notifications**: react-hot-toast 2.4+

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🆘 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Email: support@ccns-platform.com
- Documentation: https://docs.ccns-platform.com

---

## 🎓 Learn More

### Encryption Resources
- [AES-GCM Overview](https://en.wikipedia.org/wiki/Galois/Counter_Mode)
- [RSA-OAEP Explanation](https://en.wikipedia.org/wiki/Optimal_asymmetric_encryption_padding)
- [Ed25519 Digital Signatures](https://ed25519.cr.yp.to/)

### Framework Documentation
- [Django Documentation](https://docs.djangoproject.com/)
- [React Documentation](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)

---

**Built with ❤️ for secure communication**

*CCNS - Because Privacy Matters*

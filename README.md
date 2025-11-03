# CCNS - Confidential Communication and Network Security

A full-stack web platform for confidential messaging and file exchange with strong end-to-end encryption primitives and an emphasis on ephemeral, privacy-preserving workflows.

This README has been updated to reflect recent features added to the project (one-time read messages / self-destruct, 90-minute expiration, all-file support, updated key management and frontend flows).

## Highlights (new and key features)

- One-time read (self-destructing) messages: messages are destroyed server-side immediately after a successful decrypt/read.
- 90-minute expiration: messages automatically expire 90 minutes after being sent and become inaccessible.
- All file types supported: no enforced hard size limit by the application; the UI warns users when files are large (50MB+).
- Multiple key versions and safe key rotation: users can have multiple key versions, private keys are encrypted at rest (AES-256-GCM), and public keys are emailed on generation.
- Client-side encryption and hybrid cryptography: AES-GCM for content, RSA (RSA-OAEP) for wrapping per-recipient AES keys, Ed25519 for signatures.

### 🔑 Key Management
- Automatic RSA key pair generation on user signup
- Public key sent to user's email automatically
- Key version management with compatibility warnings
- Instant key reversion capability
- Contact-based key management

### 📁 Secure File Sharing
- Client-side file encryption before upload
- Chunked encryption for large files
- Policy-based access control
- Group sharing capabilities
- Tamper-evident file integrity

### 💬 Encrypted Messaging
- End-to-end encrypted messages
- Message expiration support
- Read receipts and status tracking
- Signature verification for authenticity

### 🔍 Audit Trail
- Tamper-evident hash-chained audit logs
- Records all uploads, shares, accesses, and revocations
- Cryptographic integrity verification
- Immutable activity tracking

### 🎨 Modern UI
- React + TypeScript frontend
- Tailwind CSS for styling
- Responsive design
- Intuitive user experience

## Architecture

### Backend (Django)
- **Django REST Framework** for API endpoints
- **SQLite** database (easily configurable for PostgreSQL)
- **Custom User Model** with cryptographic key management
- **Token-based authentication**
- **CORS support** for frontend integration

### Frontend (React / TypeScript)
- **TypeScript** for type safety
- **React Router** for navigation
- **Context API** for state management
- **Axios** for API communication
- **Crypto-JS** for client-side encryption

### Security Features (Updated)
- **Client-side encryption** - data encrypted before transmission
- **Hybrid encryption** - AES for content, RSA for key wrapping
- **Digital signatures** - Ed25519 for integrity verification
- **Hash chaining** - tamper-evident audit trail
- **Key versioning** - backward compatibility management

## Installation

### Prerequisites
- Python 3.9+
- Node.js 16+
- npm or yarn

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ccns
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

5. **Start the Django server**
   ```bash
   python manage.py runserver
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm start
   ```

## Usage

### Getting Started

1. **Register a new account**
   - Visit the registration page
   - Enter your details
   - RSA key pair will be generated automatically
   - Public key will be sent to your email

2. **Add contacts**
   - Go to Key Manager
   - Add contacts with their public keys
   - Verify contact keys

3. **Upload files**
   - Navigate to Upload page
   - Drag and drop files
   - Files are encrypted client-side before upload

4. **Send messages**
   - Use the Inbox to send encrypted messages
   - Messages are encrypted with recipient's public key

### Key Management

#### Updating Public Key
1. Go to Settings → Privacy & Security
2. Click "Update Public Key"
3. Confirm the warning about compatibility
4. New key version will be created
5. Old messages will fail until recipients update contacts

#### Reverting Key
1. Go to Key Manager
2. Click "Revert Key"
3. Confirm the action
4. Previous key version will be restored

### Security Considerations

- **Private keys** are stored securely on the server (non-viewable)
- **Public keys** are shared with contacts for encryption
- **Encryption keys** are wrapped per recipient
- **Audit trail** provides tamper-evident logging
- **Signature verification** ensures message integrity

## API Endpoints (Updated)

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/me/` - Get current user
- `GET /api/auth/public-key/` - Get user's public key

### File Management
- `POST /api/files/upload/` - Upload encrypted file
- `GET /api/files/` - List user's files
- `POST /api/files/download/` - Download encrypted file

### Messaging
- `POST /api/messages/send/` - Send encrypted message
- `GET /api/messages/` - List received messages
- `GET /api/messages/{id}/` - Get message details

### Key Management
- `GET /api/contacts/` - List contacts
- `POST /api/contacts/` - Add contact
- `POST /api/keys/update/` - Update public key
- `POST /api/keys/revert/` - Revert to previous key
- `GET /api/keys/versions/` - List key versions

### Audit Trail
- `GET /api/audit/` - List audit logs
- `GET /api/audit/verify/` - Verify audit trail integrity

## Development

### Project Structure (Updated)
```
ccns/
├── ccns_backend/          # Django project settings
├── users/                 # User management app
├── crypto/                # Cryptographic functionality
├── frontend/              # React frontend
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── contexts/      # React contexts
│   │   ├── pages/         # Page components
│   │   └── App.tsx        # Main app component
│   └── package.json
├── requirements.txt       # Python dependencies
└── README.md
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Security Notice

This is a demonstration project showcasing cryptographic concepts. For production use:

- Use proper key management systems (HSM, KMS)
- Implement proper key rotation policies
- Add comprehensive security testing
- Follow security best practices
- Consider additional security measures

## License

This project is for educational and demonstration purposes. Please ensure compliance with applicable laws and regulations when implementing cryptographic systems.

## Acknowledgments

- Django and Django REST Framework
- React and TypeScript
- Tailwind CSS
- Cryptography library for Python
- Crypto-JS for JavaScript
- Heroicons for UI icons


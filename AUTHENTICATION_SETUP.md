# Google Authentication Setup Guide

## ✅ Completed Setup

### Frontend
- Firebase SDK configured
- Login page created
- User profile with quota display
- Authentication flow integrated

### Backend  
- Firebase Admin SDK configured
- Authentication middleware created
- User quota management system (3 diagrams/24h)
- Firestore integration ready

## 🚀 Quick Start

### 1. Install Dependencies

**Frontend:**
```bash
cd frontend
npm install
```

**Backend:**
```bash
cd backend
pip install -r requirements.txt
```

### 2. Start the Application

**Terminal 1 - Backend:**
```bash
cd backend
python main_auth.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

### 3. Test the Application

1. Open http://localhost:3000
2. Click "Sign in with Google"
3. After signing in, you'll see your quota (3/3 diagrams)
4. Generate a diagram
5. Quota updates to show remaining diagrams

## 📋 Configuration

### Environment Variables (Backend)

Create `.env` file in `backend/` directory:
```
GEMINI_API_KEY=AIzaSyBDI0MSfW86wyaKXSCLF-JyNaL8f4bw-Lw
FIREBASE_SERVICE_ACCOUNT_PATH=firebase-service-account.json
```

### Firebase Setup Checklist

- ✅ Firebase project created
- ✅ Google Sign-In enabled
- ✅ Firestore database created (or in progress)
- ✅ Service account credentials saved

## 🔧 How It Works

### Authentication Flow
1. User clicks "Sign in with Google"
2. Firebase handles OAuth flow
3. Frontend receives ID token
4. Token sent with each API request
5. Backend verifies token with Firebase Admin SDK

### Quota Management
1. User generates diagram
2. Backend checks Firestore for user's quota
3. If under limit (3/24h), diagram is generated
4. Quota count increments
5. After 24 hours, quota automatically resets

## 📝 API Endpoints

### Check Quota
```
GET /check-quota
Headers: Authorization: Bearer <firebase-id-token>
Response: { "diagramCount": 1, "limit": 3, "remaining": 2, "resetAt": "..." }
```

### Generate Diagram (Authenticated)
```
POST /generate-ultimate-diagram-auth
Headers: 
  Authorization: Bearer <firebase-id-token>
  Content-Type: application/json
Body: { "description": "..." }
```

## ⚠️ Important Notes

1. **Firestore Database**: Make sure to create a Firestore database in your Firebase project (Standard edition recommended)

2. **CORS**: The backend is configured to allow requests from `http://localhost:3000`. Update this in `main.py` for production.

3. **Security**: The `firebase-service-account.json` file contains sensitive credentials. Never commit it to version control (it's already in `.gitignore`).

4. **Rate Limiting**: The old global rate limiting has been replaced with per-user quotas (3 diagrams per 24 hours).

## 🐛 Troubleshooting

### "Firebase credentials not found"
- Ensure `firebase-service-account.json` exists in the `backend/` directory
- Check that the file path is correct in `.env`

### "Authentication failed"
- Check that Google Sign-In is enabled in Firebase Console
- Verify the Firebase config in `frontend/src/firebase-config.js`

### "Quota exceeded" immediately
- Check Firestore database is created and accessible
- Verify Firebase Admin SDK has proper permissions

### Frontend can't connect to backend
- Ensure backend is running on port 8080
- Check CORS settings in `main.py`

## 🚀 Deployment

When deploying to production:

1. Update `frontend/src/App.js` - change API URL from `http://localhost:8080` to your production backend URL
2. Update CORS settings in `backend/main.py` to include your production frontend URL
3. Set environment variables on your hosting platform
4. Use `main_auth.py` instead of `main.py` for the backend

## 📞 Support

If you encounter issues, check:
1. Firebase Console for authentication logs
2. Browser console for frontend errors
3. Backend terminal for API errors
4. Firestore console for quota data

import { initializeApp } from 'firebase/app';
import { getAuth, GoogleAuthProvider } from 'firebase/auth';
import { getFirestore } from 'firebase/firestore';

const firebaseConfig = {
  apiKey: "AIzaSyDNgSXVAtmu7xBJ6OvlE6ZJFiHmKjFVZLo",
  authDomain: "learn-genai-4537f.firebaseapp.com",
  projectId: "learn-genai-4537f",
  storageBucket: "learn-genai-4537f.firebasestorage.app",
  messagingSenderId: "877091862988",
  appId: "1:877091862988:web:038073448d122946e00569",
  measurementId: "G-W9HM7VHRZD"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Initialize Firebase Authentication and get a reference to the service
export const auth = getAuth(app);

// Initialize Google Auth Provider
export const googleProvider = new GoogleAuthProvider();

// Initialize Firestore
export const db = getFirestore(app);

export default app;

import React, { useState } from 'react';
import {
  Box,
  Button,
  Container,
  Typography,
  Paper,
  CircularProgress,
  Alert,
  Fade,
  Zoom,
} from '@mui/material';
import GoogleIcon from '@mui/icons-material/Google';
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome';
import { useAuth } from '../contexts/AuthContext';

function LoginPage() {
  const { signInWithGoogle } = useAuth();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleGoogleSignIn = async () => {
    try {
      setLoading(true);
      setError(null);
      await signInWithGoogle();
    } catch (err) {
      console.error('Error signing in:', err);
      setError('Failed to sign in. Please try again.');
      setLoading(false);
    }
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'linear-gradient(135deg, #0a0e27 0%, #1e1b4b 25%, #581c87 50%, #7c2d12 75%, #0a0e27 100%)',
        backgroundSize: '400% 400%',
        animation: 'gradientShift 15s ease infinite',
        position: 'relative',
        overflow: 'hidden',
        '@keyframes gradientShift': {
          '0%': { backgroundPosition: '0% 50%' },
          '50%': { backgroundPosition: '100% 50%' },
          '100%': { backgroundPosition: '0% 50%' },
        },
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'radial-gradient(circle at 20% 30%, rgba(6, 182, 212, 0.2) 0%, transparent 50%), radial-gradient(circle at 80% 70%, rgba(245, 158, 11, 0.2) 0%, transparent 50%), radial-gradient(circle at 50% 50%, rgba(139, 92, 246, 0.15) 0%, transparent 50%)',
          animation: 'pulse 4s ease-in-out infinite',
          pointerEvents: 'none',
        },
        '@keyframes pulse': {
          '0%, 100%': {
            opacity: 1,
          },
          '50%': {
            opacity: 0.7,
          },
        },
      }}
    >
      <Container maxWidth="sm" sx={{ position: 'relative', zIndex: 1 }}>
        <Fade in timeout={800}>
          <Paper
            elevation={0}
            sx={{
              p: 6,
              textAlign: 'center',
              background: 'rgba(26, 31, 58, 0.8)',
              backdropFilter: 'blur(20px)',
              borderRadius: 5,
              border: '2px solid rgba(139, 92, 246, 0.4)',
              boxShadow: '0 8px 32px rgba(139, 92, 246, 0.3)',
            }}
          >
            <Zoom in timeout={1000}>
              <Box
                sx={{
                  width: 100,
                  height: 100,
                  borderRadius: '50%',
                  background: 'linear-gradient(135deg, #06b6d4 0%, #8b5cf6 50%, #f59e0b 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 24px',
                  boxShadow: '0 10px 40px rgba(6, 182, 212, 0.5)',
                  animation: 'float 3s ease-in-out infinite',
                  '@keyframes float': {
                    '0%, 100%': {
                      transform: 'translateY(0px)',
                    },
                    '50%': {
                      transform: 'translateY(-10px)',
                    },
                  },
                }}
              >
                <AutoAwesomeIcon sx={{ fontSize: 50, color: 'white' }} />
              </Box>
            </Zoom>

            <Typography
              variant="h4"
              gutterBottom
              sx={{
                fontWeight: 800,
                fontSize: '2.5rem',
                letterSpacing: '-0.02em',
                background: 'linear-gradient(135deg, #06b6d4 0%, #8b5cf6 50%, #f59e0b 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
                mb: 2,
              }}
            >
              Text<Box component="span" sx={{ fontWeight: 400 }}>2</Box>Diagram
            </Typography>

            <Typography
              variant="body1"
              sx={{
                color: '#e0e7ff',
                mb: 4,
                fontSize: '1.1rem',
                lineHeight: 1.6,
              }}
            >
              Transform your ideas into beautiful, professional diagrams with the power of AI.
              Sign in to get started!
            </Typography>

            <Box sx={{ mb: 3 }}>
              <Box
                sx={{
                  display: 'flex',
                  gap: 3,
                  justifyContent: 'center',
                  mb: 4,
                  flexWrap: 'wrap',
                }}
              >
                {[
                  { icon: '🎨', text: 'Beautiful Designs', color: '#06b6d4' },
                  { icon: '⚡', text: 'Lightning Fast', color: '#8b5cf6' },
                  { icon: '🔒', text: 'Secure & Private', color: '#f59e0b' },
                ].map((feature, index) => (
                  <Fade in timeout={1200 + index * 200} key={index}>
                    <Box
                      sx={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: 1,
                        px: 2,
                        py: 1,
                        borderRadius: 3,
                        background: `rgba(${feature.color === '#06b6d4' ? '6, 182, 212' : feature.color === '#8b5cf6' ? '139, 92, 246' : '245, 158, 11'}, 0.15)`,
                        border: `2px solid rgba(${feature.color === '#06b6d4' ? '6, 182, 212' : feature.color === '#8b5cf6' ? '139, 92, 246' : '245, 158, 11'}, 0.3)`,
                        transition: 'all 0.3s ease',
                        '&:hover': {
                          transform: 'translateY(-2px)',
                          boxShadow: `0 8px 16px rgba(${feature.color === '#06b6d4' ? '6, 182, 212' : feature.color === '#8b5cf6' ? '139, 92, 246' : '245, 158, 11'}, 0.3)`,
                        },
                      }}
                    >
                      <Typography sx={{ fontSize: '1.5rem' }}>{feature.icon}</Typography>
                      <Typography sx={{ color: '#e0e7ff', fontSize: '0.9rem', fontWeight: 500 }}>
                        {feature.text}
                      </Typography>
                    </Box>
                  </Fade>
                ))}
              </Box>
            </Box>

            {error && (
              <Alert
                severity="error"
                sx={{
                  mb: 3,
                  borderRadius: 3,
                  background: 'rgba(239, 68, 68, 0.15)',
                  border: '2px solid rgba(239, 68, 68, 0.4)',
                }}
              >
                {error}
              </Alert>
            )}

            <Button
              variant="contained"
              size="large"
              fullWidth
              onClick={handleGoogleSignIn}
              disabled={loading}
              startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <GoogleIcon />}
              sx={{
                py: 2,
                fontSize: '1.1rem',
                fontWeight: 600,
                borderRadius: 3,
                background: 'linear-gradient(135deg, #06b6d4 0%, #8b5cf6 100%)',
                textTransform: 'none',
                boxShadow: '0 10px 30px rgba(6, 182, 212, 0.4)',
                transition: 'all 0.3s ease',
                '&:hover': {
                  background: 'linear-gradient(135deg, #0891b2 0%, #7c3aed 100%)',
                  transform: 'translateY(-2px)',
                  boxShadow: '0 15px 40px rgba(6, 182, 212, 0.5)',
                },
                '&:disabled': {
                  background: 'rgba(6, 182, 212, 0.3)',
                },
              }}
            >
              {loading ? 'Signing in...' : 'Sign in with Google'}
            </Button>

            <Typography
              variant="caption"
              sx={{
                display: 'block',
                mt: 3,
                color: '#94a3b8',
                fontSize: '0.85rem',
              }}
            >
              By signing in, you agree to our Terms of Service and Privacy Policy
            </Typography>
          </Paper>
        </Fade>
      </Container>
    </Box>
  );
}

export default LoginPage;

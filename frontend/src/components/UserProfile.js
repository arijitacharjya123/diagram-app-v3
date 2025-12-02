import React, { useState } from 'react';
import {
  Box,
  Avatar,
  Typography,
  Button,
  Menu,
  MenuItem,
  Chip,
  CircularProgress,
  Fade,
} from '@mui/material';
import LogoutIcon from '@mui/icons-material/Logout';
import { useAuth } from '../contexts/AuthContext';

function UserProfile({ quota, loadingQuota }) {
  const { currentUser, signOut } = useAuth();
  const [anchorEl, setAnchorEl] = useState(null);

  const handleClick = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleClose = () => {
    setAnchorEl(null);
  };

  const handleSignOut = async () => {
    try {
      await signOut();
      handleClose();
    } catch (error) {
      console.error('Error signing out:', error);
    }
  };

  if (!currentUser) return null;

  const remainingDiagrams = quota ? quota.remaining : 20;
  const quotaLimit = quota ? quota.limit : 20;
  const quotaPercentage = (remainingDiagrams / quotaLimit) * 100;

  return (
    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
      {loadingQuota ? (
        <CircularProgress size={20} sx={{ color: '#06b6d4' }} />
      ) : (
        <Fade in timeout={500}>
          <Chip
            label={`${remainingDiagrams}/${quotaLimit} left`}
            sx={{
              fontWeight: 700,
              fontSize: '0.9rem',
              background: quotaPercentage > 50 
                ? 'linear-gradient(135deg, #10b981 0%, #059669 100%)'
                : quotaPercentage > 20
                ? 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)'
                : 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
              color: 'white',
              border: 'none',
              boxShadow: quotaPercentage > 50 
                ? '0 4px 12px rgba(16, 185, 129, 0.4)'
                : quotaPercentage > 20
                ? '0 4px 12px rgba(245, 158, 11, 0.4)'
                : '0 4px 12px rgba(239, 68, 68, 0.4)',
              transition: 'all 0.3s ease',
              '&:hover': {
                transform: 'translateY(-2px)',
                boxShadow: quotaPercentage > 50 
                  ? '0 6px 16px rgba(16, 185, 129, 0.5)'
                  : quotaPercentage > 20
                  ? '0 6px 16px rgba(245, 158, 11, 0.5)'
                  : '0 6px 16px rgba(239, 68, 68, 0.5)',
              },
            }}
          />
        </Fade>
      )}
      
      <Button
        onClick={handleClick}
        sx={{
          display: 'flex',
          alignItems: 'center',
          gap: 1.5,
          textTransform: 'none',
          color: 'white',
          borderRadius: 3,
          px: 2,
          py: 1,
          transition: 'all 0.3s ease',
          background: 'rgba(6, 182, 212, 0.15)',
          border: '2px solid rgba(6, 182, 212, 0.3)',
          '&:hover': {
            background: 'rgba(6, 182, 212, 0.25)',
            transform: 'translateY(-2px)',
            boxShadow: '0 8px 16px rgba(6, 182, 212, 0.3)',
          },
        }}
      >
        <Avatar
          src={currentUser.photoURL}
          alt={currentUser.displayName}
          sx={{ 
            width: 36, 
            height: 36,
            border: '2px solid #06b6d4',
            boxShadow: '0 4px 12px rgba(6, 182, 212, 0.4)',
          }}
        />
        <Typography 
          variant="body2" 
          sx={{ 
            display: { xs: 'none', sm: 'block' },
            fontWeight: 600,
            color: '#ffffff',
          }}
        >
          {currentUser.displayName}
        </Typography>
      </Button>

      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleClose}
        anchorOrigin={{
          vertical: 'bottom',
          horizontal: 'right',
        }}
        transformOrigin={{
          vertical: 'top',
          horizontal: 'right',
        }}
        PaperProps={{
          sx: {
            mt: 1.5,
            borderRadius: 3,
            background: 'rgba(26, 31, 58, 0.95)',
            backdropFilter: 'blur(20px)',
            border: '2px solid rgba(139, 92, 246, 0.3)',
            minWidth: 250,
            boxShadow: '0 10px 40px rgba(139, 92, 246, 0.3)',
          },
        }}
      >
        <MenuItem 
          disabled
          sx={{
            opacity: '1 !important',
            cursor: 'default !important',
            '&:hover': {
              background: 'transparent',
            },
          }}
        >
          <Box sx={{ py: 1 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
              <Avatar
                src={currentUser.photoURL}
                alt={currentUser.displayName}
                sx={{ 
                  width: 48, 
                  height: 48,
                  border: '2px solid #06b6d4',
                  boxShadow: '0 4px 12px rgba(6, 182, 212, 0.4)',
                }}
              />
              <Box>
                <Typography 
                  variant="body1" 
                  fontWeight="bold"
                  sx={{ color: '#ffffff' }}
                >
                  {currentUser.displayName}
                </Typography>
                <Typography 
                  variant="caption" 
                  sx={{ color: '#94a3b8' }}
                >
                  {currentUser.email}
                </Typography>
              </Box>
            </Box>
            <Box
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: 1,
                px: 2,
                py: 1.5,
                borderRadius: 2,
                background: 'rgba(6, 182, 212, 0.15)',
                border: '2px solid rgba(6, 182, 212, 0.3)',
              }}
            >
              <Typography variant="body2" sx={{ color: '#e0e7ff', fontWeight: 600 }}>
                Quota: {remainingDiagrams}/{quotaLimit} diagrams
              </Typography>
            </Box>
          </Box>
        </MenuItem>
        <MenuItem 
          onClick={handleSignOut}
          sx={{
            mt: 1,
            borderRadius: 2,
            mx: 1,
            color: '#ffffff',
            transition: 'all 0.2s ease',
            '&:hover': {
              background: 'rgba(239, 68, 68, 0.15)',
              color: '#ef4444',
            },
          }}
        >
          <LogoutIcon sx={{ mr: 1.5, fontSize: 20 }} />
          Sign Out
        </MenuItem>
      </Menu>
    </Box>
  );
}

export default UserProfile;

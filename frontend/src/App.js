import React, { useState } from 'react';
import {
  Container,
  Typography,
  TextField,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Box,
  AppBar,
  Toolbar,
  ThemeProvider,
  createTheme,
  CssBaseline,
  Alert,
  Paper,
} from '@mui/material';
import DownloadIcon from '@mui/icons-material/Download';

// A modern, clean theme for the application
const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#bb86fc',
    },
    secondary: {
      main: '#03dac6',
    },
    background: {
      default: '#121212',
      paper: '#1e1e1e',
    },
  },
  typography: {
    fontFamily: 'Roboto, sans-serif',
    h4: {
      fontWeight: 700,
      color: '#ffffff',
    },
    body1: {
      color: '#e0e0e0',
    },
  },
});

function App() {
  const [description, setDescription] = useState('');
  const [diagram, setDiagram] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [fileName, setFileName] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setDiagram(null);
    setFileName('');

    try {
      const response = await fetch('https://arijitacharjya2.pythonanywhere.com/generate-ultimate-diagram', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          description: description,
        }),
      });

      if (!response.ok) {
        // --- CHANGE: Handle Rate Limit Error ---
        // Check for the specific rate limit error code (429)
        if (response.status === 429) {
          throw new Error('Thank you for trying the beta! To ensure stability, we have a shared daily limit of 25 diagrams for all users. This limit resets every 24 hours. Please try again tomorrow.');
        }
        // Handle all other errors as before
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to generate diagram');
      }

      // Extract filename from Content-Disposition header
      const disposition = response.headers.get('content-disposition');
      let generatedFileName = 'diagram.png'; // Default filename
      if (disposition && disposition.indexOf('attachment') !== -1) {
        const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
        const matches = filenameRegex.exec(disposition);
        if (matches != null && matches[1]) {
          generatedFileName = matches[1].replace(/['"]/g, '');
        }
      }
      setFileName(generatedFileName);

      const blob = await response.blob();
      setDiagram(URL.createObjectURL(blob));
    } catch (err) {
      console.error(err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    const link = document.createElement('a');
    link.href = diagram;
    link.setAttribute('download', fileName);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    alert('Enjoy free downloads for now — payment feature coming soon! ✅');
  };
  


  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AppBar position="static" color="primary" elevation={0}>
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1, fontWeight: 'bold' }}>
            AI Diagram Generator
          </Typography>
        </Toolbar>
      </AppBar>
      <Container maxWidth="md" sx={{ mt: 4 }}>
        <Paper elevation={3} sx={{ p: 4, borderRadius: 2 }}>
          <Typography variant="h4" gutterBottom align="center">
            Create Your Diagram
          </Typography>
          <Typography variant="body1" gutterBottom align="center" sx={{ mb: 4 }}>
            Describe the workflow or system you want to visualize, and let our AI do the rest.
          </Typography>
          <Box component="form" onSubmit={handleSubmit} noValidate>

            <TextField
              label="Describe Your Diagram"
              variant="outlined"
              fullWidth
              required
              multiline
              rows={4}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              sx={{ mb: 3 }}
            />
            <Box sx={{ position: 'relative', display: 'flex', justifyContent: 'center' }}>
              <Button
                type="submit"
                variant="contained"
                color="primary"
                size="large"
                disabled={loading}
                sx={{ px: 5, py: 1.5, fontWeight: 'bold' }}
              >
                Generate Diagram
              </Button>
              {loading && (
                <CircularProgress
                  size={24}
                  sx={{
                    position: 'absolute',
                    top: '50%',
                    left: '50%',
                    marginTop: '-12px',
                    marginLeft: '-12px',
                  }}
                />
              )}
            </Box>
          </Box>
        </Paper>

        {error && (
          <Alert severity="error" sx={{ mt: 3 }}>
            {error}
          </Alert>
        )}

        {diagram && (
          <Card sx={{ mt: 4, borderRadius: 2 }}>
            <CardContent>
              <Typography variant="h5" component="div" gutterBottom>
                Generated Diagram
              </Typography>
              <Box sx={{ display: 'flex', justifyContent: 'center', my: 2 }}>
                <img src={diagram} alt="Generated Diagram" style={{ maxWidth: '100%', borderRadius: '8px' }} />
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'center', gap: 2, mt: 2 }}>
                <Button
                  variant="contained"
                  color="secondary"
                  startIcon={<DownloadIcon />}
                  onClick={handleDownload}
                >
                  Download
                </Button>
              </Box>
            </CardContent>
          </Card>
        )}
      </Container>
    </ThemeProvider>
  );
}

export default App;
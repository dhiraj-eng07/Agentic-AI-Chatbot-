import React, { useState, useEffect } from 'react';
import {
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Typography,
  Tooltip
} from '@mui/material';
import PsychologyIcon from '@mui/icons-material/Psychology';
import axios from 'axios';

const AIProviderSelector = ({ currentProvider, onProviderChange }) => {
  const [providers, setProviders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProviders();
  }, []);

  const fetchProviders = async () => {
    try {
      const response = await axios.get('/api/v1/llm-providers', {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
      });
      setProviders(response.data.providers);
    } catch (error) {
      console.error('Failed to fetch providers:', error);
      // Fallback providers
      setProviders([
        { id: 'openai', name: 'OpenAI GPT', models: ['gpt-4', 'gpt-3.5-turbo'] },
        { id: 'gemini', name: 'Google Gemini', models: ['gemini-pro'] }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleProviderChange = (event) => {
    const newProvider = event.target.value;
    onProviderChange(newProvider);
  };

  const getProviderIcon = (providerId) => {
    switch (providerId) {
      case 'openai':
        return '🤖';
      case 'gemini':
        return '🔮';
      default:
        return '🤖';
    }
  };

  const getProviderDescription = (providerId) => {
    switch (providerId) {
      case 'openai':
        return 'OpenAI GPT - Best for complex reasoning and creative tasks';
      case 'gemini':
        return 'Google Gemini - Fast and efficient for productivity tasks';
      default:
        return '';
    }
  };

  if (loading) {
    return <Typography>Loading AI providers...</Typography>;
  }

  return (
    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
      <PsychologyIcon color="primary" />
      <FormControl size="small" sx={{ minWidth: 200 }}>
        <InputLabel id="ai-provider-select-label">AI Provider</InputLabel>
        <Select
          labelId="ai-provider-select-label"
          id="ai-provider-select"
          value={currentProvider}
          label="AI Provider"
          onChange={handleProviderChange}
          renderValue={(selected) => {
            const provider = providers.find(p => p.id === selected);
            return (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <span>{getProviderIcon(selected)}</span>
                <Typography>{provider?.name || selected}</Typography>
              </Box>
            );
          }}
        >
          {providers.map((provider) => (
            <Tooltip
              key={provider.id}
              title={getProviderDescription(provider.id)}
              placement="right"
            >
              <MenuItem value={provider.id}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, width: '100%' }}>
                  <Typography sx={{ fontSize: '1.2rem' }}>
                    {getProviderIcon(provider.id)}
                  </Typography>
                  <Box sx={{ flex: 1 }}>
                    <Typography variant="body1">{provider.name}</Typography>
                    <Typography variant="caption" color="text.secondary">
                      {provider.models.join(', ')}
                    </Typography>
                  </Box>
                  {provider.id === currentProvider && (
                    <Chip label="Active" size="small" color="primary" />
                  )}
                </Box>
              </MenuItem>
            </Tooltip>
          ))}
        </Select>
      </FormControl>
    </Box>
  );
};

export default AIProviderSelector;
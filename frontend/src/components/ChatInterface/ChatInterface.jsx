import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { 
  Box, 
  TextField, 
  Button, 
  Paper, 
  Typography, 
  CircularProgress,
  IconButton,
  List,
  ListItem,
  ListItemText,
  Chip,
  Avatar
} from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import SmartToyIcon from '@mui/icons-material/SmartToy';
import PersonIcon from '@mui/icons-material/Person';
import AIProviderSelector from './AIProviderSelector';

const ChatInterface = ({ userId, initialSessionId }) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(initialSessionId);
  const [llmProvider, setLlmProvider] = useState('openai');
  const messagesEndRef = useRef(null);

  useEffect(() => {
    if (initialSessionId) {
      loadSessionHistory(initialSessionId);
    } else {
      createNewSession();
    }
  }, [initialSessionId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const loadSessionHistory = async (sessionId) => {
    try {
      const response = await axios.get(`/api/v1/chat/sessions/${sessionId}`, {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
      });
      setMessages(response.data.messages);
    } catch (error) {
      console.error('Failed to load session history:', error);
    }
  };

  const createNewSession = async () => {
    try {
      const response = await axios.post('/api/v1/chat/sessions', {
        title: 'New Chat Session',
        llm_provider: llmProvider
      }, {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
      });
      setSessionId(response.data.session_id);
    } catch (error) {
      console.error('Failed to create session:', error);
    }
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await axios.post('/api/v1/chat/send', {
        message: inputMessage,
        session_id: sessionId,
        llm_provider: llmProvider,
        user_id: userId
      }, {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
      });

      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.data.response?.message || response.data.response,
        agent: response.data.agent,
        suggestions: response.data.suggestions || [],
        data: response.data.response?.data,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Failed to send message:', error);
      
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        isError: true,
        timestamp: new Date().toISOString()
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSuggestionClick = (suggestion) => {
    setInputMessage(suggestion);
  };

  const handleProviderChange = (provider) => {
    setLlmProvider(provider);
    // Optionally update session with new provider
    if (sessionId) {
      axios.patch(`/api/v1/chat/sessions/${sessionId}`, {
        llm_provider: provider
      }, {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
      });
    }
  };

  const renderMessage = (message) => {
    const isUser = message.role === 'user';
    
    return (
      <ListItem
        key={message.id}
        sx={{
          flexDirection: isUser ? 'row-reverse' : 'row',
          alignItems: 'flex-start',
          mb: 2
        }}
      >
        <Avatar
          sx={{
            bgcolor: isUser ? 'primary.main' : 'secondary.main',
            mr: isUser ? 0 : 1,
            ml: isUser ? 1 : 0
          }}
        >
          {isUser ? <PersonIcon /> : <SmartToyIcon />}
        </Avatar>
        
        <Paper
          elevation={1}
          sx={{
            p: 2,
            maxWidth: '70%',
            bgcolor: isUser ? 'primary.light' : 'background.paper',
            color: isUser ? 'primary.contrastText' : 'text.primary'
          }}
        >
          <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
            {message.content}
          </Typography>
          
          {message.agent && !isUser && (
            <Chip
              label={`Agent: ${message.agent}`}
              size="small"
              sx={{ mt: 1 }}
            />
          )}
          
          {message.timestamp && (
            <Typography
              variant="caption"
              sx={{ display: 'block', mt: 1, opacity: 0.7 }}
            >
              {new Date(message.timestamp).toLocaleTimeString()}
            </Typography>
          )}
        </Paper>
      </ListItem>
    );
  };

  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* Header */}
      <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
        <Typography variant="h6" gutterBottom>
          AI Productivity Assistant
        </Typography>
        <AIProviderSelector
          currentProvider={llmProvider}
          onProviderChange={handleProviderChange}
        />
      </Box>

      {/* Messages */}
      <Box sx={{ flex: 1, overflow: 'auto', p: 2 }}>
        <List sx={{ width: '100%' }}>
          {messages.map(renderMessage)}
          {isLoading && (
            <ListItem>
              <CircularProgress size={24} />
              <Typography variant="body2" sx={{ ml: 2 }}>
                Thinking...
              </Typography>
            </ListItem>
          )}
          <div ref={messagesEndRef} />
        </List>
      </Box>

      {/* Suggestions */}
      {messages.length > 0 && messages[messages.length - 1]?.suggestions && (
        <Box sx={{ p: 2, borderTop: 1, borderColor: 'divider' }}>
          <Typography variant="subtitle2" gutterBottom>
            Suggested follow-ups:
          </Typography>
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
            {messages[messages.length - 1].suggestions.map((suggestion, index) => (
              <Chip
                key={index}
                label={suggestion}
                onClick={() => handleSuggestionClick(suggestion)}
                variant="outlined"
                size="small"
              />
            ))}
          </Box>
        </Box>
      )}

      {/* Input */}
      <Box sx={{ p: 2, borderTop: 1, borderColor: 'divider' }}>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <TextField
            fullWidth
            multiline
            maxRows={4}
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message here... Ask about meetings, tasks, or schedule something."
            disabled={isLoading}
            variant="outlined"
          />
          <Button
            variant="contained"
            onClick={handleSendMessage}
            disabled={!inputMessage.trim() || isLoading}
            sx={{ minWidth: 'auto' }}
          >
            <SendIcon />
          </Button>
        </Box>
      </Box>
    </Box>
  );
};

export default ChatInterface;
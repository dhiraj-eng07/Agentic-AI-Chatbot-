class WebSocketService {
  constructor() {
    this.socket = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    this.reconnectDelay = 1000;
    this.messageHandlers = new Map();
    this.connectionHandlers = new Set();
    this.errorHandlers = new Set();
    this.isConnecting = false;
    this.isConnected = false;
    this.pingInterval = null;
  }

  // Connect to WebSocket server
  connect(token, sessionId = null) {
    if (this.isConnecting || this.isConnected) {
      return;
    }

    this.isConnecting = true;
    
    // Build WebSocket URL
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = process.env.REACT_APP_WS_URL || window.location.host;
    let wsUrl = `${protocol}//${host}/ws`;
    
    // Add token and session ID as query params
    const params = new URLSearchParams();
    if (token) {
      params.append('token', token);
    }
    if (sessionId) {
      params.append('session_id', sessionId);
    }
    
    if (params.toString()) {
      wsUrl += `?${params.toString()}`;
    }

    try {
      this.socket = new WebSocket(wsUrl);

      this.socket.onopen = () => {
        console.log('WebSocket connected');
        this.isConnecting = false;
        this.isConnected = true;
        this.reconnectAttempts = 0;
        
        // Notify connection handlers
        this.connectionHandlers.forEach(handler => handler(true));
        
        // Start ping interval
        this.startPingInterval();
      };

      this.socket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          this.handleMessage(message);
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      this.socket.onclose = (event) => {
        console.log('WebSocket disconnected:', event.code, event.reason);
        this.isConnecting = false;
        this.isConnected = false;
        
        // Notify connection handlers
        this.connectionHandlers.forEach(handler => handler(false));
        
        // Stop ping interval
        this.stopPingInterval();
        
        // Attempt reconnection if not normal closure
        if (event.code !== 1000 && this.reconnectAttempts < this.maxReconnectAttempts) {
          this.attemptReconnect(token, sessionId);
        }
      };

      this.socket.onerror = (error) => {
        console.error('WebSocket error:', error);
        this.isConnecting = false;
        
        // Notify error handlers
        this.errorHandlers.forEach(handler => handler(error));
      };

    } catch (error) {
      console.error('Failed to create WebSocket:', error);
      this.isConnecting = false;
      this.attemptReconnect(token, sessionId);
    }
  }

  // Attempt reconnection
  attemptReconnect(token, sessionId) {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.log('Max reconnection attempts reached');
      return;
    }

    this.reconnectAttempts++;
    const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1);
    
    console.log(`Attempting reconnect in ${delay}ms (attempt ${this.reconnectAttempts})`);
    
    setTimeout(() => {
      this.connect(token, sessionId);
    }, delay);
  }

  // Disconnect from WebSocket server
  disconnect() {
    if (this.socket) {
      this.socket.close(1000, 'Client disconnected');
      this.socket = null;
    }
    this.isConnected = false;
    this.isConnecting = false;
    this.stopPingInterval();
  }

  // Send message to server
  sendMessage(type, data) {
    if (!this.isConnected || !this.socket) {
      console.error('WebSocket not connected');
      return false;
    }

    const message = {
      type,
      data,
      timestamp: Date.now(),
    };

    try {
      this.socket.send(JSON.stringify(message));
      return true;
    } catch (error) {
      console.error('Error sending WebSocket message:', error);
      return false;
    }
  }

  // Send chat message
  sendChatMessage(message, sessionId) {
    return this.sendMessage('chat_message', {
      message,
      session_id: sessionId,
    });
  }

  // Handle incoming messages
  handleMessage(message) {
    const { type, data } = message;

    // Call registered handlers for this message type
    const handlers = this.messageHandlers.get(type) || [];
    handlers.forEach(handler => handler(data));

    // Also call global handlers
    const globalHandlers = this.messageHandlers.get('*') || [];
    globalHandlers.forEach(handler => handler(type, data));
  }

  // Register message handler
  onMessage(type, handler) {
    if (!this.messageHandlers.has(type)) {
      this.messageHandlers.set(type, []);
    }
    this.messageHandlers.get(type).push(handler);
  }

  // Remove message handler
  offMessage(type, handler) {
    if (this.messageHandlers.has(type)) {
      const handlers = this.messageHandlers.get(type);
      const index = handlers.indexOf(handler);
      if (index > -1) {
        handlers.splice(index, 1);
      }
    }
  }

  // Register connection handler
  onConnectionChange(handler) {
    this.connectionHandlers.add(handler);
  }

  // Remove connection handler
  offConnectionChange(handler) {
    this.connectionHandlers.delete(handler);
  }

  // Register error handler
  onError(handler) {
    this.errorHandlers.add(handler);
  }

  // Remove error handler
  offError(handler) {
    this.errorHandlers.delete(handler);
  }

  // Start ping interval to keep connection alive
  startPingInterval() {
    if (this.pingInterval) {
      clearInterval(this.pingInterval);
    }

    this.pingInterval = setInterval(() => {
      if (this.isConnected) {
        this.sendMessage('ping', { timestamp: Date.now() });
      }
    }, 30000); // Send ping every 30 seconds
  }

  // Stop ping interval
  stopPingInterval() {
    if (this.pingInterval) {
      clearInterval(this.pingInterval);
      this.pingInterval = null;
    }
  }

  // Get connection status
  getConnectionStatus() {
    return {
      isConnected: this.isConnected,
      isConnecting: this.isConnecting,
      reconnectAttempts: this.reconnectAttempts,
      maxReconnectAttempts: this.maxReconnectAttempts,
    };
  }

  // Send typing indicator
  sendTypingIndicator(isTyping, sessionId) {
    return this.sendMessage('typing', {
      is_typing: isTyping,
      session_id: sessionId,
    });
  }

  // Request message history
  requestMessageHistory(sessionId, limit = 50) {
    return this.sendMessage('get_history', {
      session_id: sessionId,
      limit,
    });
  }

  // Subscribe to agent updates
  subscribeToAgent(agentType) {
    return this.sendMessage('subscribe', {
      agent_type: agentType,
    });
  }

  // Unsubscribe from agent updates
  unsubscribeFromAgent(agentType) {
    return this.sendMessage('unsubscribe', {
      agent_type: agentType,
    });
  }
}

export default new WebSocketService();
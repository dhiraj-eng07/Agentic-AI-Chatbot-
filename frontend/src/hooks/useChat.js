import { useState, useEffect } from 'react';

export const useChat = () => {
  const [messages, setMessages] = useState([]);

  // Chat logic

  return { messages, setMessages };
};
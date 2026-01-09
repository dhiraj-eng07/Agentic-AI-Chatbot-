import React from 'react';

const MessageBubble = ({ message }) => {
  return (
    <div className="message-bubble">
      {message}
    </div>
  );
};

export default MessageBubble;
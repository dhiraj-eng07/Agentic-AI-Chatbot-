import { useState } from 'react';

export const useAuth = () => {
  const [user, setUser] = useState(null);

  // Auth logic

  return { user, setUser };
};
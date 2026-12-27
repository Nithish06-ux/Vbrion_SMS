// Socket.IO client context managing real-time tenant-scoped event subscriptions.
import { createContext, useContext, useState } from 'react';

const SocketContext = createContext(null);

export const SocketProvider = ({ children }) => {
  const [socket] = useState(null);
  return <SocketContext.Provider value={{ socket }}>{children}</SocketContext.Provider>;
};

export const useSocket = () => useContext(SocketContext);

// Socket.IO initialization with tenant-isolated room namespaces.
import { Server } from 'socket.io';

let io = null;

export const initSocket = (httpServer) => {
  io = new Server(httpServer, {
    cors: { origin: '*' },
  });

  io.on('connection', (socket) => {
    const { tenantId } = socket.handshake.auth || {};
    if (tenantId) {
      socket.join(`tenant:${tenantId}`);
    }
  });

  return io;
};

export const getIO = () => io;

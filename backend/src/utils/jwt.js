// JWT signing and verification helpers for multi-tenant authentication.
import jwt from 'jsonwebtoken';

const getSecret = () => process.env.JWT_SECRET || 'dev-secret';

export const signToken = (payload) =>
  jwt.sign(payload, getSecret(), { expiresIn: process.env.JWT_EXPIRES_IN || '7d' });

export const verifyToken = (token) => jwt.verify(token, getSecret());

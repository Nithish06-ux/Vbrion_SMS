// MongoDB connection manager using Mongoose.
import mongoose from 'mongoose';

export const connectDB = async () => {
  const uri = process.env.MONGO_URI || 'mongodb://localhost:27017/sms_saas';
  await mongoose.connect(uri);
};

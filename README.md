# School Management System (Multi-Tenant Modular SaaS)

A multi-tenant, modular SaaS School Management System built with the MERN stack (MongoDB, Express.js, React + Vite + Tailwind CSS, Node.js), Redis + BullMQ, and Socket.IO.

## Architecture Overview

- **Multi-Tenant Isolation**: Strict `tenantId` scoping across all MongoDB models, middleware, queues, and API routes.
- **Role-Based Access Control (RBAC)**: Supports 7 roles: `ADMIN`, `PRINCIPAL`, `HR`, `OFFICE_ACCOUNTANT`, `TEACHER`, `STUDENT`, `PARENT`.
- **4 Toggleable Module Tiers** (controlled per tenant via `moduleGuard`):
  - `core`: `auth`, `tenants`, `admissions`, `attendance`, `fees`, `exams`, `timetable`, `notices`
  - `ops`: `transport`, `hostel`, `library`, `inventory`, `gatepass`, `hr-payroll`
  - `pedagogy`: `lms`, `portfolios`, `sports`, `coaching`, `leadership`
  - `ai-voice`: `voice-chat`, `translation-tts`, `leave-automation`, `early-warning`, `ai-assistant`

## Quick Start

1. Start MongoDB 7 and Redis 7:
   ```bash
   docker-compose up -d
   ```
2. Configure backend environment:
   ```bash
   cd backend
   cp .env.example .env
   npm install
   npm run dev
   ```
3. Start frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

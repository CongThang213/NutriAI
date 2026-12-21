# ==========================================
# STAGE 1: Build Frontend SPA
# ==========================================
FROM node:20-alpine AS builder

WORKDIR /app

# Copy dependency definitions first to maximize Docker layer caching
COPY package.json package-lock.json ./
RUN npm ci

# Copy source code and configuration files
COPY . .

# Receive separate-origin URLs as build arguments and expose them as environment variables for Vite
ARG VITE_BACKEND_URL
ARG VITE_AI_SERVICE_URL
ENV VITE_BACKEND_URL=$VITE_BACKEND_URL
ENV VITE_AI_SERVICE_URL=$VITE_AI_SERVICE_URL

# Build production bundle into /app/dist
RUN npm run build

# ==========================================
# STAGE 2: Serve with Nginx Alpine
# ==========================================
FROM nginx:alpine

# Copy compiled static assets from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy custom Nginx configuration with SPA fallback
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose internal HTTP port
EXPOSE 80

# Run Nginx in foreground
CMD ["nginx", "-g", "daemon off;"]

FROM node:22-alpine AS build

WORKDIR /src

COPY package*.json ./
RUN npm ci

COPY . .

# Vite inlines this at build time, so it must be a URL the browser can reach.
ARG VITE_API_URL=http://localhost:8000
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

# Serve with Nginx
FROM nginx:alpine

COPY --from=build  /src/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

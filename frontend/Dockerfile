FROM node:22-alpine AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY tsconfig.json vite.config.ts index.html ./
COPY src/ src/
ENV VITE_API_BASE_URL=/api/v1 NODE_OPTIONS=--max-old-space-size=512
RUN npm run build

FROM nginx:1.28-alpine
RUN rm /etc/nginx/conf.d/default.conf /usr/share/nginx/html/50x.html
COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=build /app/dist/ /usr/share/nginx/html/
COPY LICENSE-TailAdmin.md /usr/share/nginx/html/
EXPOSE 8080

# Stage 1: Base
FROM node:22-slim AS base
WORKDIR /app

# Stage 2: Dependencies
FROM base AS deps
COPY package.json package-lock.json ./
# npm skips a failed download of an optional package without an error, and the build then breaks later.
# So load one here: a broken install stops now and is never cached.
RUN npm ci --ignore-scripts && node -e "require('lightningcss')"

# Stage 3: Development (used for local containerized development)
FROM base AS development
ENV NODE_ENV=development
ENV HOST=0.0.0.0
ENV PORT=3000
COPY --from=deps /app/node_modules ./node_modules
COPY . .
EXPOSE 3000
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# Stage 4: Builder (makes the plain website files)
FROM base AS builder
COPY --from=deps /app/node_modules ./node_modules
COPY . .
# Written into the pages, so it has to be known now
ARG NUXT_PUBLIC_TOOLS_API=http://localhost:8000
ENV NUXT_PUBLIC_TOOLS_API=${NUXT_PUBLIC_TOOLS_API}
# The commit shown in the footer
ARG NUXT_PUBLIC_COMMIT=
ENV NUXT_PUBLIC_COMMIT=${NUXT_PUBLIC_COMMIT}
RUN npm run build

# Stage 5: the finished files, served by Caddy (see caddy/). No Node.js here.
FROM caddy:2-alpine AS runner
COPY caddy/ /etc/caddy/
COPY --from=builder /app/.output/public /srv
EXPOSE 3000
CMD ["caddy", "run", "--config", "/etc/caddy/local.caddy", "--adapter", "caddyfile"]

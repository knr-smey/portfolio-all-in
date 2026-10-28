# Stage 1: Base
FROM node:22-slim AS base
WORKDIR /app

# Stage 2: Dependencies
FROM base AS deps
COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts

# Stage 3: Development (used for local containerized development)
FROM base AS development
ENV NODE_ENV=development
ENV HOST=0.0.0.0
ENV PORT=3000
COPY --from=deps /app/node_modules ./node_modules
COPY . .
EXPOSE 3000
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# Stage 4: Builder (builds production output)
FROM base AS builder
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ARG NUXT_PUBLIC_TOOLS_API=http://localhost:8000
ENV NUXT_PUBLIC_TOOLS_API=${NUXT_PUBLIC_TOOLS_API}
RUN npm run build

# Stage 5: Production Runner (lean final image)
FROM node:22-slim AS runner
WORKDIR /app

ENV NODE_ENV=production
ENV HOST=0.0.0.0
ENV PORT=3000

COPY --from=builder /app/.output ./.output

EXPOSE 3000

CMD ["node", ".output/server/index.mjs"]

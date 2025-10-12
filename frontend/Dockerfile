# syntax=docker/dockerfile:1
# Use imagem Debian-based (glibc) para evitar problemas com binários nativos do Rollup em Alpine (musl)
FROM node:20
WORKDIR /app/frontend

COPY package*.json ./
# Garantir instalação completa sem ignorar opcionais (necessário para @rollup/*)
RUN npm ci --no-fund --no-audit || npm install --no-fund --no-audit

COPY . ./

EXPOSE 5181
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5181"]

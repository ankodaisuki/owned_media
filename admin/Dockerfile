FROM node:22.23.5-alpine

WORKDIR /app
COPY package.json package-lock.json ./
# package-lock.json に書いてある版のとおりに入れる（package.json だけを見て、新しい版を入れることはしない）
RUN npm ci
COPY . ./

EXPOSE 3000
CMD ["npm", "run", "dev", "--", "--hostname", "0.0.0.0", "--port", "3000"]

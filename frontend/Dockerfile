# Use an official lightweight Node.js image
FROM node:20-slim

WORKDIR /app

# Copy the dependency configuration files
COPY package*.json ./

# Install the project dependencies
RUN npm install

# Copy the rest of the frontend code
COPY . .

# Exposes the default port for Next.js under development
EXPOSE 3000

# Command to run Next.js in development mode with live reload
CMD ["npm", "run", "dev"]

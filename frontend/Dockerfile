# Usa una imagen oficial de Node.js ligera
FROM node:20-slim

WORKDIR /app

# Copia los archivos de configuración de dependencias
COPY package*.json ./

# Instala las dependencias del proyecto
RUN npm install

# Copia el resto del código del frontend
COPY . .

# Expone el puerto por defecto de Next.js en desarrollo
EXPOSE 3000

# Comando para ejecutar Next.js en modo desarrollo con recarga en vivo
CMD ["npm", "run", "dev"]

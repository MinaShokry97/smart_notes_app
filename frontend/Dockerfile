# Use a lightweight Node.js image to run React
FROM node:18-alpine

# Create a working directory inside the container named 'app'
WORKDIR /app

# Copy the package.json file first to install dependencies
COPY package.json ./

# Install the required dependencies
RUN npm install

# Copy the rest of the application code
COPY . .

# Expose the port that Vite uses
EXPOSE 5173

# Run the Vite development server and expose it to the network
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
# Travel Booking API

A FastAPI-based travel booking system with MongoDB integration.

## Features

- Route management (CRUD operations)
- Ticket booking system
- Search for available routes
- MongoDB database integration

## Setup Instructions

### 1. Install MongoDB

Follow the instructions for your operating system:

**Windows:**
1. Download MongoDB Community Server from https://www.mongodb.com/try/download/community
2. Run the installer with default settings
3. Start MongoDB service: `net start MongoDB`

**macOS:**
```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb/brew/mongodb-community
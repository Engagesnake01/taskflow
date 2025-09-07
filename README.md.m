# TaskFlow - Real-Time Collaborative Task Management

A full-stack web application demonstrating modern development practices with real-time collaboration features. Built with React, FastAPI, PostgreSQL, and WebSockets.

## 🚀 Features

- **Real-time Collaboration**: Live updates across all connected clients using WebSockets
- **User Authentication**: JWT-based secure authentication system
- **Project Management**: Create and manage multiple projects
- **Kanban Board**: Visual task management with drag-and-drop functionality
- **Task Priorities**: Low, Medium, High, and Urgent priority levels
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **RESTful API**: Clean API design with comprehensive documentation
- **Docker Ready**: Containerized for easy deployment

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern Python web framework with automatic API documentation
- **SQLAlchemy**: Python SQL toolkit and ORM
- **PostgreSQL**: Robust relational database
- **WebSockets**: Real-time bidirectional communication
- **JWT**: JSON Web Tokens for secure authentication
- **Pytest**: Testing framework with async support

### Frontend
- **React 18**: Modern React with hooks and functional components
- **TypeScript**: Type-safe JavaScript development
- **Tailwind CSS**: Utility-first CSS framework
- **Axios**: HTTP client for API requests
- **React Router**: Client-side routing

### DevOps
- **Docker & Docker Compose**: Containerization and orchestration
- **PostgreSQL**: Production-ready database
- **Uvicorn**: ASGI server for FastAPI

## 📁 Project Structure

```
taskflow/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── main.py         # FastAPI app and routes
│   │   ├── models.py       # SQLAlchemy models
│   │   ├── schemas.py      # Pydantic schemas
│   │   ├── crud.py         # Database operations
│   │   ├── auth.py         # Authentication logic
│   │   ├── websocket.py    # WebSocket manager
│   │   └── database.py     # Database configuration
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── contexts/       # React contexts (Auth, WebSocket)
│   │   └── App.tsx         # Main app component
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml      # Multi-container setup
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.9+ (for local development)
- PostgreSQL 13+ (for local development)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd taskflow

# Start all services
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://username:password@localhost/taskflow_db"
export SECRET_KEY="your-secret-key-here"

# Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

#### Database Setup
```bash
# Create PostgreSQL database
createdb taskflow_db

# Tables will be created automatically when the backend starts
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login

#### Projects
- `GET /projects/` - Get user projects
- `POST /projects/` - Create new project
- `GET /projects/{id}` - Get specific project

#### Tasks
- `GET /projects/{id}/tasks` - Get project tasks
- `POST /projects/{id}/tasks` - Create new task
- `PUT /tasks/{id}` - Update task
- `DELETE /tasks/{id}` - Delete task

#### WebSocket
- `WebSocket /ws/{user_id}` - Real-time updates

## 🔧 Configuration

### Environment Variables

#### Backend
```bash
DATABASE_URL=postgresql://user:password@localhost/taskflow_db
SECRET_KEY=your-super-secret-key-change-this-in-production
```

#### Frontend
```bash
REACT_APP_API_URL=http://localhost:8000
REACT_APP_WS_URL=ws://localhost:8000
```

## 🚢 Deployment

### Production Deployment with Docker

1. **Update environment variables** in `docker-compose.yml`
2. **Use production database** settings
3. **Set secure secret keys**
4. **Configure reverse proxy** (nginx recommended)
5. **Enable HTTPS** with SSL certificates

```yaml
# docker-compose.prod.yml example
version: '3.8'
services:
  backend:
    build: ./backend
    environment:
      DATABASE_URL: postgresql://user:password@db:5432/taskflow_db
      SECRET_KEY: your-production-secret-key
  # ... other services
```

### Cloud Deployment Options

- **AWS**: ECS, RDS, ALB
- **Google Cloud**: Cloud Run, Cloud SQL
- **Azure**: Container Instances, Database for PostgreSQL
- **Heroku**: Web dynos, Heroku Postgres
- **DigitalOcean**: App Platform, Managed Database

## 🎯 Key Features for Resume

This project demonstrates:

1. **Full-Stack Development**: End-to-end application development
2. **Real-Time Features**: WebSocket implementation for live updates
3. **Modern Tech Stack**: React, FastAPI, PostgreSQL
4. **API Design**: RESTful API with comprehensive documentation
5. **Authentication & Security**: JWT-based auth system
6. **Database Design**: Relational database with proper relationships
7. **Testing**: Unit tests for backend functionality
8. **DevOps**: Docker containerization and multi-service orchestration
9. **UI/UX**: Responsive design with modern CSS framework
10. **System Design**: Scalable architecture patterns

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔗 Related Projects

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://reactjs.org/)
- [Tailwind CSS](https://tailwindcss.com/)
- [SQLAlchemy](https://sqlalchemy.org/)

---

**Built with ❤️ for demonstrating modern full-stack development skills**
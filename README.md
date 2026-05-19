# Employee Management System (EMS)

## Overview

The Employee Management System (EMS) is a full-stack web application designed to manage employee records, user authentication, and provide analytics and reporting capabilities. The system follows a modern architecture with a FastAPI backend, React frontend, and MongoDB database.

## System Architecture

```
┌─────────────────┐
│  React Frontend │ (TypeScript + Vite)
│   (S3 + CDN)    │
└────────┬────────┘
         │ (HTTPS)
         │
┌────────▼─────────────┐
│   API Gateway        │ (Routes HTTP requests)
└────────┬─────────────┘
         │
┌────────▼─────────────────┐
│  FastAPI Lambda Backend  │ (Python)
│  - Authentication        │
│  - Employee Management   │
│  - Health Checks         │
└────────┬─────────────────┘
         │ (Async Driver)
         │
┌────────▼──────────┐
│  MongoDB on EC2   │
│  (Data Storage)   │
└───────────────────┘

┌──────────────────┐
│  AWS SSM         │ (Secret Management)
│  (JWT keys,      │
│   DB credentials)│
└──────────────────┘
```

---

## Backend Service

### Technology Stack
- **Framework**: FastAPI 0.115.0 (Python web framework for async REST APIs)
- **Server**: Uvicorn 0.30.6 (ASGI server)
- **Database Driver**: Motor 3.7.1 (Async MongoDB driver)
- **Data Validation**: Pydantic 2.9.2 + Pydantic Settings 2.5.2
- **Authentication**: Python-Jose 3.3.0 (JWT token handling) + Passlib 1.7.4 (Password hashing with bcrypt)
- **Email Validation**: Email-validator 2.2.0
- **Environment Management**: Python-dotenv 1.0.1
- **Testing**: Pytest 8.3.3 + Pytest-asyncio 0.24.0 + Mongomock-motor 0.0.34
- **HTTP Client (Testing)**: HTTPX 0.27.2
- **Code Coverage**: Coverage 7.6.1 + Pytest-cov 5.0.0

### Python Version
- Python 3.11

### API Routes

#### Authentication Routes (`/auth`)
- **POST /auth/register** - Register new user
  - Input: email, password
  - Returns: UserResponse (id, email, role)
  - Status: 201 Created

- **POST /auth/login** - Authenticate user and get JWT token
  - Input: email, password
  - Returns: LoginResponse (access_token, token_type)
  - Status: 200 OK

- **GET /auth/me** - Get current authenticated user
  - Requires: JWT token (Bearer)
  - Returns: UserResponse
  - Status: 200 OK

#### Employee Routes (`/employees`)
- **GET /employees** - Retrieve all employees
  - Returns: List[EmployeeResponse]
  - Requires: Authentication
  - Status: 200 OK

- **POST /employees** - Create new employee
  - Input: EmployeeCreate
  - Requires: Authentication + Admin role
  - Returns: EmployeeResponse
  - Status: 201 Created

- **GET /employees/{employeeId}** - Get specific employee
  - Requires: Authentication
  - Returns: EmployeeResponse
  - Status: 200 OK

- **PUT /employees/{employeeId}** - Update employee
  - Input: EmployeeUpdate (all fields optional)
  - Requires: Authentication + Admin role
  - Returns: EmployeeResponse
  - Status: 200 OK

- **DELETE /employees/{employeeId}** - Delete employee
  - Requires: Authentication + Admin role
  - Status: 204 No Content

#### Health Check Routes (`/health`)
- **GET /health** - Service health status

### Data Models

#### User Model
```
- id: string (MongoDB ObjectId)
- email: string (validated email)
- hashed_password: string (bcrypt hashed)
- role: Literal["admin", "user"] (default: "user")
- activity_log: list[ActivityLogEntry]
  - action: string
  - timestamp: datetime (UTC)
  - detail: string (optional)
```

#### Employee Model
```
- employeeId: string (pattern: ^EMP[0-9]{1,5}$, e.g., "EMP12345")
- name: string (min 2 chars)
- email: string (validated email)
- department: string
- position: string
- status: Literal["Active", "Inactive", "On Leave", "Terminated", "Retired"] (default: "Active")
- createdAt: datetime (auto-set)
- updatedAt: datetime (auto-set on update)
```

### Key Features
- **Authentication**: JWT-based authentication with role-based access control (RBAC)
- **Authorization**: Admin-only operations for employee creation, update, and deletion
- **User Roles**: Two-tier role system (admin, user)
- **Activity Logging**: User activity tracking with timestamps
- **Async Processing**: Fully asynchronous API using FastAPI and Motor for non-blocking database operations
- **CORS Support**: Configured for cross-origin requests from frontend
- **Database Indexes**: Automatic index creation on application startup
- **Input Validation**: Comprehensive Pydantic validation for all request payloads
- **Error Handling**: Standard HTTP status codes for all endpoints

### Dependencies Management
- **Development Dependencies**: Separate dev dependencies for testing and coverage (pytest, pytest-asyncio, mongomock-motor)
- **Security Dependencies**: Password hashing (passlib, bcrypt), JWT handling (python-jose)
- **Async Support**: Full async/await support with Motor for non-blocking database operations

### Configuration
- **Settings Management**: Using Pydantic Settings for environment-based configuration
- **CORS Configuration**: Allows requests from frontend on localhost:5173 (dev)
- **Database Connection**: Async MongoDB connection management with cleanup on shutdown

### Testing Framework
- Unit test files available in `/tests` directory
- Mock MongoDB support for isolated testing
- AsyncIO test support
- Coverage reporting capability

---

## Frontend Service

### Technology Stack
- **Framework**: React 19.2.6 (UI library)
- **Language**: TypeScript 6.0.2 (type safety)
- **Build Tool**: Vite 8.0.12 (modern frontend build tool)
- **Routing**: React Router DOM 7.15.1 (client-side routing)
- **HTTP Client**: Axios 1.16.1 (HTTP requests)
- **Styling**: CSS (custom)
- **Testing**: Vitest 4.1.6 (unit testing) + React Testing Library 16.3.2
- **Linting**: ESLint 10.3.0 + TypeScript ESLint 8.59.2
- **Code Coverage**: Vitest coverage plugin with V8 reporting

### Node/npm Version
- Node modules managed via npm
- Vite configuration for optimized builds

### Pages/Routes

#### Public Routes
- **/ (root)** - Redirects to /login
- **/login** - User login page
- **/register** - User registration page

#### Protected Routes (Require Authentication)
- **/dashboard** - Main dashboard with navigation cards
  - Shows user welcome message
  - Quick access to Employees, Charts, and Reports sections
  
- **/employees** - Employee list view
  - Display all employees with pagination/filtering
  - Edit and delete capabilities (admin only)
  
- **/employees/new** - Employee creation form
  - Create new employee record (admin only)
  
- **/employees/:id/edit** - Employee edit form
  - Update existing employee record (admin only)
  
- **/charts** - Employee data visualization
  - Charts and graphical representations of employee data
  
- **/reports** - Analytics and reporting
  - Employee analytics, reports, and data insights
  
- **/profile** - User profile page
  - Current user information and settings

### Key Components

#### `AuthContext` (`/context/AuthContext.tsx`)
- Global authentication state management
- Manages user session and JWT tokens
- Provides authentication context to entire application

#### `ProtectedRoute` (`/components/ProtectedRoute.tsx`)
- Route guard component
- Restricts access to authenticated routes
- Redirects unauthenticated users to login

#### `Navbar` (`/components/Navbar.tsx`)
- Navigation bar component
- Displays across authenticated routes
- User menu and navigation links

### Hooks

#### `useCurrentUser` (`/hooks/useCurrentUser.ts`)
- Custom hook to fetch and cache current user info
- Handles loading and error states

#### `useEmployees` (`/hooks/useEmployees.ts`)
- Custom hook for employee data management
- CRUD operations for employee records

### Services

#### `authService` (`/services/authService.ts`)
- User registration
- User login
- JWT token management
- Get current user info

#### `employeeService` (`/services/employeeService.ts`)
- Get all employees
- Get single employee
- Create employee
- Update employee
- Delete employee

### API Client

#### `axios` (`/api/axios.ts`)
- Configured HTTP client
- Automatic JWT token inclusion in headers
- Base URL configuration pointing to backend API

### Features
- **Protected Routes**: Role-based access control with ProtectedRoute component
- **Authentication State**: Global authentication context for state management
- **JWT Token Handling**: Automatic token inclusion in API requests
- **User Sessions**: Persistent session management
- **Error Handling**: User-friendly error messages
- **Loading States**: Loading indicators during data fetching
- **Component Testing**: Test files for critical components (Dashboard, EmployeesForm, EmployeesList, Login, Register)
- **Type Safety**: Full TypeScript support with strict typing

### Build Configuration
- **Production Build**: Optimized build via `npm run build` (TypeScript compilation + Vite build)
- **Development Server**: HMR (Hot Module Replacement) enabled for development
- **Preview**: Local preview of production build via `npm run preview`

### Testing & Linting
- **Unit Tests**: Vitest framework with React Testing Library
- **Code Coverage**: Coverage reports available
- **Linting**: ESLint configuration for code quality
- **Test Watch Mode**: Available for continuous testing during development

---

## Database

### MongoDB
- **Type**: NoSQL document database
- **Connection**: Async connection via Motor (Python async MongoDB driver)
- **Collections**:
  - **users** - User accounts with authentication credentials and activity logs
  - **employees** - Employee records with department and position information

### Database Indexes
- Automatically created on application startup via `ensure_indexes()` function
- Ensures optimal query performance for frequently accessed fields

---

## Authentication & Security

### Authentication Flow
1. User registers with email and password
2. Password is hashed using bcrypt (via Passlib)
3. On login, credentials are validated and JWT token is issued
4. JWT token is stored in frontend (localStorage or session storage)
5. Token is included in Authorization header for protected endpoints
6. Backend validates token signature and expiry before processing request

### JWT Details
- **Algorithm**: HS256 (symmetric encryption)
- **Issuer**: FastAPI backend
- **Contains**: User ID, email, and role claims
- **Expiration**: Configurable TTL

### Role-Based Access Control (RBAC)
- **Admin Role**: Can create, update, and delete employees
- **User Role**: Can only view employee data

### Password Security
- **Hashing Algorithm**: Bcrypt with Argon2 alternative
- **Password Requirements**: Minimum 6 characters, maximum 128 characters
- **Salt**: Automatically generated and stored with hash

---

## Deployment Information

### GitHub Repository
- **Version Control**: GitHub for source code management and version control
- **Repository Structure**:
  - Separate directories for `backend/` and `frontend/` code
  - `terraform/` directory for infrastructure as code
  - Root `README.md` for high-level documentation
  - `Makefile` for common development tasks

- **Branching Strategy**: 
  - `main` branch for production-ready code
  - `develop` branch for staging/integration
  - Feature branches for development work

- **CI/CD Integration**: GitHub Actions for:
  - Automated testing on pull requests
  - Backend: pytest execution and coverage reporting
  - Frontend: npm test and linting checks
  - Build verification for production deployments

- **Secrets Management**:
  - GitHub Secrets for storing sensitive values (JWT keys, DB credentials, API keys)
  - Environment-specific secret configuration
  - Integration with AWS SSM for runtime secrets

- **Code Organization**:
  - `/backend` - FastAPI application code and tests
  - `/frontend` - React TypeScript application code and tests
  - `/terraform` - Infrastructure as code for AWS provisioning
  - Documentation files (README, deployment guides)

- **Pull Request Workflow**:
  - Code review requirement before merging
  - Automated tests must pass
  - CI/CD pipeline validation
  - Deployment approval process for production releases

### Infrastructure as Code (Terraform)
- **Tool**: Terraform for provisioning and managing all AWS resources
- **Repository Source**: Terraform clones the GitHub repository to access infrastructure code and application code for deployment
- **Resources Provisioned**:
  - EC2 instance for MongoDB
  - Lambda function for backend API
  - API Gateway for HTTP routing
  - S3 bucket for static frontend files
  - CloudFront distribution for content delivery
  - IAM roles and policies for service permissions
  - Security groups and network configuration
  - SSM Parameter Store for secret management
  
- **Terraform Files**: Infrastructure code organized in Terraform modules for:
  - Networking and VPC configuration
  - EC2 MongoDB instance setup
  - Lambda function deployment
  - API Gateway configuration
  - S3 and CloudFront distribution
  - IAM roles and security policies
  - SSM parameters for secrets

- **State Management**: Terraform state stored for tracking deployed resources
- **Environment Variables**: Backend environment variables populated from SSM via Terraform

---

### Backend (Lambda Function)
- **Runtime**: Python 3.11
- **Handler**: `app.main:app` (Uvicorn ASGI app)
- **Environment Variables Required**:
  - `MONGODB_URL` - Connection string for MongoDB (EC2 instance)
  - `JWT_SECRET_KEY` - Secret key for JWT token signing
  - `JWT_ALGORITHM` - Algorithm for JWT (HS256)
  - `JWT_EXPIRATION_HOURS` - Token expiration time in hours
  - `ALLOWED_ORIGINS` - CORS allowed origins (frontend S3 URL)
  
- **Managed via**: AWS SSM Parameter Store / Secrets Manager

### Frontend (S3 + CloudFront)
- **Build Output**: Static files in `/dist` directory after build
- **S3 Bucket**: Configured for static website hosting
- **CloudFront Distribution**: CDN for global distribution and caching
- **CORS Configuration**: Configured to accept requests from CloudFront domain
- **Build Command**: `npm run build` produces optimized production files

### MongoDB (EC2)
- **Deployment**: EC2 instance running MongoDB daemon
- **Connection Port**: 27017 (default)
- **Authentication**: Username/password configured via SSM
- **Data Persistence**: EBS volume attached to EC2 instance
- **Backup Strategy**: Configurable MongoDB backup to S3

### API Gateway
- **Integration**: Lambda integration for backend routes
- **Endpoints**: Maps HTTP requests to Lambda function
- **Methods**: Supports GET, POST, PUT, DELETE
- **Stages**: dev, staging, production
- **CORS**: Configured to allow requests from CloudFront domain

### Secret Management (AWS SSM Parameter Store)
- **JWT_SECRET_KEY** - Secure JWT signing key
- **MONGODB_URL** - MongoDB connection string with credentials
- **ALLOWED_ORIGINS** - Frontend URL for CORS validation

---

## Local Development Setup

### Prerequisites
- **Backend**: Python 3.11, MongoDB (local or remote)
- **Frontend**: Node.js (compatible with npm)
- **Tools**: Git, Make (optional, for Makefile commands)

### Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

### Frontend Setup
```bash
cd frontend
npm install
```

### Running Local Development
```bash
# Backend (from backend directory)
uvicorn app.main:app --reload

# Frontend (from frontend directory, in new terminal)
npm run dev
```

### Running Tests
```bash
# Backend (from backend directory)
pytest

# Frontend (from frontend directory)
npm run test
```

---

## Pushing Code to GitHub

### Git Workflow

#### 1. Initialize Repository (First Time)
```bash
git init
git remote add origin https://github.com/your-username/EMS.git
```

#### 2. Configure Git
```bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

#### 3. Standard Git Workflow
```bash
# 1. Create a feature branch
git checkout -b feature/your-feature-name

# 2. Make changes to backend and/or frontend code
# (Edit files in backend/ or frontend/ directories)

# 3. Stage changes
git add .
# Or stage specific files/directories
git add backend/
git add frontend/

# 4. Commit with descriptive message
git commit -m "feat: description of changes"

# 5. Push to GitHub
git push origin feature/your-feature-name
```

#### 4. Create Pull Request
- Navigate to GitHub repository
- Create Pull Request from feature branch to `develop` branch
- Add description of changes
- Request code review
- Ensure CI/CD tests pass

#### 5. Merge to Develop
- After code review approval and tests pass
- Merge pull request into `develop` branch
- Delete feature branch after merge

#### 6. Release to Production
```bash
# Checkout develop branch
git checkout develop
git pull origin develop

# Create release branch
git checkout -b release/v1.0.0

# Merge develop into main
git checkout main
git pull origin main
git merge develop

# Tag the release
git tag -a v1.0.0 -m "Release version 1.0.0"

# Push main branch and tags
git push origin main
git push origin --tags
```

### Important Files to Commit
- `backend/` - All backend Python code
- `frontend/` - All React TypeScript code
- `terraform/` - Infrastructure as code
- `README.md` - Documentation
- `Makefile` - Build/run commands
- `.gitignore` - Files to exclude from version control

### Files NOT to Commit
- `backend/venv/` - Virtual environment (add to .gitignore)
- `frontend/node_modules/` - npm packages (add to .gitignore)
- `backend/.env` - Environment variables with secrets (add to .gitignore)
- Frontend build output (handled by CI/CD)
- IDE-specific files (.vscode/, .idea/)
- Terraform state files (managed separately)

### Commit Message Convention
```
type(scope): subject

body (optional)

footer (optional)
```

Examples:
- `feat(auth): implement JWT token refresh`
- `fix(employees): correct email validation regex`
- `docs(readme): update deployment instructions`
- `test(auth): add login endpoint tests`
- `refactor(db): optimize MongoDB queries`

---

## Project Structure

### Backend Directory Structure
```
backend/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── auth/
│   │   └── utils.py           # Authentication utilities
│   ├── controller/
│   │   ├── auth.py            # Authentication logic
│   │   └── employees.py       # Employee management logic
│   ├── core/
│   │   └── settings.py        # Configuration settings
│   ├── db/
│   │   └── mongo_db.py        # MongoDB connection and management
│   ├── dependencies/
│   │   ├── employees.py       # Dependency injection for employees
│   │   └── users.py           # Dependency injection for users/auth
│   ├── models/
│   │   ├── employees.py       # Employee Pydantic models
│   │   └── users.py           # User Pydantic models
│   ├── repository/
│   │   ├── employees.py       # Employee data access layer
│   │   └── users.py           # User data access layer
│   └── routes/
│       ├── auth.py            # Authentication routes
│       ├── employees.py       # Employee routes
│       └── health.py          # Health check routes
├── tests/
│   ├── conftest.py            # Pytest configuration
│   ├── test_auth_login.py     # Login endpoint tests
│   ├── test_auth_me.py        # Current user endpoint tests
│   ├── test_auth_register.py  # Registration endpoint tests
│   ├── test_employees_*.py    # Employee CRUD tests
│   ├── test_health.py         # Health check tests
│   └── test_mongo_connection.py # Database connection tests
├── requirements.txt           # Python dependencies
├── README.md                  # Backend documentation
└── pytest.ini                 # Pytest configuration
```

### Frontend Directory Structure
```
frontend/
├── src/
│   ├── main.tsx               # Vite entry point
│   ├── App.tsx                # Root React component with routing
│   ├── App.css                # Global styles
│   ├── index.css              # Base styles
│   ├── api/
│   │   └── axios.ts           # Configured Axios HTTP client
│   ├── components/
│   │   ├── Navbar.tsx         # Navigation bar
│   │   └── ProtectedRoute.tsx # Route protection wrapper
│   ├── context/
│   │   └── AuthContext.tsx    # Authentication context provider
│   ├── hooks/
│   │   ├── useCurrentUser.ts  # Hook for current user data
│   │   └── useEmployees.ts    # Hook for employee operations
│   ├── pages/
│   │   ├── Login.tsx          # Login page
│   │   ├── Register.tsx       # Registration page
│   │   ├── Dashboard.tsx      # Main dashboard
│   │   ├── EmployeesList.tsx  # Employee list view
│   │   ├── EmployeesForm.tsx  # Employee create/edit form
│   │   ├── Charts.tsx         # Data visualization
│   │   ├── Reports.tsx        # Analytics and reports
│   │   └── Profile.tsx        # User profile
│   ├── services/
│   │   ├── authService.ts     # Authentication API calls
│   │   └── employeeService.ts # Employee API calls
│   └── tests/
│       ├── Dashboard.test.tsx
│       ├── EmployeesForm.test.tsx
│       ├── EmployeesList.test.tsx
│       ├── Login.test.tsx
│       └── Register.test.tsx
├── index.html                 # HTML template
├── vite.config.ts             # Vite build configuration
├── tsconfig.json              # TypeScript configuration
├── tsconfig.app.json          # App-specific TypeScript config
├── tsconfig.node.json         # Node-specific TypeScript config
├── eslint.config.js           # ESLint rules
├── package.json               # Dependencies and scripts
└── README.md                  # Frontend documentation
```

---

## Key Files for AWS Deployment Configuration

### Backend Configuration File
- `backend/app/core/settings.py` - Pydantic Settings for environment variable management
- `backend/app/db/mongo_db.py` - MongoDB connection logic requiring MongoDB URL

### Frontend Build Output
- `frontend/dist/` - Static files generated after `npm run build`

### API Documentation
- FastAPI auto-generates interactive API docs at `/docs` (Swagger UI)
- ReDoc docs available at `/redoc`

---

## Performance Considerations for AWS

### Backend Optimization
- **Async Operations**: All database operations are async for handling concurrent Lambda invocations
- **Connection Pooling**: Motor handles connection pooling to MongoDB
- **Lambda Cold Start**: Python 3.11 runtime with minimal dependencies

### Frontend Optimization
- **Static Site Hosting**: S3 bucket with CloudFront CDN
- **Vite Build Output**: Optimized and minified production build
- **Caching**: CloudFront caching policies for improved performance

### Database Optimization
- **Index Strategy**: Indexes on frequently queried fields (email, employeeId)
- **Connection Limits**: EC2 MongoDB instance sizing for expected concurrency

---

## Error Handling

### HTTP Status Codes
- **200**: Successful GET request
- **201**: Successful resource creation
- **204**: Successful deletion (no content)
- **400**: Bad request (validation error)
- **401**: Unauthorized (missing/invalid token)
- **403**: Forbidden (insufficient permissions)
- **404**: Resource not found
- **500**: Internal server error

### Validation Errors
- Pydantic provides detailed validation error messages in response body
- Email validation includes format and length checks
- Employee ID follows pattern validation (EMP[0-9]{1,5})

---

## Monitoring & Logging

### Backend Logging
- FastAPI logs request/response information
- Uvicorn logs server startup and shutdown events
- Application logs authentication attempts and data modifications

### Frontend Error Handling
- Console error logging for debugging
- User-friendly error messages in UI
- Loading states for async operations

### AWS Monitoring Integration Points
- **CloudWatch**: Lambda execution logs and metrics
- **X-Ray**: Tracing for Lambda and API Gateway
- **CloudWatch Logs**: Application and database logs

---

## Dependencies Summary

### Backend Dependencies (19 packages)
**Core Framework**: fastapi, uvicorn
**Database**: motor, pymongo
**Validation**: pydantic, pydantic-settings, email-validator
**Authentication**: passlib, python-jose, argon2-cffi
**Utils**: python-dotenv
**Testing**: pytest, pytest-asyncio, httpx, mongomock-motor, coverage, pytest-cov

### Frontend Dependencies (3 packages)
**Core**: react, react-dom, react-router-dom
**HTTP**: axios

**Total DevDependencies**: ESLint, TypeScript, Vitest, Testing Library, Vite, and related tools

---

## Summary

The Employee Management System (EMS) is a modern, production-ready full-stack application with:
- **Backend**: FastAPI-based REST API with async MongoDB operations and JWT authentication
- **Frontend**: React TypeScript application with protected routes and comprehensive UI
- **Database**: MongoDB for data persistence
- **Security**: Role-based access control, password hashing, JWT tokens
- **Testing**: Comprehensive test suites for both backend and frontend
- **Deployment**: Designed for AWS Lambda (backend), S3 (frontend), API Gateway, EC2 (MongoDB), and SSM (secrets)

This README serves as the foundation for creating the AWS deployment documentation and architecture guide.

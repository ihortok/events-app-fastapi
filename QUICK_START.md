# Quick Start Guide

### What's Built

✅ **Complete FastAPI Backend** with all endpoints
✅ **Database Models** - User, Event, Friendship, EventInvitation, InviteToken
✅ **Authentication System** - JWT-based with password hashing
✅ **5 API Route Modules**:
- Authentication (register, login, register-with-token)
- Users (profile management)
- Events (CRUD operations)
- Friendships (friend requests, accept/reject)
- Invitations (invite friends, accept/decline, token validation)

✅ **Database initialized** with sample data

## Running the API

### Start the server:

```bash
uv run python main.py
```

Or with uvicorn:

```bash
uv run uvicorn main:app --reload
```

The API will be available at:
- **API Base**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc

## Testing the API

### Option 1: Use the Interactive Swagger UI

1. Open http://localhost:8000/docs in your browser
2. Click on any endpoint to try it out
3. For protected endpoints, click "Authorize" button and login first

### Option 2: Use the test script

```bash
chmod +x test_api.sh
./test_api.sh
```

### Option 3: Manual cURL commands

**Login:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice&password=password123"
```

**Get user profile (replace TOKEN with the access_token from login):**
```bash
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

**Create an event:**
```bash
curl -X POST "http://localhost:8000/api/v1/events" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Weekend Hike",
    "description": "Hiking trip to the mountains",
    "location": "Mountain Trail",
    "start_time": "2025-11-05T10:00:00",
    "end_time": "2025-11-05T16:00:00"
  }'
```

## Sample User Credentials

The database is pre-seeded with these test users:

- **Username**: `alice` | **Password**: `password123`
- **Username**: `bob` | **Password**: `password123`
- **Username**: `charlie` | **Password**: `password123`

Alice and Bob are already friends. Alice and Charlie are also friends.

## Key Features Implemented

### 1. User Authentication
- Register new users
- Login with JWT tokens
- Secure password hashing with bcrypt

### 2. Event Management
- Create, update, delete events
- List all events (created + invited)
- Only event creators can modify their events

### 3. Friendship System
- Send friend requests
- Accept/reject requests
- List friends
- Bidirectional friendships

### 4. Event Invitations
- Invite friends to events
- Accept/decline invitations
- View pending invitations

### 5. Invite URL System (Special Feature!)
When a user has no friends, they can:
1. Generate a shareable invite token/URL for an event
2. Share this URL with new users
3. New users register via the URL
4. They automatically become friends with the event creator
5. They're automatically invited to the event

**Generate invite token:**
```bash
curl -X POST "http://localhost:8000/api/v1/events/1/invite-tokens" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "max_uses": 10,
    "expire_hours": 168
  }'
```

**Validate token (public endpoint):**
```bash
curl "http://localhost:8000/api/v1/invitations/validate-token/YOUR_TOKEN_HERE"
```

**Register with token:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register-with-token" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "username": "newuser",
    "password": "securepass123",
    "invite_token": "YOUR_TOKEN_HERE"
  }'
```

## Project Structure

```
events-app-fastapi/
├── app/
│   ├── api/v1/           # All API endpoints
│   ├── core/             # Config & security
│   ├── models/           # Database models
│   ├── schemas/          # Pydantic validation schemas
│   ├── utils/            # Helper functions
│   └── database.py       # DB connection
├── main.py               # FastAPI app entry point
├── init_db.py            # Database initialization
├── pyproject.toml        # Dependencies (uv)
└── events_app.db         # SQLite database (auto-created)
```

## Next Steps - React Frontend

Now that the backend is complete, the next phase would be to build the React frontend. This would include:

1. **Setup React with TypeScript + Vite**
2. **Authentication UI**
   - Login/Register forms
   - JWT token storage and management
   - Protected routes

3. **Event Management UI**
   - Event list view
   - Create/edit event forms
   - Event detail pages

4. **Friends & Invitations**
   - Friend request management
   - Event invitation handling
   - Invite URL generation and sharing

5. **State Management**
   - React Query for server state
   - Zustand for client state

Would you like me to proceed with the React frontend implementation?

## Troubleshooting

**Port already in use:**
```bash
lsof -ti:8000 | xargs kill -9
```

**Reset database:**
```bash
rm events_app.db
uv run python init_db.py --seed
```

**Check API docs:**
Visit http://localhost:8000/docs for complete API documentation

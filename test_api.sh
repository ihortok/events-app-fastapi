#!/bin/bash
# Simple API test script

BASE_URL="http://localhost:8000/api/v1"

echo "=== Testing Events Manager API ==="
echo ""

# Test 1: Health check
echo "1. Health Check"
curl -s http://localhost:8000/health | jq .
echo ""

# Test 2: Login
echo "2. Login as alice"
TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice&password=password123" | jq -r '.access_token')

if [ "$TOKEN" != "null" ]; then
  echo "✓ Login successful"
  echo "Token: ${TOKEN:0:20}..."
else
  echo "✗ Login failed"
  exit 1
fi
echo ""

# Test 3: Get current user
echo "3. Get current user profile"
curl -s -X GET "$BASE_URL/users/me" \
  -H "Authorization: Bearer $TOKEN" | jq .
echo ""

# Test 4: List events
echo "4. List user's events"
curl -s -X GET "$BASE_URL/events" \
  -H "Authorization: Bearer $TOKEN" | jq .
echo ""

# Test 5: List friends
echo "5. List friends"
curl -s -X GET "$BASE_URL/friendships" \
  -H "Authorization: Bearer $TOKEN" | jq .
echo ""

# Test 6: List invitations
echo "6. List event invitations"
curl -s -X GET "$BASE_URL/invitations" \
  -H "Authorization: Bearer $TOKEN" | jq .
echo ""

echo "=== API Tests Complete ==="

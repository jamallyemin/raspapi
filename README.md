# detective api

a simple, text-based murder mystery game played entirely through api requests.

## how to play

1. **start a game**
   send a `GET` request to `/game/new` to get your player token.
   
2. **check status**
   send a `GET` request to `/game/{token}` to view your current room, exits, and found clues.
   
3. **take actions**
   send a `POST` request to `/game/{token}/action` with a json body to move or look around.

### examples

**move to a new room:**
```json
{
  "action": "go library"
}
```

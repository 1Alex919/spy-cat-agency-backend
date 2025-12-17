# Spy Cat Agency Backend

Django + PostgreSQL REST API for managing spy cats, missions, and targets.

**Stack:** Django REST Framework, PostgreSQL, TheCatAPI (breed validation)

---

## Quick Start

```bash
# 1. Virtualenv
python -m venv venv
venv\Scripts\activate  # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. PostgreSQL setup
CREATE DATABASE sca;
CREATE USER sca_user WITH PASSWORD 'sca_password';
GRANT ALL PRIVILEGES ON DATABASE sca TO sca_user;

# 4. Create .env file (same folder as manage.py)
POSTGRES_DB=sca
POSTGRES_USER=sca_user
POSTGRES_PASSWORD=sca_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# 5. Run
python manage.py migrate
python manage.py runserver
```

API: `http://localhost:8000/api/`

**Postman Collection:** [View Collection](https://crimson-astronaut-3551299.postman.co/workspace/Oleksiy-Makeiev's-Workspace~ac6b3003-fdcf-4653-845f-58f98d2af2ad/collection/50887042-592de160-a869-4d47-9cc3-bf97099d3ca4?action=share&source=copy-link&creator=50887042)

---

## Business Rules

- Cat can have **only one active mission** at a time
- Mission must have **1–3 targets**
- Target notes **locked** when target or mission is completed
- Mission auto-completes when all targets are done

---

## API Endpoints

### Spy Cats

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/cats/` | List all cats |
| `POST` | `/api/cats/` | Create cat (validates breed via TheCatAPI) |
| `GET` | `/api/cats/{id}/` | Get cat by ID |
| `PATCH` | `/api/cats/{id}/` | Update salary only |
| `DELETE` | `/api/cats/{id}/` | Delete cat |

**Create example:**
```json
{
  "name": "Whiskers",
  "years_of_experience": 5,
  "breed": "Siamese",
  "salary": "4500.00"
}
```

### Missions

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/missions/` | List missions (with cat & targets) |
| `POST` | `/api/missions/` | Create mission with 1–3 targets |
| `GET` | `/api/missions/{id}/` | Get mission by ID |
| `DELETE` | `/api/missions/{id}/` | Delete mission (only if no cat assigned) |
| `POST` | `/api/missions/{id}/assign-cat/` | Assign cat to mission |

**Create example:**
```json
{
  "cat_id": 1,
  "targets": [
    { "name": "Target A", "country": "USA", "notes": "Surveillance" },
    { "name": "Target B", "country": "France", "notes": "Infiltration" }
  ]
}
```

**Assign cat:**
```json
{ "cat_id": 1 }
```

### Targets

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/targets/` | List all targets |
| `GET` | `/api/targets/{id}/` | Get target by ID |
| `PATCH` | `/api/targets/{id}/` | Update notes or mark completed |

**Update example:**
```json
{ "notes": "Updated report" }
```
```json
{ "is_completed": true }
```

---

## Validation Rules

- **Breed:** Validated via TheCatAPI → unknown breed returns `400`
- **Mission deletion:** Blocked if cat assigned → `400`
- **Cat assignment:** Blocked if cat has active mission → `400`
- **Target updates:** Blocked if target/mission completed → `400`
- **Target count:** Must be 1–3 per mission → otherwise `400`

All errors return `400 Bad Request` with details in JSON response.


## Spy Cat Agency Backend (Django + PostgreSQL)

This project implements the Spy Cat Agency (SCA) management backend using **Django**, **Django REST Framework**, and **PostgreSQL**.

### Main Concepts

- **SpyCat**
  - Fields: `name`, `years_of_experience`, `breed`, `salary`.
  - Breed is validated against **TheCatAPI** (`https://api.thecatapi.com/v1/breeds/search?q=<breed>`).
  - Endpoints allow: create, list, retrieve, delete, and **update salary**.

- **Mission**
  - Fields: `cat` (optional, one-to-one), `is_completed`, timestamps.
  - Created **together with 1–3 targets** in a single request.
  - A mission **cannot be deleted** if it is assigned to a cat.
  - When all targets are completed, the mission is automatically marked completed.

- **Target**
  - Fields: `mission`, `name`, `country`, `notes`, `is_completed`.
  - Created only as part of mission creation.
  - Notes cannot be changed when the target or its mission is completed.

### Tech Stack

- Django 5
- Django REST Framework
- PostgreSQL
- `psycopg2-binary` (PostgreSQL driver)
- `requests` + `python-dotenv` for external API and config.

---

## Setup

### 1. Create and activate virtual environment

```bash
cd tests
python -m venv venv
venv\Scripts\activate  # Windows
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure PostgreSQL

Create a database and user in PostgreSQL, for example:

```sql
CREATE DATABASE sca;
CREATE USER sca_user WITH PASSWORD 'sca_password';
GRANT ALL PRIVILEGES ON DATABASE sca TO sca_user;
```

Then create a `.env` file in the project root (same folder as `manage.py`), e.g.:

```bash
POSTGRES_DB=sca
POSTGRES_USER=sca_user
POSTGRES_PASSWORD=sca_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# Optional: TheCatAPI key (for better quota)
THE_CAT_API_KEY=your_api_key_here
```

### 4. Apply migrations

```bash
python manage.py migrate
```

### 5. Run development server

```bash
python manage.py runserver
```

The API will be available at: `http://localhost:8000/api/`.

---

## Postman Collection

- **File in repo**: `sca_postman_collection.json`
- **Base URL variable**: `{{baseUrl}}` (by default `http://localhost:8000`).
- The collection defines all main endpoints:
  - Spy cats: list/create/get/delete/update salary.
  - Missions: list/create with targets/get/delete/assign cat.
  - Targets: list/get/update notes/mark as completed.

### How to use in Postman

- Open Postman → **Import** → select `sca_postman_collection.json`.
- After import, go to **Variables** of the collection and adjust:
  - `baseUrl` (e.g. `http://localhost:8000` or your deployed URL),
  - ids (`catId`, `missionId`, `targetId`) if you want default values.
- Optionally, publish the collection in your Postman account and replace this placeholder with the public URL:
  - **Postman public link**: _TODO: add your shared Postman collection URL here_

---

## API Overview

Base path: `/api/`

### Spy Cats

- **List cats**
  - `GET /api/cats/`

- **Create cat**
  - `POST /api/cats/`
  - Body:
    ```json
    {
      "name": "Whiskers",
      "years_of_experience": 5,
      "breed": "Siamese",
      "salary": "4200.00"
    }
    ```

- **Retrieve cat**
  - `GET /api/cats/{id}/`

- **Delete cat**
  - `DELETE /api/cats/{id}/`

- **Update salary**
  - `PATCH /api/cats/{id}/`
  - Body:
    ```json
    { "salary": "5000.00" }
    ```

> Note: On create/update, breed is validated via TheCatAPI. If the breed is unknown or the external service fails, you get a 400 with an error message.

### Missions

- **List missions**
  - `GET /api/missions/`

- **Get single mission**
  - `GET /api/missions/{id}/`

- **Create mission with targets**
  - `POST /api/missions/`
  - Body (cat is optional, can be assigned later):
    ```json
    {
      "cat_id": 1,
      "targets": [
        { "name": "Target A", "country": "USA", "notes": "Bank surveillance" },
        { "name": "Target B", "country": "France", "notes": "Embassy infiltration" }
      ]
    }
    ```
  - Business rules:
    - Mission must include **1 to 3 targets**.
    - Targets are created and bound to this mission.

- **Delete mission**
  - `DELETE /api/missions/{id}/`
  - Fails with 400 if mission is already assigned to a cat.

- **Assign cat to mission**
  - `POST /api/missions/{id}/assign-cat/`
  - Body:
    ```json
    { "cat_id": 1 }
    ```
  - Business rules:
    - Cannot assign a cat to a **completed** mission.
    - Cat may have at most **one active mission** (mission where `is_completed = false`).

### Targets

Targets are created together with missions but can be viewed and updated separately.

- **List targets**
  - `GET /api/targets/`

- **Get single target**
  - `GET /api/targets/{id}/`

- **Update target (notes / completion)**
  - `PATCH /api/targets/{id}/`
  - Body examples:
    - Update notes:
      ```json
      { "notes": "Updated field report: more guards than expected." }
      ```
    - Mark as completed:
      ```json
      { "is_completed": true }
      ```
  - Business rules:
    - If **mission is completed** → target cannot be changed (400).
    - If **target is completed** → its `notes` cannot change anymore (400).
    - When **all targets of a mission** are completed, the mission is automatically set to `is_completed = true`.

---

## Notes

- All API responses are JSON.
- Validation errors return HTTP **400** with detailed messages.
- If TheCatAPI is unavailable during breed validation, the service returns 400 with an explanatory message.



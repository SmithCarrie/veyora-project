# Veyora

Veyora is a Flask-based REST API for vegan meal planning.

## Project Purpose

Veyora provides the foundation for managing personal vegan meal plans.

## Project Structure

```text
veyora-project/
│
├── .env.example
├── .gitattributes
├── .gitignore
├── README.md
├── requirements.txt
│
└── veyora/
    ├── __init__.py
    ├── config.py
    ├── extensions.py
    └── routes.py
```

### File Descriptions

- `veyora/__init__.py`: Flask application factory and blueprint registration.
- `veyora/config.py`: Development, testing, and production configuration classes.
- `veyora/extensions.py`: SQLAlchemy and Flask-Migrate initialization.
- `veyora/routes.py`: Application routes and health-check endpoint.
- `requirements.txt`: Python project dependencies.
- `.env.example`: Example environment configuration without secrets.
- `.gitignore`: Excludes sensitive and local development files.
- `.gitattributes`: Configures consistent Git line endings.

## Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/SmithCarrie/veyora-project.git
cd veyora-project
```

### 2. Create a Virtual Environment

```powershell
python -m venv venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Copy the example configuration file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the required environment variables.

### 6. Initialize or Upgrade the Database

Follow the database migration instructions in the Migrations section below.

### 7. Start the Flask Application

```powershell
python -m flask --app veyora run --debug
```

### 8. Verify the Application

Open a browser and visit:

http://127.0.0.1:5000/health

The endpoint should return a successful JSON response.

## Environment Variables

Veyora uses `python-dotenv` to load environment-specific configuration from a `.env` file.

The `.env` file is excluded from Git to prevent sensitive information from being committed.

### Example Configuration

```dotenv
APP_ENV=development

DATABASE_URL=

JWT_SECRET=
```

### Variable Descriptions

| Variable | Description |
|----------|-------------|
| `APP_ENV` | Selects development, testing, or production configuration. |
| `DATABASE_URL` | Defines the database connection URL. |
| `JWT_SECRET` | Secret used for JWT configuration. |

### Development Configuration

Set:

```dotenv
APP_ENV=development
```

If `DATABASE_URL` is empty, Veyora uses the development SQLite database:

```text
sqlite:///dev.db
```

Flask-SQLAlchemy stores this database relative to the application's instance directory.

### JWT Secret

Generate a secure JWT secret using:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into `.env`:

```dotenv
JWT_SECRET=your-generated-secret
```

Never commit actual secrets to GitHub.

### Production Configuration

For production, configure:

```dotenv
APP_ENV=production
DATABASE_URL=your-production-database-url
JWT_SECRET=your-secure-production-secret
```

Production requires an explicitly configured database URL and JWT secret.

## Migrations

Veyora uses Flask-Migrate and SQLAlchemy for database migration management.

Database migrations track changes to database tables and models as the application develops.

### 1. Initialize Migrations

When creating the migration repository for the first time:

```powershell
python -m flask --app veyora db init
```

This creates the migration directory.

Run this command only once per project.

### 2. Generate a Migration

After defining or changing database models:

```powershell
python -m flask --app veyora db migrate -m "Describe database changes"
```

Review the generated migration before applying it.

### 3. Apply Migrations

```powershell
python -m flask --app veyora db upgrade
```

This applies pending database migrations.

### Important Notes

- Do not run `db init` again if the migration repository already exists.
- Generate new migrations when database models change.
- Apply existing migrations after cloning the repository.
- Commit migration scripts so other developers can reproduce the database schema.
- If no models or migrations exist yet, migration generation is not required.

## Smoke Test

The following checks verify that Veyora starts correctly, loads its development configuration, responds to HTTP requests, and maintains a clean Git history.

### 1. Verify Application Startup

From the project root, activate the virtual environment and run:

```powershell
python -m flask --app veyora run --debug
```

Expected results:

- Flask starts without errors.
- `DevelopmentConfig` is loaded.
- The development server listens on port 5000.

Leave the server running.

### 2. Verify the Health Endpoint

Open a second PowerShell terminal and run:

```powershell
curl.exe -i http://127.0.0.1:5000/health
```

Expected HTTP status:

```text
HTTP/1.1 200 OK
```

Expected JSON response:

```json
{
  "application": "Veyora",
  "status": "ok"
}
```

This confirms that the application can handle HTTP requests and return JSON responses.

### 3. Verify Database Configuration

From the project root, run:

```powershell
python -m flask --app veyora shell
```

Inside the Flask shell:

```python
from veyora.extensions import db
print(db.engine.url)
```

For the default development configuration, the database should resolve to:

```text
instance/dev.db
```

Exit the Flask shell:

```python
exit()
```

This confirms the database connection URL used by Flask-SQLAlchemy.

### 4. Verify Git Status and History

Run:

```powershell
git status
git log --oneline -5
```

Expected results:

- The working tree is clean.
- The current branch is synchronized with its remote.
- Recent commits have descriptive messages.

These checks help confirm that the Veyora Flask skeleton is ready for continued development.


## Development Workflow

Veyora uses Git feature branches to keep development organized.

### Create a Feature Branch

```powershell
git switch main
git pull origin main
git switch -c feature/new-feature
```

### Commit Changes

```powershell
git add .
git commit -m "Describe why the change was made"
```

### Push the Feature Branch

```powershell
git push -u origin feature/new-feature
```

Feature branches are reviewed and merged into `main` after verification.

## Git Security

The `.gitignore` file excludes:

- `.env` and other local environment files
- Virtual environments
- Python cache files
- Local SQLite databases
- Flask instance files
- Editor-specific configuration

The `.env.example` file remains tracked so new developers can configure their own environments without exposing secrets.

## Project Status

Veyora currently includes:

- Flask application factory
- Environment-specific configuration classes
- SQLAlchemy integration
- Flask-Migrate integration
- Health-check endpoint
- Git version control
- Feature-branch development workflow

Additional API functionality will be developed in future project units.
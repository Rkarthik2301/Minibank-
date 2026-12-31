# MiniBank

MiniBank is a simple digital banking web application built using **Python, Flask, PostgreSQL, Docker, and GitHub Container Registry (GHCR)**.

It allows users to register, log in, view their account balance, transfer money to other users, and view their transaction history.

The application is distributed as a pre-built Docker image. Users do not need to download the source code or install Python and PostgreSQL separately.

## Features

- User registration and login
- Session-based authentication
- Account number and balance display
- Money transfers between users
- Transaction history
- Administrative account funding
- PostgreSQL database
- Persistent database storage
- Docker-based deployment

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| PostgreSQL | Database |
| HTML, CSS, JavaScript | Frontend |
| Gunicorn | Production application server |
| Docker | Containerization |
| Docker Compose | Multi-container deployment |
| GitHub Actions | Automated testing and image publishing |
| GHCR | Docker image registry |

## Docker Image

The MiniBank application image is publicly available on GitHub Container Registry.

**Image:**

```text
ghcr.io/rkarthik2301/minibank-web:latest
```

Anyone can pull this image without GitHub authentication.

## Requirements

Before starting, install:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Docker Engine
- Docker Compose
- Git is not required
- `curl` for downloading deployment files
- OpenSSL for generating secure secrets

You do not need to install Python or PostgreSQL separately.

## Getting Started

Follow these steps to run MiniBank on your machine.

### Step 1: Create the deployment directory

```bash
mkdir minibank
cd minibank
```

Create the deployment subdirectory:

```bash
mkdir deployment
```

### Step 2: Download the required deployment files

You do not need to clone the entire repository.

Download only the following four files:

```bash
curl -L https://raw.githubusercontent.com/Rkarthik2301/Minibank-/master/deployment/compose.yaml -o deployment/compose.yaml

curl -L https://raw.githubusercontent.com/Rkarthik2301/Minibank-/master/deployment/init-db.sh -o deployment/init-db.sh

curl -L https://raw.githubusercontent.com/Rkarthik2301/Minibank-/master/deployment/.env.example -o deployment/.env.example

curl -L https://raw.githubusercontent.com/Rkarthik2301/Minibank-/master/schema.sql -o schema.sql
```

Your directory structure should now look like this:

```text
minibank/
│
├── schema.sql
│
└── deployment/
    ├── compose.yaml
    ├── init-db.sh
    └── .env.example
```

These files are sufficient to deploy MiniBank. The application source code is already included in the Docker image.

### Step 3: Configure environment variables

Navigate into the deployment directory:

```bash
cd deployment
```

Create your environment file:

```bash
cp .env.example .env
```

Open it:

```bash
nano .env
```

It contains:

```env
POSTGRES_ADMIN_PASSWORD=change_this_admin_password

MINIBANK_DB_NAME=minibank
MINIBANK_DB_USER=minibank_user
MINIBANK_DB_PASSWORD=change_this_app_password

SECRET_KEY=replace_with_a_long_random_secret
```

Replace the example passwords and secret key with your own secure values.

Generate random secrets using:

```bash
openssl rand -hex 32
```

Generate separate values for all three secrets.

Save the file.

**Important:** Never share or publish your `.env` file. It contains sensitive credentials.

### Step 4: Pull the Docker image

Pull the pre-built MiniBank image:

```bash
docker pull ghcr.io/rkarthik2301/minibank-web:latest
```

No GitHub login is required because the package is public.

### Step 5: Start MiniBank

Make sure you are inside the `deployment` directory.

Run:

```bash
docker compose up -d
```

Docker Compose automatically:

1. Creates the application and PostgreSQL containers.
2. Creates a private network for communication between the containers.
3. Initializes the database and creates the required tables.
4. Creates a persistent volume for database storage.
5. Starts the application.

The database initialization script runs automatically when PostgreSQL initializes a new, empty data volume.

### Step 6: Verify the containers

Check the container status:

```bash
docker compose ps
```

Both `web` and `db` services should be running. Wait for the database health check to pass.

To view application logs:

```bash
docker compose logs web
```

To view database logs:

```bash
docker compose logs db
```

### Step 7: Access MiniBank

Open your browser and visit:

```text
http://localhost:5000
```

Register an account, log in, and start using MiniBank.

### Step 8: Access Prometheus

Open your browser and visit:

```text
http://localhost:9090
```

1. You will be directed to the home page.
2. Check uptime by clicking status -> target health.
3. If the status is "Up" then prometheus is working correctly.
4. You can query Prometheus in the query section using PromQL

eg: ```bash
flask_http_request_total```

### Step 9: Access Grafana

Open your browser and visit:

```text
http://localhost:3000
```

#### Connecting Prometheus and Grafana
1. Open connections -> add a new connection
2. Select Prometheus -> add new data source
3. Enter ```http://prometheus:9090``` as connection url
4. Scroll down and click "save and test"

#### Creating visualizations
1. Select Dashboards in the side bar
2. Click New->New Dashboard
3. Click Add Panel
4. You will be given a prometheus query bar below the panel
5. Enter a query
6. Select a time range 
7. Select the required visualization from the right side
8. Enter the panel name and save

## Creating the First Admin

### Step 1: Register an account

1. Start MiniBank using Docker Compose.
2. Open the MiniBank website.
3. Register an account using your details.
4. Remember the email address used during registration.

### Step 2: Connect to the PostgreSQL container

Open a terminal in the `deployment` directory, where `compose.yml` is located.

Execute:

```bash
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
```

This command:
- `docker compose exec`: executes a command inside an already-running container.
- `db`: specifies the PostgreSQL service defined in `compose.yml`.
- `sh -c`: runs the following command through the container's shell.
- `psql`: starts the PostgreSQL interactive terminal.
- `-U "$POSTGRES_USER"`: connects using the PostgreSQL username configured in the container.
- `-d "$POSTGRES_DB"`: connects to the configured PostgreSQL database.

### Step 3: Promote the account to admin

After connecting to PostgreSQL, execute the following SQL command, replacing the email with the email address used during registration:

```sql
BEGIN;

UPDATE minibank.users
SET role = 'admin'
WHERE email = 'your-email@example.com';

COMMIT;
```

Verify that the account has been promoted:

```sql
SELECT id, email, role
FROM minibank.users
WHERE email = 'your-email@example.com';
```

The role should display `admin`.

Exit the PostgreSQL terminal:

```sql
\q
```

### Step 4: Log in using a REST client

After promoting the account, log in again to establish an authenticated session.

Create a POST request in a REST client such as downloading the VS Code REST Client extension.

Create a file in root directory with ".http" extension then enter the given request inside the file.
eg:```login_request.http```

**Request:**

```http
POST http://localhost:5000/api/login
Content-Type: application/json

{
    "email": "your-email@example.com",
    "password": "your-password"
}
```

A successful login should return a success response and establish an authenticated session.

Keep the session cookie returned by the login response. It is required for the admin funding request.

### Step 5: Fund an account using a REST client

An admin can fund another user's account by sending a POST request to the admin funding endpoint.

Create another http file to send funding and execute the following http request.

**Request:**
 
```http
POST http://localhost:5000/api/admin/fund
Content-Type: application/json
Cookie: session=YOUR_ADMIN_SESSION_COOKIE
```

**Request body:**

```json
{
    "account_number": "1234567890",
    "amount": 5000
}
```

Replace the account number and amount with the actual recipient account number and desired funding amount.

If using the VS Code REST Client extension, its cookie jar can retain cookies received from the login response. If it does not automatically send the session cookie, copy the session cookie from the login response and add it to the funding request.

**Expected result:**

A successful request should return a success response containing the updated account balance.

### Important Notes

- The SQL command must be executed against your own MiniBank database.
- Register the account before executing the SQL command.
- Log in again after changing the role so the application can establish the appropriate authenticated session.
- The admin funding endpoint is different from a normal user-to-user transfer. It adds funds to an account rather than transferring funds from another user's account.
- Keep database credentials, passwords, and admin session cookies private.
- This procedure is intended for creating the first admin in a new MiniBank installation.

## Managing the Application

Execute these commands from the `deployment` directory.

### Stop the containers

```bash
docker compose stop
```

### Start the containers again

```bash
docker compose start
```

### Restart the containers

```bash
docker compose restart
```

### Remove the containers

```bash
docker compose down
```

This removes the containers and network but preserves the database volume and its data.

**Warning:** The following command permanently deletes the database volume and all stored database data:

```bash
docker compose down -v
```

Only use it when you intentionally want to reset the database.

## Updating MiniBank

When a newer application image is published to GHCR, navigate into the deployment directory and run:

```bash
docker compose pull
docker compose up -d
```

Docker downloads the latest image and recreates the application container when needed.

Your PostgreSQL data remains stored in its persistent volume.

## Architecture

```text
                Web Browser
                     |
                     | HTTP :5000
                     |
              MiniBank Web
                Container
                     |
                     | Private Docker Network
                     |
               PostgreSQL
                Container
                     |
                     |
             Persistent Volume
```

- The web container runs the Flask application using Gunicorn.
- The database container runs PostgreSQL.
- Both containers communicate through a private Docker network.
- The database is not directly exposed to the host network.
- A persistent Docker volume stores database data even when containers are removed or restarted.

## CI/CD Pipeline

GitHub Actions automates testing and Docker image publishing.

The workflow:

1. Runs automated tests using pytest.
2. Starts a PostgreSQL service for testing.
3. Builds the Docker image if the tests pass.
4. Publishes the image to GitHub Container Registry.

The published image can then be pulled by anyone using Docker.

## Important Notes

- Each installation has its own PostgreSQL database and persistent volume.
- Database initialization runs only when the database volume is first initialized.
- Each user must configure their own environment variables.
- Do not use real financial information or real money.
- This is an educational project and is not intended for real banking or financial transactions.

## Repository

[MiniBank GitHub Repository](https://github.com/Rkarthik2301/Minibank-)

## Docker Image

[MiniBank on GitHub Container Registry](https://github.com/users/Rkarthik2301/packages/container/package/minibank-web)
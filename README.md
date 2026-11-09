# House Rental System — Docker Assignment 1

A simple full-stack house rental management application built for the Development Operations assignment.

## Features
- View rental properties and their availability.
- Add, edit and delete properties.
- Search by property title or location.
- See total, available and rented property counts.
- Store property records in SQLite using a Docker named volume.

## Technology
- Frontend: HTML, CSS, JavaScript, Nginx
- Backend: Python, Flask, REST API
- Database: SQLite
- Containers: Docker, Docker Compose

## 1. Run locally with Docker Compose

Install and start Docker Desktop, then open a terminal in this project folder:

```bash
docker compose up --build -d
docker compose ps
```

Open **http://localhost:8080** in your browser.

Test the API through the frontend proxy:

```bash
curl http://localhost:8080/api/health
curl http://localhost:8080/api/houses
```

View logs:

```bash
docker compose logs -f
```

Stop the application (keeps database volume):

```bash
docker compose down
```

To delete the containers AND stored database volume:

```bash
docker compose down -v
```

## 2. Build images separately

Replace `YOUR_DOCKERHUB_USERNAME` with your Docker Hub username:

```bash
docker build -t YOUR_DOCKERHUB_USERNAME/house-rental-backend:1.0 ./backend
docker build -t YOUR_DOCKERHUB_USERNAME/house-rental-frontend:1.0 ./frontend
docker images
```

## 3. Push images to Docker Hub

Create two public repositories on https://hub.docker.com:
- `house-rental-backend`
- `house-rental-frontend`

Then sign in and push:

```bash
docker login
docker push YOUR_DOCKERHUB_USERNAME/house-rental-backend:1.0
docker push YOUR_DOCKERHUB_USERNAME/house-rental-frontend:1.0
```

Your repository links will be:
- `https://hub.docker.com/r/YOUR_DOCKERHUB_USERNAME/house-rental-backend`
- `https://hub.docker.com/r/YOUR_DOCKERHUB_USERNAME/house-rental-frontend`

## 4. Pull published images and run them

First edit `compose.hub.yaml` and replace `YOUR_DOCKERHUB_USERNAME` in both image names. Then run:

```bash
docker compose -f compose.hub.yaml pull
docker compose -f compose.hub.yaml up -d
docker compose -f compose.hub.yaml ps
```

Open **http://localhost:8080** and test adding, editing, deleting and searching properties. This verifies the published images can run together.

Stop:

```bash
docker compose -f compose.hub.yaml down
```

## 5. Useful API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check backend health |
| GET | `/api/houses` | List all houses |
| POST | `/api/houses` | Add a house |
| PUT | `/api/houses/{id}` | Update a house |
| DELETE | `/api/houses/{id}` | Delete a house |

Example POST body:

```json
{
  "title": "Two-bedroom house",
  "location": "Kigali, Kicukiro",
  "rent": 350000,
  "bedrooms": 2,
  "status": "Available",
  "description": "Near public transport"
}
```

## 6. Evidence checklist for submission

Capture your own screenshots after running the commands:

1. Application open at `http://localhost:8080`, showing property listings.
2. Add-property form and a newly added property.
3. `docker compose ps` showing both containers running.
4. `docker images` showing both built images.
5. Docker Hub page for the backend repository with the `1.0` tag.
6. Docker Hub page for the frontend repository with the `1.0` tag.
7. Successful `docker compose -f compose.hub.yaml pull` output.
8. Application working after pulling and starting the published images.

Submit this source-code folder, both Dockerfiles, the commands (this README), the two Docker Hub repository URLs, and screenshots. Do not claim that images have been pushed until you have completed the push commands.

## Architecture

Browser → Frontend Nginx container (port 8080 on host) → `/api` reverse proxy → Backend Flask container (port 5000) → SQLite database in named Docker volume.

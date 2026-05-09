# ASAP Parking Lot System

Airport Smart Parking (ASAP) automatically assigns the **closest available parking spot** to a traveller based on their airline and preferred floor. Check-in kiosks submit a request; the system returns the best spot in real time.

## Demo

![ASAP Parking demo](assets/demo.gif)

## How it works

1. Each airline maps to a **gate** (A, B, C, or D) at one edge of the parking grid.
2. When a traveller checks in, the system filters available spots by floor and computes the **Euclidean distance** from each spot to the airline's gate.
3. The closest spot is claimed atomically using MongoDB's `findOneAndUpdate` — preventing two concurrent kiosks from being assigned the same spot.
4. If two kiosks race for the same spot, the loser retries with the next-closest available spot.

## Architecture

This project uses two complementary architectural styles.

### Client-Server

The frontend and backend are separated into distinct tiers that communicate over HTTP:

- **Clients** — two React/Vite frontends (Driver UI on port 5174, Map UI on port 5173) send requests to the API and render responses. They hold no business logic.
- **Server** — the FastAPI backend on port 8000 owns all business logic, data access, and the parking assignment algorithm. It connects to MongoDB as its data store.

**Benefits:**
- Each tier can be developed, deployed, and scaled independently.
- The backend API is reusable — any future client (mobile app, admin dashboard) can consume the same endpoints without changes to the server.
- Clear separation of concerns makes the codebase easier to maintain and test.

### Monolithic Backend

All backend concerns — routing, business logic, database access, and the assignment engine — live in a single deployable unit (one FastAPI app, one Docker container).

**Benefits:**
- Simple to run locally and in Docker with a single `docker compose up --build`.
- No inter-service network overhead or distributed system complexity for a project of this scale.
- Easier to debug: a single process, a single log stream, straightforward tracing from HTTP request to database write.

## Tech stack

| Layer | Technology |
|-------|------------|
| Backend API | FastAPI (Python) |
| Database | MongoDB Atlas (cloud) |
| Async DB driver | Motor |
| Driver UI | React + Vite (port 5174) |
| Map UI | React + Vite (port 5173) |

## Project structure

```
ASAP_ParkingLotSystem/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app and all API routes
│   │   └── db.py                      # MongoDB Motor client singleton + serialize_doc
│   ├── class/
│   │   ├── parking_lot.py             # ParkingLot model
│   │   ├── air_line.py                # Airline model
│   │   └── gate.py                    # Gate model
│   ├── controller/
│   │   ├── parking_controller.py      # CRUD + parking lot generation
│   │   ├── airline_controller.py      # Airline management
│   │   └── gate_controller.py         # Gate management
│   ├── parking_lot.py                 # Proxy module for ParkingLot
│   ├── gate.py                        # Proxy module for Gate
│   ├── parking_spot_assign_engine.py  # Core assignment + concurrency logic
│   ├── tests/                         # pytest test suite
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── driverUI/                      # Traveller-facing kiosk UI
│   └── mapUI/                         # Parking map display UI
├── docker-compose.yml
└── CLAUDE.md
```

## Airline → Gate mapping

| Airline | Gate |
|---------|------|
| Korean Air | A |
| United | A |
| Air Canada | B |
| Lufthansa | B |
| Delta | C |
| JAL | C |
| Canadian North | D |
| Alaska Airlines | D |

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check |
| POST | `/generate_parking_lots` | Seed parking lots (body: `rows`, `columns`, `floors`, `replace_existing`) |
| GET | `/get_all_parking_lots_db` | Fetch all parking lots |
| PATCH | `/parking_lots/{lot_id}/{is_available}/availability` | Update a spot's availability |
| POST | `/update_all_parking_lots_availability` | Set availability for all spots |
| DELETE | `/remove_all_parking_lots` | Clear all parking lots |
| POST | `/assign_parking_spot` | Assign closest spot by airline + floor |
| GET | `/last_assigned` | Fetch the most recently assigned spot |
| POST | `/generate_airlines` | Seed default airlines |
| GET | `/get_all_airlines_db` | Fetch all airlines |
| DELETE | `/remove_all_airlines` | Clear all airlines |
| POST | `/generate_gates` | Seed default gates |
| GET | `/get_all_gates_db` | Fetch all gates |

## Running the project

### Docker (recommended)

```bash
docker compose up --build
```

This starts:
- `parking-backend` on port **8000**
- `mapUI` on port **5173**
- `driverUI` on port **5174**
- `parking-mongo` (local MongoDB) on port **27017**

### Local (backend only)

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Environment variables

Create `backend/.env`:

```
MONGODB_URI=mongodb+srv://<user>:<password>@<cluster>.mongodb.net/
DB_NAME=parkingLotDB
COLLECTION_NAME=parkingLotCollection
AIRLINE_COLLECTION_NAME=airlines
GATE_COLLECTION_NAME=gates
```

For a local MongoDB container, use `MONGODB_URI=mongodb://localhost:27017`.

## Running tests

```bash
cd backend
python -m pytest tests/ -v
```

## Initial data setup

After the server is running, seed the database via the API:

```bash
curl -X POST http://localhost:8000/generate_gates
curl -X POST http://localhost:8000/generate_airlines
curl -X POST http://localhost:8000/generate_parking_lots
```

## AI assistance

[Claude AI](https://claude.ai) (Anthropic) was used during development to assist with:

- **Test suite** — generating pytest tests for the parking controller, assignment engine, tie-breaking logic, and concurrency/race condition handling.
- **Backend refactoring** — identifying and removing code smells (duplicated `_serialize_doc`, repeated collection-access boilerplate, duplicated lookup logic in the assignment engine, unused methods) and reducing structural and reading complexity.
- **Frontend refactoring** — identifying and removing code smells across `driverUI` and `mapUI`: extracted a reusable `PageBackground` component to eliminate duplicated background-image markup across `Begin`, `FlightType`, `NoResult`, and `Result`; extracted a reusable `AirlineIcon` component to replace eight repeated icon+label blocks in `mapUI/App.jsx`; extracted named handler functions (`handleFloorSelect`, `handleSubmit`, `floorButtonClass`) out of inline JSX; renamed the `onTouch` prop to `onSelect` for clarity; removed `console.log` debug statements and dead commented-out code; and sorted parking lots by `lot_id` for consistent rendering.
- **Parking lot assignment algorithm** — designing the Euclidean distance-based spot selection, the airline → gate → floor → closest spot pipeline, and the atomic `findOneAndUpdate` retry strategy for concurrent kiosk requests.
- **CI/CD pipeline** — generating the `Jenkinsfile` and `pytest.ini` for a Jenkins Multibranch Pipeline: parallel Docker image builds for the backend and both frontends, a pytest stage using a containerised Python agent, an integration smoke-test with `docker compose` (guarded to `main`/`asap_dev`), and image push + deploy stages for the `main` branch.

## Git workflow

- `main` — stable, production-ready
- `asap_dev` — integration branch
- Feature branches: `tayJ_<feature>`, `shayan_<feature>`, etc.
- Always rebase onto `asap_dev` before opening a PR

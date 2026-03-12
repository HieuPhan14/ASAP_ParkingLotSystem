# ASAP Parking Lot System — Technical Design

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Design Patterns](#design-patterns)
4. [Domain Model](#domain-model)
5. [Parking Spot Assignment Algorithm](#parking-spot-assignment-algorithm)
6. [Complexity Analysis](#complexity-analysis)
7. [Scalability Considerations](#scalability-considerations)

---

## System Overview

ASAP (Airport Smart Parking) is a backend system for Vancouver International Airport (YVR) that automatically assigns the **closest available parking spot** to a traveller based on their airline and preferred floor level. The frontend (kiosk) sends an airline name and floor level; the backend returns the optimal parking spot ID and location.

**Real-world scale reference (YVR):**
- ~57 airlines operating
- ~2,200 stalls in the Terminal Parkade
- ~2,000+ stalls in Value Long Term (Templeton)

---

## Architecture

### Style: Monolithic + Layered (MVC-like)

The system uses a **monolithic architecture** with a **layered internal structure**. All components run in a single deployable unit (one FastAPI process + one MongoDB instance).

```
┌─────────────────────────────────────────────────┐
│                  Frontend (React)               │  ← View
│         Kiosk UI / Map UI / Driver UI           │
└────────────────────┬────────────────────────────┘
                     │ HTTP (REST)
┌────────────────────▼────────────────────────────┐
│              FastAPI Routes (main.py)           │  ← Controller
│   /assign_parking_spot, /generate_gates, etc.   │
└────────────────────┬────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────┐
│         ParkingSpotAssignEngine                 │  ← Service / Domain Logic
│   Orchestrates airline → gate → lot resolution  │
└──────┬─────────────┬──────────────┬─────────────┘
       │             │              │
┌──────▼──────┐ ┌────▼──────┐ ┌────▼────────────┐
│  Parking    │ │  Airline  │ │  Gate           │  ← Repository-like
│ Controller  │ │Controller │ │  Controller     │
└──────┬──────┘ └────┬──────┘ └────┬────────────┘
       │             │              │
┌──────▼─────────────▼──────────────▼────────────┐
│                  MongoDB                        │  ← Data / Model
│  parkingLotCollection | airlines | gates        │
└─────────────────────────────────────────────────┘
```

### Why Monolithic?

| Consideration | Decision |
|---|---|
| Team size | Small team — monolith reduces operational overhead |
| Scale | ~2,200 lots, ~57 airlines — well within single-process capacity |
| Deployment | Single Docker container — simpler CI/CD |
| Tight coupling | `ParkingSpotAssignEngine` tightly uses all three controllers by design |

A **microservices** split (e.g. separate parking-service, airline-service, gate-service) would introduce network latency and distributed transaction complexity for no benefit at this scale.

### Deployment

```
docker-compose
├── backend   (FastAPI + uvicorn, port 8000)
└── mongo     (MongoDB 7, port 27017)
```

---

## Design Patterns

### 1. Repository Pattern (Controllers)

`ParkingController`, `AirlineController`, and `GateController` act as repositories — they abstract all MongoDB read/write operations. The `ParkingSpotAssignEngine` never touches the database directly.

```
Engine → Controller → MongoDB
         (repository)
```

### 2. Service Layer (ParkingSpotAssignEngine)

The engine is a **service layer** that encapsulates the core business rule: *find the closest available parking spot for a given airline and floor*. Routes in `main.py` delegate to it without containing any domain logic.

### 3. Proxy Module Pattern

Because Python does not allow importing from a directory named `class/`, proxy modules (`parking_lot.py`, `gate.py`) re-export classes from `class/` using `importlib`. This keeps imports clean across all files:

```python
# backend/gate.py  (proxy)
import importlib
_gate = importlib.import_module("class.gate")
Gate = _gate.Gate
```

### 4. Layered Configuration via Environment Variables

Database name and collection names are read from `.env` at startup and passed explicitly through every controller method. No global state — each request constructs its own controller instances.

---

## Domain Model

### Entities

```
Gate
├── gate_id: str        # "A", "B", "C"
├── level: int          # floor level the gate is on
├── x: float            # x coordinate
└── y: float            # y coordinate

Airline
├── name: str           # "Korean Air", "Delta", etc.
└── gate_id: str        # foreign key → Gate

ParkingLot
├── lot_id: int         # auto-generated from floor+x+y
├── parking_floor_level: int
├── location: (x, y)
└── is_available: bool
```

### Relationships

```
ParkingLot ──── (Euclidean distance) ──── Gate ──── Airline
```

- A **Gate** is the physical connecting point (walkway entrance) between the parking structure and the terminal.
- An **Airline** belongs to exactly one Gate.
- A **ParkingLot** has no direct relationship to a gate or airline — the distance is computed at assignment time.

### MongoDB Document Schemas

**parkingLotCollection**
```json
{
  "lot_id": 21010,
  "parking_floor_level": 2,
  "location": { "x": 1, "y": 0 },
  "is_available": true
}
```

**airlines**
```json
{
  "name": "Korean Air",
  "gate_id": "A"
}
```

**gates**
```json
{
  "gate_id": "A",
  "level": 3,
  "location": { "x": 2, "y": 8 }
}
```

---

## Parking Spot Assignment Algorithm

### Inputs
- `airline_name: str` — name of the airline (e.g. `"Korean Air"`)
- `floor_level: int` — floor the traveller wants to park on

### Steps

```
1. Load airlines, gates, parking lots from DB into memory

2. airline = find airline by name               → O(A)
3. gate    = find gate by airline.gate_id        → O(G)

4. available_lots = filter lots where:
     lot.is_available == True
     AND lot.parking_floor_level == floor_level  → O(N)

5. closest = min(available_lots,
     key = euclidean_distance(lot, gate))        → O(N)

6. Mark closest lot as unavailable in DB         → O(log N)

7. Return closest lot
```

### Distance Formula

Euclidean distance between a parking lot and its target gate:

```
distance = √( (lot.x - gate.x)² + (lot.y - gate.y)² )
```

No precomputation is stored per lot. Distance is computed on demand — it is O(1) per lot and trivially fast.

### Why Not Precompute Distances?

An earlier design considered storing `{ gateA: 2.5, gateB: 4.1, ... }` on every parking lot document. This was rejected because:

- Euclidean distance is O(1) to compute — precomputing saves nothing measurable
- With N lots and G gates, precomputation stores N×G values (e.g. 2,200 × 3 = 6,600 floats)
- Any gate coordinate change requires a full batch update of all lot documents
- Runtime computation over ~500 filtered lots takes microseconds

### Why Not Zone-Based Pre-filtering?

An earlier design mapped each airline to a zone (A/B/C) and filtered lots by zone before sorting by distance. This was also rejected:

- It introduces an artificial layer (zone) that doesn't map to a physical concept
- It couples parking lot generation to airline configuration
- The gate model is cleaner: the gate *is* the physical zone anchor, with exact coordinates

---

## Complexity Analysis

### Per-Request Assignment

| Step | Operation | Time Complexity | Notes |
|------|-----------|----------------|-------|
| Load airlines from DB | `find({})` | O(A) | A = number of airlines (~57 at YVR) |
| Load gates from DB | `find({})` | O(G) | G = number of gates (~3–10) |
| Load parking lots from DB | `find({})` | O(N) | N = total lots (~2,200) |
| Find airline by name | Linear scan of list | O(A) | Can be O(1) with a dict |
| Find gate by id | Linear scan of list | O(G) | Can be O(1) with a dict |
| Filter lots by floor | List comprehension | O(N) | |
| Find minimum distance | `min()` over filtered list | O(N) | ~500–1,100 lots per floor |
| Update lot in DB | `update_one` | O(log N) | Indexed on `lot_id` |
| **Total** | | **O(N)** | Dominated by loading + filtering lots |

### Space Complexity

| Data | Space | Notes |
|------|-------|-------|
| Airlines in memory | O(A) | ~57 objects |
| Gates in memory | O(G) | ~3–10 objects |
| Parking lots in memory | O(N) | ~2,200 objects per request |
| **Total** | **O(N)** | |

### Current Bottleneck

Loading all N parking lots from MongoDB into Python memory on every request is O(N) in both time and space. At 2,200 lots this is fast (~few ms), but it does not scale to 100,000+ lots.

---

## Scalability Considerations

### Current Approach (suitable up to ~5,000 lots)

- Load all lots into memory, filter and sort in Python
- Simple, no index required beyond basic `lot_id`

### Upgrade Path: MongoDB Geospatial Index (suitable for 5,000–1,000,000 lots)

Add a `2d` index on `location` when seeding, then let MongoDB do the spatial search natively:

```python
# When seeding lots:
await collection.create_index([("location", "2d")])

# At assignment time (single DB query, no in-memory sort):
await collection.find_one({
    "is_available": True,
    "parking_floor_level": floor_level,
    "location": { "$near": [gate.x, gate.y] }
})
```

This reduces the assignment to **O(log N)** at the DB level, eliminates loading all lots into memory, and scales to millions of documents.

| Approach | Time | Space | Suitable for |
|---|---|---|---|
| In-memory scan (current) | O(N) | O(N) | Up to ~5,000 lots |
| MongoDB `$near` + 2d index | O(log N) | O(1) | 5,000–1,000,000+ lots |

### Concurrency / Race Conditions

At high concurrency (many travellers assigning simultaneously), two requests could receive the same "closest available" lot before either marks it occupied. Mitigations:

1. **MongoDB transactions** — find + update atomically within a session
2. **Optimistic locking** — add a `version` field; fail and retry if version changed since read
3. **Redis distributed lock** — lock per floor during assignment

At YVR scale (bursts of arriving flights), this is a real concern worth addressing before production.

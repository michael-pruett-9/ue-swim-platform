# UE Swimming & Diving Scheduling and Performance Platform

A two-semester senior Computer Science project for the University of Evansville Swimming & Diving team. The November 2026 local prototype combines practice scheduling, fictional multi-season swimming analytics, and database-backed roster management in Coach and Swimmer experiences. SQLite now provides persistent swimmer identity and Active/Historical roster status, while several remaining prototype datasets continue to use local fictional frontend data.

## Prototype Screenshots

### Dynamic Practice-Time Recommendations

![Coach scheduling recommendations](docs/screenshots/Coach_Scheduling_Recommendations.png)

The Coach defines scheduling constraints and receives ranked practice-window recommendations.

### Multi-Season Performance Analytics

![Performance season comparison](docs/screenshots/Performance_Season_Comparison.png)

Coaches can compare a swimmer's performance across fictional seasons using a shared time scale.

## Project Goal / Problem

Class schedules, team schedules, and meet results are spread across multiple systems. Without one protected athletics practice period, coaches manually compare swimmers' class schedules to find practice times. This project brings scheduling and performance information together to help coaches identify lower-conflict practice windows and explore swimmer progression.

## Current Prototype Features

- React/Vite frontend connected to Python/FastAPI through the development proxy.
- Coach/Swimmer prototype roles and fictional swimmer identity selection.
- Twenty fictional swimmers with Monday-Friday classes; scheduling supports Monday-Sunday.
- Single-practice conflict checking and dynamic practice-time recommendations.
- Required transition times of 0, 5, 10, 15, or 30 minutes before and after practice. An exactly sufficient gap is allowed.
- Weekly calendars, individual roster schedule viewing, and responsive purple-and-neutral styling.
- Fictional 2025-26 and 2026-27 performance seasons with varied individual SCY specialties, career personal bests, latest times, and improvement information.
- Interactive SVG progression graphs, season comparison, and independently filtered Results History.
- SQLite schema, initialization, fictional seeding, read helpers, and database tests.
- Database-backed swimmer identities and Active/Historical roster status exposed through FastAPI.
- Coach Roster filters for Active, Historical, and All swimmers, with persistent Archive and Restore actions.
- Current conflict detection and practice-time recommendations include only database-backed Active swimmers while preserving Historical swimmer records.

## Coach Prototype

Coach navigation contains Dashboard, Scheduling, Calendar, Performance, and Roster.

Scheduling retains **Check a Practice Time** and **Find Best Practice Times**. For recommendations, the Coach chooses weekday, earliest start, latest end, duration, and transition time. Supported durations are 30, 45, 60, 75, 90, 105, and 120 minutes. Python generates candidate starts every 15 minutes within the bounds and ranks candidates by conflicting-swimmer count, preserving chronological order for ties. Current scheduling calculations use database-backed roster status: only Active swimmers participate in conflict detection and practice-time recommendations. Historical swimmers remain preserved for appropriate roster and history views.

The interface initially displays the five best recommendations, labels the first **Best Option**, reports the total valid-window count, lists conflicts and swimmer names, and offers **Show All Options** / **Show Top 5**. User-facing scheduling times use AM/PM; API values remain 24-hour HH:MM.

Calendar shows mock team events with an optional swimmer class overlay. Roster loads swimmer identities and Active/Historical status from SQLite through FastAPI while class schedule details still come from the existing fictional schedule dataset. Coaches can filter the roster by Active, Historical, or All swimmers and can archive or restore swimmers without deleting their existing records. Performance allows browsing all fictional swimmers and their tracked events:

- Single-season progression defaults to the most recent season, with an All seasons option.
- Mouse, keyboard, and touch point interactions expose meet/date, time, career PB status, previous-result change, and distance from PB where applicable.
- Compare seasons aligns Meet 1, Meet 2, and Meet 3 on one time scale, using distinct lines/markers and a legend. Summaries show each season's best/latest result and the season-best difference. Changes are calculated within each season.
- Results History filters independently by event, season, and newest/oldest order. Its selected-results summary includes count and latest result. Best and Improvement require a specific event; All events displays "Select an event" for both.

Career cards remain all-history. Lower swimming times are better; long events retain minutes:seconds.hundredths formatting. Textual graph fallbacks remain available.

## Swimmer Prototype

Select one fictional swimmer on the landing screen, then enter Dashboard, Calendar, or Performance. These views show that swimmer's summaries, classes alongside team events, and performance analytics, including season comparison and history filtering. No swimmer selector appears inside Swimmer mode; changing identity requires Switch Role. This restriction is a UI demonstration, not authentication or authorization.

## Technology

- Frontend: React, Vite, JavaScript, plain CSS, SVG charts, and React state navigation; no routing or charting library.
- Backend: Python, FastAPI, Uvicorn, venv, and pip.
- Database foundation: SQLite through Python's built-in sqlite3, with no ORM.
- Runtime data: hybrid prototype architecture. SQLite is the runtime source of truth for swimmer identity and Active/Historical status, while class schedules, performance displays, calendar data, and several other prototype datasets still use local fictional JavaScript data.
- Validation: Python unittest, frontend production build, and a Node performance-data validation script.
- Development connection: Vite proxies /api from port 5173 to FastAPI on port 8000.

Current endpoints:

- GET /api/health
- POST /api/conflicts
- POST /api/rank-practice-windows (retained API for supplied candidates)
- POST /api/recommend-practice-windows (dynamic recommendations used by Coach Scheduling)
- GET /api/swimmers
- PATCH /api/swimmers/{swimmer_id}/status

Automatic API documentation routes are disabled.

## Repository Structure

```text
ue-swim-platform/
|-- frontend/
|   |-- src/components/     # Roles, calendar, performance graphs/history, controls
|   |-- src/data/           # Fictional schedules, team events, performance
|   |-- src/utils/          # Shared performance helpers
|   |-- src/App.jsx
|   |-- src/style.css
|   |-- scripts/validate-performance.mjs
|   |-- package.json
|   `-- vite.config.js
|-- backend/
|   |-- main.py
|   |-- conflict_detection.py
|   |-- practice_ranking.py
|   |-- database.py
|   |-- schema.sql
|   |-- seed_database.py
|   |-- seed_data.json
|   |-- export_seed.mjs
|   |-- DATABASE.md
|   |-- data/               # Generated, ignored local SQLite database
|   |-- test_*.py
|   `-- requirements.txt
|-- docs/
|   |-- architecture/
|   |-- requirements/
|   |-- proposal/
|   |-- preliminary design/
|   |-- responsible_computing/
|   |-- methods/
|   |-- testing/
|   |-- progress/
|   `-- screenshots/
|-- PROJECT_CONTEXT.md
`-- README.md
```

## Running the Project Locally

Use Windows PowerShell terminals in VS Code. Prerequisites: an existing Python 3.10+ installation and Node.js 22.12+ with npm, as documented in the component setup instructions.

### Backend: first-time setup

From the repository root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

If Python is available through the Windows launcher, use `py -m venv .venv` instead of `python -m venv .venv`. If the project environment is already set up, skip environment creation and dependency installation. Directly invoking its Python avoids activation or execution-policy changes.

For subsequent starts, from the repository root:

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend: separate terminal

From the repository root:

```powershell
cd frontend
npm ci
npm run dev
```

After dependencies are installed, subsequent starts require only `npm run dev` from `frontend`. Open http://127.0.0.1:5173 and choose a prototype role. Keep both terminals running; stop each server with Ctrl+C. Vite requires port 5173 to be available.

Verify backend connectivity from another terminal:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
```

It returns a status of `ok`. The Coach view also displays backend connection status. To check the frontend production build, run `npm run build` from `frontend`. This generates ignored `dist/` files; it does not deploy the application. The `/api` proxy is a development configuration.

### Local database setup

The current prototype uses SQLite at runtime for swimmer identity and Active/Historical roster status. If the local database has not already been initialized and seeded, run the following commands from the repository root:

```powershell
.\backend\.venv\Scripts\python.exe -B backend/database.py
.\backend\.venv\Scripts\python.exe -B backend/seed_database.py
.\backend\.venv\Scripts\python.exe -B backend/database.py --inspect
```

The generated backend/data/prototype.sqlite3 file is ignored by Git. The schema covers swimmers, seasons, class entries, meets, events, results, and team events. Multiple results may share a swimmer/event/meet; each result has its own unique ID. Swimmer status supports Active/Historical behavior at runtime. Coach Roster can archive or restore swimmers, these changes persist in SQLite, and only Active swimmers participate in current scheduling calculations. See [database documentation](backend/DATABASE.md) for seed sources, repeat-run behavior, read helpers, and limitations.

## Running Backend Tests

From the repository root, after backend dependencies are installed:

```powershell
.\backend\.venv\Scripts\python.exe -B -m unittest discover -s backend -p "test_*.py" -v
```

Tests cover conflicts, transitions, weekdays, ranking, dynamic recommendations, API behavior, and the database foundation. Database tests use temporary files. No running server is required.

From frontend, run npm run build for production-build verification. From the repository root, validate fictional performance data and history summaries with:

```powershell
node frontend/scripts/validate-performance.mjs
```

There is no separate frontend lint command or automated browser-interaction suite.

## Responsible Computing / Prototype Data

All swimmer identities, class schedules, team events, meets, and performance values are fictional. No real private student-athlete information is used. Protecting athlete schedules, performance data, and eventual role permissions remains a design priority.

The role selector is not authentication. Mock datasets are bundled with the frontend; no private-data protection or production security is claimed. No external integration is required to run the prototype.

## Current Status

Working local prototype, **November 2026**. First-semester Phase I development is intentionally paused after Step 10D-1.

Completed work includes dynamic scheduling recommendations; Coach and Swimmer views; weekly calendars; multi-season fictional performance histories; interactive progression graphs; season comparison; Results History filtering; a seeded/tested SQLite relational foundation; database-backed swimmer identities and roster status; Active/Historical roster filtering; persistent Coach archive/restore controls; and scheduling calculations that automatically exclude Historical swimmers.

The application currently uses a hybrid data architecture. SQLite is the runtime source of truth for swimmer identity and Active/Historical status. Class schedule details, performance displays, calendar team events, and several other prototype datasets still use existing fictional frontend data even though equivalent relational records have been seeded into SQLite.

Real authentication/authorization, real private athlete data, SwimCloud integration, meet-result uploads/imports, adding/editing swimmers, goal tracking, practice logging, and production deployment/application packaging are not implemented.

Scheduling examines current Active swimmers' submitted class schedules; calendar team events are not automatically included. Overnight intervals and cross-day transitions are unsupported. The calendar is an undated fictional week. Season comparisons align meet order rather than equivalent meet conditions. The database schema supports multiple swims per event/meet but does not yet implement round/heat workflows.

## Future Work

First-semester implementation ends at the current Phase I checkpoint. Planned next-semester development is:

1. Step 10D-2 - Add new swimmers through Coach roster management.
2. Step 10D-3 - Edit swimmer information and continue roster-management tools.
3. Continue migrating remaining runtime mock datasets to database-backed reads where appropriate.
4. Step 10B - Meet-results import workflow.
5. Step 11 - Athlete/team goals and optional practice logging/progression.
6. Step 12 - Authentication, real permissions, deployment, and application packaging.
7. Step 13 - Expanded client feedback and usability testing.

Roster development should continue preserving historical athlete information rather than permanently deleting useful records. Active swimmers represent the current team and participate in current scheduling calculations, while Historical swimmers remain available for appropriate roster, performance, and records use.

A future Coach import workflow may allow an appropriate meet-results file to be uploaded, parsed for supported swimmer/event/result/meet information, previewed, checked for unmatched records or duplicates, and explicitly confirmed before storage. SwimCloud or another external service should not be required for the application to function.

Additional database migration, automated testing, client feedback, and UI refinement will continue incrementally rather than through a large application rewrite.

## Documentation

- [Project context and development guardrails](PROJECT_CONTEXT.md)
- [Frontend setup notes](frontend/README.md)
- [Backend setup notes](backend/README.md)
- [System architecture image](docs/architecture/Senior%20Project%20System%20Architecture.png)
- [Requirements document](docs/requirements/Requirments%20Document%20-%20Michael%20Pruett-%20CS%20-%20495.pdf)
- [Revised project proposal](docs/proposal/Michael%20Pruett-%20CS-495%20-%20Revised%20Proposal.pdf)
- [Preliminary design](docs/preliminary%20design/CS-495-Preliminary%20Design-Michael-Pruett.pdf)
- [Progress pitch 1](docs/progress/Michael-Pruett-Senior-Project-Progress-Pitch-%231.pptx)
- [Existing Coach dashboard image](docs/screenshots/Coach_Dashboard.png)

- [Database foundation and commands](backend/DATABASE.md)
- [Ethics / Responsible Computing](docs/responsible_computing/CS-495-Ethics%20and%20Responsible%20Computing-Michael%20Pruett.pdf)
- [Methods draft](docs/methods/Methods%20Draft%20-%20Michael%20Pruett-%20CS-495.pdf)
- [Testing plan](docs/testing/Testing%20Plan%20-%20CS-%20495%20-%20Michael%20Pruett.pdf)
- [Working Prototype v1 report](docs/progress/Working%20Prototype%20v1%20-%20CS-495-Michael%20Pruett.pdf)
- [Progress pitch 2](docs/progress/Michael-Pruett-Senior-Project-Progress-Pitch-2.pptx)
- [October 21 progress presentation](docs/progress/Progress%20Presentation-10-21-2026-Michael%20Pruett.pptx)



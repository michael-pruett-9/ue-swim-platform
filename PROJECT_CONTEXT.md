# Project Context

## Project
UE Swimming & Diving Scheduling and Performance Platform

## Purpose
This is a two-semester senior Computer Science project for the
University of Evansville Swimming & Diving team.

The platform is intended to combine scheduling and swimming
performance information that is currently spread across multiple
systems.

## Client and Users
Primary client:
- University of Evansville Swimming & Diving coaching staff
- Head coach is the main client

Users:
- Coaches
- Swimmers

The head coach has reviewed both the project direction and current working prototype and responded positively to the implemented scheduling and performance features. Additional client feedback emphasized interest in expanded performance progression analytics, including year-to-year comparisons, as well as future athlete goal tracking and optional practice-time/result logging.

## Main Problem
UE Swimming & Diving currently handles class schedules, team
schedules, meet results, and other team information across multiple
systems.

Because UE does not have one protected athletics practice period,
coaches manually compare swimmers' class schedules when determining
practice times.

## Planned Overall Feature Scope

1. Unified scheduling and calendar
2. Scheduling conflict detection and coach availability/recommendation tools
3. Swimming performance tracking and analytics, including multi-season progression and year-to-year comparison
4. Athlete and team goal tracking
5. Optional practice logging and practice-performance progression

## MVP Priority

The initial prototype priorities were (now implemented with fictional data):

1. displaying sample swimmer schedules
2. detecting schedule conflicts
3. identifying/ranking low-conflict practice windows

Do NOT attempt to build all features immediately.

## Planned Technology

Frontend:
- React

Backend:
- Python

Database:
- Relational database
- SQLite foundation implemented for local development using built-in sqlite3
- Runtime migration from frontend mock datasets remains future work

Potential external data:
- SwimCloud
- ARMS
- CSV/file imports

External integrations must NOT be required for the application
to function.

## Responsible Computing

Important concerns:
- privacy of athlete schedules
- security
- coach vs swimmer permissions
- appropriate handling of performance data

Do not use real private student-athlete data during early development.
Use mock/sample data.

## Current Development Philosophy

This semester:
- functionality first
- core architecture
- working prototype
- sample data
- conflict detection workflow

Later:
- UI polish
- additional features
- real data if appropriate/allowed
- external integrations if feasible
- deployment/testing
## Current Project State - November 2026

A working local Prototype v1 is implemented. React/Vite communicates with
Python/FastAPI through the Vite development proxy, and SQLite now provides the
relational persistence foundation for the project.

Current endpoints include:
- GET /api/health
- GET /api/swimmers
- PATCH /api/swimmers/{swimmer_id}/status
- POST /api/conflicts
- POST /api/rank-practice-windows
- POST /api/recommend-practice-windows

The prototype includes Coach and Swimmer views, 20 fictional swimmers,
Monday-Sunday scheduling, transition-aware conflict checking, dynamically
generated practice-time recommendations, weekly calendar views, roster
management, interactive multi-season performance graphs, season comparison,
and Results History filtering.

SQLite stores seeded relational data for swimmers, seasons, class schedule
entries, meets, events, results, and team events. The running application now
uses the database directly for swimmer identity and active/historical roster
status. Coach Roster loads swimmer identities and statuses through the FastAPI
backend, and Coach users can archive active swimmers or restore historical
swimmers. These status changes persist in SQLite.

Database-backed swimmer status is also integrated into current scheduling.
Only swimmers whose database status is Active participate in conflict detection
and practice-time recommendation calculations. Historical swimmers remain
preserved and may still be viewed where appropriate, but they are excluded
from current team scheduling. The backend independently enforces this rule
rather than relying only on frontend filtering.

The application has not yet migrated every dataset to database-backed runtime
reads. Class schedule details, performance displays, calendar team events, and
other prototype data still use the existing frontend mock datasets even though
equivalent relational data has been seeded into SQLite. These migrations are
planned for later development and should continue incrementally.

No authentication/authorization, meet-result upload/import, athlete/team goals,
practice logging, SwimCloud integration, real private athlete data, or
production packaging is implemented. The Coach/Swimmer role selector remains a
local prototype demonstration rather than a security boundary.

See README.md and backend/DATABASE.md for startup, validation, and database
commands.

## Development Guardrails

When assisting with this project:

- Read this file before making significant changes.
- Do not attempt to build the full application at once.
- Prefer small, understandable, testable changes.
- Preserve existing working features and API behavior unless explicitly asked to change them.
- Run relevant backend tests and frontend build/checks after code changes; report results and limitations.
- Explain important files and implementation decisions.
- Do not add unnecessary libraries or dependencies.
- Do not use real student-athlete data during prototype development.
- Use sample/mock data until explicitly told otherwise.
- Do not implement external integrations unless explicitly requested.
- Do not implement authentication or complex permissions yet unless explicitly requested.
- Preserve the existing repository structure unless there is a strong reason to change it.
- Prioritize functionality and clarity over visual polish during the first semester.


## Working Prototype v1 - November 2026

Implemented functionality:

- React/Vite frontend and Python/FastAPI backend with a working /api connection.
- Coach and Swimmer prototype roles, Switch Role, and fictional swimmer identity
  selection on the landing screen. Navigation uses React state, not routing.
- Exactly 20 fictional swimmers with Monday-Friday class schedules.
- Monday-Sunday scheduling support, single-practice conflict detection, and
  configurable transition time (UI options: 0, 5, 10, 15, 30 minutes).
- Required gaps apply before and after practice on the selected day. Exact gaps
  are allowed; zero transition retains the original overlap rules.
- Dynamic practice-time recommendation generation. The Coach selects a weekday,
  earliest allowable start, latest allowable end, practice duration, and required
  transition time. The backend generates every valid candidate start time in
  15-minute increments and ranks the resulting practice windows by conflicting-
  swimmer count.
- Supported practice durations are 30, 45, 60, 75, 90, 105, and 120 minutes.
  Recommendation ties preserve chronological order and reuse the existing
  conflict-detection logic rather than duplicating scheduling calculations.
- Coach Scheduling emphasizes the five best recommendations by default, identifies
  the first result as the Best Option, reports the total number of generated
  windows, lists conflicting swimmers, and allows the Coach to expand the table
  to view all recommendations.
- Coach Dashboard, Scheduling, Calendar, Performance, and Roster sections.
- Coach Roster loads swimmer identities and Active/Historical status from SQLite
  through the FastAPI backend while class schedule details continue using the
  existing mock schedule dataset.
- Coach Roster can filter swimmers by Active, Historical, or All status.
- Coaches can archive an Active swimmer or restore a Historical swimmer after a
  confirmation step. Status changes persist in SQLite and preserve the swimmer's
  existing records rather than deleting them.
- Only database-backed Active swimmers participate in current conflict detection
  and practice-time recommendation calculations. Historical swimmers remain
  available for appropriate roster/history views.
- Weekly Coach calendar with fictional practices, a meet, team travel, and an
  optional selected-swimmer class overlay from the existing schedule dataset.
- Swimmer Dashboard, Calendar, and Performance restricted in the UI to the
  fictional identity selected before entering Swimmer mode.
- Fictional SCY specialties spanning freestyle, backstroke, breaststroke,
  butterfly, and IM. Each swimmer has 3-5 tracked events with three chronological
  fictional meet results per event per season (2025-26 and 2026-27), stored as numeric seconds.
- Personal best, most recent time, improvement in seconds/percentage, and chronological results history; lower swimming times are better.
- Responsive swimmer/event progression graphs built from the existing fictional performance data. Results are plotted chronologically, faster times appear higher, the personal-best result is identified, longer events retain minutes:seconds.hundredths formatting, and a textual progression list remains available beneath the graph.
- Coach mode can graph any fictional swimmer's tracked events, while Swimmer mode remains restricted to the fictional identity selected on the landing screen.
- Responsive purple-and-neutral prototype styling with explicit status labels.
- Reusable hour/minute/AM-PM controls in Coach Scheduling, including required
  placeholders, five-minute choices for conflict checking, and quarter-hour bounds
  for recommendations. API times remain 24-hour HH:MM strings.
- Backend unittest coverage for conflict logic, transitions, ranking, recommendations, APIs, and database behavior;
  frontend production build checking through npm run build.
- Performance progression graphs display chronological fictional meet results
  for a selected event. Graph points are keyboard/mouse/touch interactive and
  display meet, date, time, PB status, result-to-result change, and distance
  from personal best.

All athlete-related information remains fictional/mock data. Calendar team
events are display data and are not automatically included in the scheduling
API requests. Scheduling does not support overnight intervals or cross-day
transition checks. Calendar data is an undated sample week, not a live calendar.
The Swimmer dashboard labels the first event in that mock week accordingly.
Performance calculations use local mock data; there is no SwimCloud connection.

The head coach reviewed the working prototype positively. Feedback supported
expanded progression and season comparison, which are now implemented. Athlete/team
goals, optional practice time/result logging, and practice-performance progression
remain planned. Future practice results should stay distinguishable from meet results.

## Completed Milestones and Current Roadmap

First-semester development has reached a stable Phase I checkpoint.

Steps through 9D, Step 10A, Step 10C, and Step 10D-1 are complete. The project
now includes the core scheduling prototype, multi-season performance analytics,
a relational SQLite foundation, database-backed swimmer identities/status, and
persistent Coach roster status management.

Step 8 is complete:

- Step 8A: backend candidate-window generation and recommendation logic
- Step 8B: FastAPI recommendation endpoint
- Step 8C: Coach "Find Best Practice Times" interface

The recommendation workflow allows the Coach to choose the weekday, earliest
allowable practice start, latest allowable practice end, practice duration, and
transition requirement. Candidate practices are generated every 15 minutes
within those limits and ranked using the existing conflict-detection logic.

Step 9 is complete:

- Step 9A: responsive swimmer/event progression graph
- Step 9B: interactive graph points with meet, date, time, PB status,
  result-to-result change, and distance from personal best
- Step 9C-1: fictional second-season performance data
- Step 9C-2: season filtering and improved multi-season graph readability
- Step 9C-3: direct season-to-season comparison using aligned meet order
- Step 9D: Results History filtering by event, season, and order with
  meaningful selected-result summaries

Performance history currently spans fictional 2025-26 and 2026-27 seasons.
Coach mode can inspect all fictional swimmers, while Swimmer mode remains
restricted to the selected fictional swimmer identity. Results can be examined
by event and season, progression graphs can display individual seasons or all
seasons, and two seasons can be compared directly. Cross-event "best" and
improvement calculations are intentionally not performed because different
swimming events are not meaningfully comparable by raw time.

Step 10A is complete:

- SQLite relational schema and initialization
- stable-ID fictional seed data
- database inspection/read helpers and documentation
- isolated database tests
- support for multiple swims of the same event at one meet
- seeded relational records for swimmers, seasons, class schedules, meets,
  events, results, and team events

Step 10C is complete:

- Step 10C-1: database-backed GET /api/swimmers endpoint with Active/Historical
  status filtering
- Step 10C-2: Coach Roster loads swimmer identities and status through the API
- Step 10C-3: current conflict detection and practice recommendations use
  database-backed Active status as the source of truth

Only Active swimmers currently participate in scheduling calculations.
Historical swimmers are excluded automatically while their information remains
preserved.

Step 10D-1 is complete:

- Coach Roster filters for Active, Historical, and All swimmers
- Active swimmers can be archived
- Historical swimmers can be restored to Active
- status changes require confirmation
- changes persist in SQLite
- existing swimmer records are preserved
- scheduling behavior automatically responds to the updated database status

This is the planned stopping point for first-semester implementation. Preserve
this stable checkpoint rather than beginning additional major features unless a
course requirement requires further development.

## Next-Semester Development Order

1. Step 10D-2 - Add new swimmers through Coach roster management
2. Step 10D-3 - Edit swimmer information and continue roster-management tools
3. Continue incremental migration of remaining runtime mock datasets to
   database-backed reads where appropriate
4. Step 10B - Meet-results import workflow
5. Step 11 - Athlete/team goals and optional practice logging/progression
6. Step 12 - Authentication, real permissions, deployment, and application
   packaging
7. Step 13 - Expanded client feedback and usability testing

The exact order may be adjusted based on course requirements and client
feedback, but the incremental-development approach should be preserved.

Future roster management should preserve historical athlete information rather
than permanently deleting useful performance history. Active swimmers should
represent the current team and participate in current scheduling calculations.
Historical swimmers should remain available for appropriate performance,
records, and comparison features.

A future meet-results import workflow should allow the Coach to import
structured meet-result files, extract supported swimmers/events/results/meet
metadata, preview parsed records, resolve unmatched records or duplicates, and
explicitly confirm the import before results are stored. External SwimCloud
access must not be required for this workflow.

Client feedback from the head coach supports continued expansion of performance
analytics, including richer progression comparisons. Future work should also
consider athlete/team goals and optional practice-result logging while keeping
practice performance distinguishable from official meet performance.

## First-Semester Development Checkpoint

Development is intentionally paused after Step 10D-1.

The current prototype demonstrates an end-to-end database-backed workflow:

Coach roster action → FastAPI → SQLite persistence → updated roster status →
current scheduling behavior.

This provides a stable foundation for continuing database migration, roster
management, result imports, goals, practice tracking, authentication, and
deployment during the next development phase.
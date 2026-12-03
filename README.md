<div align="center">

<img src="assets/images/icon.png" alt="Tisk app icon: a white double check mark on a green circle" width="112">

# Tisk

**A task manager that knows where your tasks are. Pin each task to a real place. You can only check it off when you're actually there.**<br>
React Native · Expo · TypeScript · Supabase · Deno edge functions

![Expo SDK 54](https://img.shields.io/badge/Expo-SDK%2054-000020?logo=expo&logoColor=white)
![React Native 0.81](https://img.shields.io/badge/React%20Native-0.81-61DAFB?logo=react&logoColor=black)
![TypeScript strict](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-Postgres%20%7C%20Auth%20%7C%20Realtime-3FCF8E?logo=supabase&logoColor=white)
![Deno](https://img.shields.io/badge/edge%20function-Deno-70FFAF?logo=deno&logoColor=black)
![Leaflet](https://img.shields.io/badge/maps-Leaflet%20%2B%20OSM-199900?logo=leaflet&logoColor=white)
![EAS Build](https://img.shields.io/badge/ships%20with-EAS%20Build-4630EB?logo=expo&logoColor=white)

[Overview](#overview) · [Features](#features) · [How it works](#how-it-works) · [Data model](#data-model) · [Design](#design) · [Quick start](#quick-start) · [Design notes](#design-notes-and-limitations) · [Roadmap](#roadmap)

</div>

<p align="center">
  <img src="docs/assets/readme/screens.svg" alt="Four Tisk screens: a task list where every task has a location pin, a dark live map with friends and dashed 50 meter task zones, a Too far away dialog that blocks completing a task from 1,240 meters away, and a dark profile with a friend request and settings" width="100%">
</p>

---

## Overview

To-do apps remind you to do things, but they can't tell whether the thing got done. Tisk ties every task to a **place**. When you get near a task, your phone reminds you. You can only mark it complete when your GPS puts you **within 50 meters of its pin**, and the server checks that too. Your friends can see you, and each other's tasks, on a live map.

| | |
|---|---|
| **Platform** | iOS, Android and web from one Expo / React Native codebase, written in strict TypeScript |
| **Who it's for** | Families, roommates, friend groups and small field teams |
| **Core rule** | Every task has a location. You can only complete it within 50 m of that location. |
| **Backend** | One Deno edge function on Supabase with 27 routes. It's the only path for database writes. |
| **Background** | OS geofences fire "You're near a task" reminders without keeping GPS on |
| **Real time** | Supabase Realtime pushes friends' location changes to the map |
| **Maps** | Leaflet in a WebView, with OpenStreetMap tiles in light mode and CARTO dark tiles in dark mode. No Google Maps key or bill. |
| **Shipping** | EAS Build for APK, AAB and IPA (see [docs/building.md](docs/building.md)) |

**Example uses.** A parent asks a child to take out the trash, and it can only be checked off at home. A manager sends a technician to inspect a unit at Site B. Roommates split chores tied to rooms in the house.

## Features

| Feature | Status |
|---|---|
| Tasks with title, description, priority, category, due date and time, and a **required location pin** (drop it on a map) | ✅ |
| **Proof of presence**: completing a task checks your GPS against the pin, on the phone and on the server | ✅ |
| **Geofence reminders**: "You're near a task", using up to 20 OS geofence regions, with a 30-minute cooldown per task | ✅ |
| **Due-date notifications** at 9 AM on the due day, and an overdue nudge 2 days later | ✅ |
| Subtasks, filter counters, a progress bar, sorting by date, priority or category, and a **list or grid** layout | ✅ |
| **Live map**: you, your friends (live or last seen), your task zones and your friends' tasks | ✅ |
| Friend requests by username: send, accept, reject, unfriend | ✅ |
| Sign in with **email or username**, plus password reset with a 6-digit emailed code | ✅ |
| **Dark mode**, with dark map tiles. Swipe between tabs. | ✅ |
| Location sharing is opt-in, and the server enforces it | ✅ |
| **AI photo verification** of the finished task | 🔜 Next |
| Assigning tasks to friends or group members | 🔜 Planned |

## How it works

### Architecture

Every read and write goes through one edge function. It checks the JWT and scopes each query to the caller. The client uses the Supabase SDK only for Realtime and the password-reset email flow.

```mermaid
flowchart LR
    subgraph Phone["📱 Expo app (React Native + TypeScript)"]
        UI["Screens<br/>app/(tabs)/*"]
        HOOKS["useApi / useMutation"]
        SVC["Services<br/>task · friend · location · …"]
        API["ApiClient<br/>attaches JWT"]
        BG["locationTaskService<br/>geofences + background task"]
        NOTIF["notificationService<br/>local notifications"]
        RT["Supabase JS<br/>Realtime"]
        UI --> HOOKS --> SVC --> API
        SVC --> BG
        SVC --> NOTIF
        BG --> NOTIF
    end

    subgraph Supabase["☁️ Supabase"]
        EF["rapid-task<br/>Deno edge function<br/>27 routes"]
        GA["Auth<br/>JWT verify"]
        PG[("Postgres")]
        RTS["Realtime"]
    end

    OS["iOS / Android<br/>geofencing"] -. region enter .-> BG
    API -- "HTTPS + Bearer JWT" --> EF
    BG -- "location every 5 min" --> EF
    EF --> GA
    EF -- "service role,<br/>user-scoped queries" --> PG
    PG -- "user_locations changes" --> RTS
    RTS -- websocket --> RT
    RT -. refetch .-> UI
```

The layering in the app is strict, and every new feature follows it:

| Layer | Rule |
|---|---|
| **Screens** | Render state and call hooks. No `fetch` and no Supabase queries. |
| **Hooks** | `useApi` for reads (`data / loading / error / refetch`), `useMutation` for writes |
| **Services** | Plain singletons, one per domain. Never hooks, so background tasks can use them too. |
| **ApiClient** | Adds the token, unwraps the `{ success, <entity> }` envelope, clears the session on 401 |
| **Edge function** | Validates the JWT and owns every authorization rule |

### Completing a task: proof of presence

```mermaid
sequenceDiagram
    actor U as User
    participant S as Tasks screen
    participant GPS as expo-location
    participant E as rapid-task (Deno)
    participant DB as Postgres

    U->>S: tap ☐ on "Take out the trash"
    S->>GPS: getCurrentPositionAsync (high accuracy)
    GPS-->>S: lat, lng
    S->>S: haversine(me, task pin)
    alt more than 50 m away
        S-->>U: "Too far away. You are 1,240m away"
    else within 50 m
        S->>E: PUT /tasks/:id { completed: true, user_latitude, user_longitude }
        E->>DB: SELECT latitude, longitude WHERE id = :id AND user_id = :uid
        E->>E: haversine again on the server
        alt more than 50 m
            E-->>S: 403 "You must be within 50 meters…"
        else within 50 m
            E->>DB: UPDATE tasks SET completed = true
            E-->>S: { success: true, data }
            S-->>U: "Task completed!"
        end
    end
```

The phone checks the distance first so the user gets an instant answer. The server checks again because a modified client could skip the phone's check.

### Reminders without draining the battery

```mermaid
flowchart LR
    A["Tasks load"] --> B["cacheTasks()<br/>incomplete tasks with a pin"]
    B --> C["Register up to 20<br/>OS geofences, 50 m each"]
    B --> D["Schedule local notifications<br/>9 AM on due day,<br/>overdue +2 days"]
    C -- "region enter<br/>(app can be closed)" --> E{"Reminded about this task<br/>in the last 30 min?"}
    E -- no --> F["🔔 You're near a task"]
    E -- yes --> G["skip"]
    H["Background location<br/>low accuracy, every 5 min / 100 m"] --> I["POST /location<br/>(if sharing is on)"]
    H -. "fallback when geofencing<br/>is unavailable" .-> E
```

The operating system watches the geofences using Wi-Fi, cell and GPS together, so the GPS radio doesn't have to stay on. The background location task reports position at most every 5 minutes, with low accuracy. While the map is open, the app switches to a 10 s / 10 m foreground watch for a smooth live view.

### Live friend map

```mermaid
sequenceDiagram
    participant A as Maya's phone
    participant E as rapid-task
    participant DB as Postgres
    participant R as Realtime
    participant B as Jordan's phone

    A->>E: POST /location { lat, lng, accuracy }
    E->>DB: check user_settings.share_location
    alt sharing on
        E->>DB: UPSERT user_locations (one row per user)
    else sharing off
        E-->>A: 403
    end
    DB-->>R: row changed
    R-->>B: postgres_changes on user_locations
    B->>E: GET /location/friends · GET /tasks/friends
    E->>DB: accepted friends only
    E-->>B: locations + sharing_enabled flag, friends' tasks
    B->>B: redraw pins: blue = live, grey = last seen
```

The Realtime event only tells the app that something changed. The data itself always comes back through the API, so the server still decides what each user is allowed to see.

### Next: AI photo verification

Location proves you were there. A photo will prove the job got done. This is the next feature and isn't built yet.

```mermaid
flowchart LR
    A["Within 50 m<br/>of the pin"] --> B["Take a photo<br/>in the app"]
    B --> C["Upload to<br/>Supabase Storage"]
    C --> D["Edge function asks a<br/>vision model: does this<br/>show the task done?"]
    D --> E{"Verdict"}
    E -- yes --> F["✅ Verified<br/>notify the task owner"]
    E -- "no / unsure" --> G["↩️ Retake, or send to<br/>the owner to review"]
```

## Data model

```mermaid
erDiagram
    auth_users ||--|| profiles : has
    auth_users ||--|| user_settings : has
    auth_users ||--o| user_locations : "last known"
    auth_users ||--o{ tasks : owns
    auth_users ||--o{ categories : owns
    categories |o--o{ tasks : groups
    tasks ||--o{ subtasks : contains
    auth_users ||--o{ friends : requests
    auth_users ||--o{ friends : receives

    tasks {
        uuid id PK
        uuid user_id FK
        text title
        text description
        text priority "low | medium | high"
        uuid category_id FK
        timestamptz due_date
        float latitude "required on create"
        float longitude "required on create"
        bool completed
    }
    subtasks {
        uuid id PK
        uuid task_id FK
        text title
        bool completed
    }
    categories {
        uuid id PK
        uuid user_id FK
        text name
        text color
    }
    friends {
        uuid id PK
        uuid requester_id FK
        uuid addressee_id FK
        text status "pending | accepted | rejected"
    }
    user_locations {
        uuid user_id PK
        float latitude
        float longitude
        text address
        float accuracy
        timestamptz updated_at
    }
    user_settings {
        uuid user_id PK
        bool share_location
        bool dark_mode
        bool notifications_enabled
        bool private_profile
    }
    profiles {
        uuid user_id PK
        text username UK
        text name
        text bio
        text avatar_url
    }
```

<details>
<summary><b>REST API</b>: the 27 routes of the <code>rapid-task</code> edge function</summary>

<br>

Every response is `{ success: boolean, <entity> | error }`. Every route except `/auth` needs `Authorization: Bearer <jwt>`.

| Area | Routes |
|---|---|
| Auth (public) | `POST /auth?action=` `signup` · `login` · `check-email` · `resolve-username` |
| Tasks | `GET /tasks` · `GET /tasks/friends` · `POST /tasks` · `PUT /tasks/:id` · `DELETE /tasks/:id` |
| Subtasks | `GET /tasks/:id/subtasks` · `POST /tasks/:id/subtasks` · `PUT /subtasks/:id` · `DELETE /subtasks/:id` |
| Categories | `GET /categories` · `POST /categories` · `DELETE /categories/:id` |
| Friends | `GET /friends` · `GET /friends/requests` · `POST /friends` · `PUT /friends/:id` · `DELETE /friends/:id` |
| Location | `POST /location` · `GET /location/friends` |
| Profile | `GET /profile` · `PUT /profile` |
| Settings | `GET /settings` · `PUT /settings` |

Rules the server enforces:
- `POST /tasks` returns 400 without a location.
- `PUT /tasks/:id` with `completed: true` returns 403 if you're more than 50 m from the pin.
- `POST /location` returns 403 while sharing is off.
- Only the addressee can accept a friend request.

Full details are in [docs/backend.md](docs/backend.md).

</details>

## Design

The screens at the top are mockups generated by [`scripts/generate-readme-mockups.py`](scripts/generate-readme-mockups.py). Their colors, radii, spacing and copy are taken from the screen code. To regenerate them after a UI change, run `python3 scripts/generate-readme-mockups.py docs/assets/readme`.

The design language is simple: **green means you, action and done. Blue means friends. Red means overdue, too far or destructive.**

| Token | Hex | Used for |
|---|---|---|
| Primary | `#4CAF50` | Buttons, active filters, your pin, low priority |
| Friends | `#007AFF` | Live friend pins, friends' task zones |
| Last seen | `#999999` | Friends who turned sharing off |
| Danger / high | `#ff6b6b` | Overdue border, "Too far away", high priority |
| Medium | `#ffa500` | Medium priority |
| Location tag | `#e91e63` on `#fce4ec` | The **Pin** tag on tasks |
| Category tag | `#1976d2` on `#e3f2fd` | Category badge |
| Background | `#fff` / `#151718` | Light and dark themes |

Cards use a 10 px radius with a 1 px border. The map overlays are translucent black pills. Icons are Ionicons. More detail is in [docs/styling.md](docs/styling.md).

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| App | Expo SDK 54, React Native 0.81, React 19, TypeScript (strict) | One codebase for iOS, Android and web |
| Navigation | Expo Router, with a swipe gesture between tabs (Reanimated + Gesture Handler) | Routes come from the file tree, and tabs feel native |
| State | React Context for auth and theme, plus small `useApi` / `useMutation` hooks | Covers this app's needs without Redux or React Query |
| Location | `expo-location` geofencing and background updates, through `expo-task-manager` | Reminders still fire when the app is closed |
| Notifications | `expo-notifications`, local and scheduled | No push server needed for reminders |
| Map | Leaflet 1.9 in `react-native-webview`, with OSM or CARTO dark tiles | No API key, no per-load cost, and it looks the same on both platforms |
| Backend | Supabase Edge Function (Deno) | One place for authorization, with no server to run |
| Database | Supabase Postgres, with SQL migrations | Relational data with foreign keys |
| Real time | Supabase Realtime | Postgres changes go straight to the client over a websocket |
| Builds | EAS Build | Store-ready Android and iOS builds without a local Xcode or Android setup |

## Quick start

```bash
git clone https://github.com/rcamacho11/tisk.git
cd tisk
npm install
```

Create a `.env` file in the project root:

```bash
EXPO_PUBLIC_API_URL=https://<project>.supabase.co/functions/v1/rapid-task
EXPO_PUBLIC_SUPABASE_KEY=sb_publishable_...
EXPO_PUBLIC_SUPABASE_ANON_KEY=eyJ...
```

```bash
npx expo start         # press i for iOS, a for Android, w for web, or scan the QR code with Expo Go
```

To run the backend yourself:

```bash
npx supabase start                                       # local Postgres, Auth, Realtime (needs Docker)
supabase db reset                                        # apply migrations
npx supabase functions serve rapid-task --env-file .env.local
```

Or start the whole local stack (Supabase, the edge function and Metro) at once with `docker compose up`.

The edge function needs `SUPABASE_SERVICE_ROLE_KEY` in `supabase/functions/rapid-task/.env`.

More detail:
- Running on simulators and devices: [docs/running.md](docs/running.md)
- Building an APK or IPA with EAS: [docs/building.md](docs/building.md)

> Geofencing and background location need a development or production build. Expo Go can't run background tasks.

## Project layout

```text
tisk/
├── app/                           # Expo Router screens
│   ├── _layout.tsx                #   providers, AuthGuard, notification manager
│   ├── login.tsx                  #   sign in / sign up / reset password
│   └── (tabs)/
│       ├── _layout.tsx            #   tab bar + swipe gesture between tabs
│       ├── explore.tsx            #   live map (Leaflet in a WebView + Realtime)
│       ├── index.tsx              #   tasks: list/grid, map pin picker, 50 m completion check
│       └── profile.tsx            #   profile, friends, settings
├── src/
│   ├── api/client.ts              # ApiClient: token, envelope, 401 handling
│   ├── contexts/                  # AuthContext, ThemeContext
│   ├── hooks/                     # useApi / useMutation, useAuth, useNotifications
│   ├── services/                  # one singleton per domain, including
│   │   ├── locationTaskService.ts #   geofences + background location task
│   │   └── notificationService.ts #   due, overdue and nearby reminders
│   └── types/api.ts               # all entity types
├── supabase/
│   ├── functions/rapid-task/      # the whole backend, one Deno file
│   └── migrations/                # SQL migrations
├── scripts/                       # icon generator, README mockup generator
├── docs/                          # architecture, backend, data models, styling, building, running
└── eas.json                       # EAS Build profiles
```

## Design notes and limitations

What I chose on purpose, and what I would change next:

- **The distance check runs on the phone and on the server.** The phone checks first for an instant answer. The server recomputes the haversine distance because the client can't be trusted. GPS itself can still be faked on a rooted phone, which is why photo verification is the next step.
- **Geofences first, polling as a fallback.** OS geofences cost almost no battery. iOS limits an app to 20 regions, so Tisk registers the first 20 incomplete pinned tasks. Choosing the 20 *closest* would be a better next step. A low-accuracy background task (every 5 min or 100 m) covers devices where geofencing isn't available.
- **One edge function, not direct table access.** Authorization rules ("within 50 m", "only the addressee accepts", "no location writes while sharing is off") live in one file I can audit, rather than being spread across RLS policies and client code. The cost is a hand-written regex router. A small router such as Hono would tidy it up as the route count grows.
- **The Realtime event is a signal, not the data.** It only triggers a refetch through the API.
- **"Last seen" is shown on purpose.** When a friend turns sharing off, the server stops accepting their new location. Friends still see their last known position in grey, like Life360. Hiding it completely would be a one-line filter if privacy needs change.
- **Leaflet in a WebView instead of native maps.** There is no API key or billing, and it looks the same on iOS and Android. Task pins update in place through `injectJavaScript`. Friend pins still rebuild the page when the friend list changes. A native map view would scroll more smoothly.
- **Known gaps:**
  - There are no automated tests yet.
  - The `init` and `remote_schema` migrations are empty placeholders, so the base schema still has to be captured from the hosted project.
  - `Task.category` and the `category_id` column don't match.

## Roadmap

| Done | Next | Later |
|---|---|---|
| Location-gated completion, geofence and due-date reminders, live map with friends' tasks, friends, dark mode, list/grid view, password reset, EAS builds | Capture the full schema in migrations, a test suite for the edge function and services, fixing the `category_id` type | **AI photo verification**, assigning tasks to friends, shared group task lists |

## License

Not chosen yet.

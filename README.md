<img src="docs/screenshots/hero.png" alt="Bean There — café discovery app" width="100%">

<p align="center">
  <img src="https://img.shields.io/badge/Vue_3-35495E?style=for-the-badge&logo=vuedotjs&logoColor=4FC08D" alt="Vue 3">
  <img src="https://img.shields.io/badge/Django_REST-A30000?style=for-the-badge&logo=django&logoColor=white" alt="Django REST Framework">
  <img src="https://img.shields.io/badge/Tests-14_passing-22C55E?style=for-the-badge" alt="14 API tests">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite">
  <img src="https://img.shields.io/badge/Pinia-FFD859?style=flat-square&logo=pinia&logoColor=black" alt="Pinia">
  <img src="https://img.shields.io/badge/Tailwind-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white" alt="Tailwind CSS">
  <img src="https://img.shields.io/badge/Axios-5A29E4?style=flat-square&logo=axios&logoColor=white" alt="Axios">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/MySQL-4479A1?style=flat-square&logo=mysql&logoColor=white" alt="MySQL">
</p>

# Bean There — Café Discovery App

**Bean There** is a café discovery app for Dasmariñas, Cavite. People can browse local cafés, filter by
services or by what's open at a given hour, leave ratings and reviews, and save favorites.

```
backend/    Django REST API (documented below)
frontend/   Vue 3 + Vite web app (see frontend/README.md)
```


## Screenshots

<table>
<tr>
<td width="50%"><img src="docs/screenshots/home.png" alt="Home"><br><sub><b>Home</b></sub></td>
<td width="50%"><img src="docs/screenshots/cafe-directory.png" alt="Café directory"><br><sub><b>Café directory</b></sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/cafe-page.png" alt="Café page"><br><sub><b>Café page</b>: menu, hours and reviews</sub></td>
<td><img src="docs/screenshots/login.png" alt="Sign in"><br><sub><b>Sign in</b></sub></td>
</tr>
</table>

## Features

- **Accounts:** registration with field validation (unique username/e-mail, Philippine mobile numbers normalized to
  `+63…`, a custom password policy), login by username *or* e-mail, token authentication, profile view/update, and the
  password-reset e-mail flow.
- **Cafés:** paginated list with full-text search, ordering, a service filter (`?services=wifi`) and an
  “open at” filter (`?opening_hours=9PM`) that parses hours like `7AM - 12MN`, including cafés that close at midnight.
- **Reviews:** 1–5 star ratings with comments. Each café's average rating and review count are recalculated whenever a review
  is added, edited or deleted.
- **Favorites:** toggle a café in or out of your favorites, and list your favorites.
- **Access control:** cafés are read-only to the public and editable by staff. Reviews need a login and can only be
  edited or deleted by their author.

## Tech stack

**Frontend:** Vue 3 · Vite · Vue Router · Pinia · Axios · Tailwind CSS  
**Backend:** Python · Django 5.1 · Django REST Framework · django-filter · django-cors-headers · MySQL (SQLite for local
development) · GitHub Actions

## API overview

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| POST | `/accounts/register/` | — | Create an account |
| POST | `/accounts/login/` | — | Log in with username or e-mail; returns a token |
| POST | `/accounts/logout/` | Token | Invalidate the token |
| GET, PUT | `/accounts/profile/` | Token | View or update your profile (includes favorites) |
| POST | `/accounts/password_reset/` | — | Send a password-reset e-mail |
| GET | `/cafes/` | — | List cafés. Supports `search`, `ordering`, `services`, `opening_hours` |
| GET | `/cafes/<id>/` | — | Café details |
| POST, PUT, DELETE | `/cafes/…` | Staff | Manage cafés |
| GET, POST | `/reviews/` | Token to post | List or create reviews |
| GET, PATCH, DELETE | `/reviews/<id>/` | Author | View, edit or delete a review |
| POST | `/favorite/toggle/<cafe_id>/` | Token | Add or remove a favorite |
| GET | `/favorite/user/` | Token | Your favorites |

Authenticated requests send `Authorization: Token <token>`.

## Getting started

Requires Python 3.11+.

```bash
git clone https://github.com/vhelvet/bean-there.git
cd bean-there/backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py load_cafes       # loads the sample cafés from cafes.json
python manage.py createsuperuser  # optional: for /admin and managing cafés
python manage.py runserver
```

With no configuration, the API runs on a local SQLite database and prints password-reset e-mails to the console.

### Configuration

Copy `.env.example` and export the values (or set them in your hosting environment):

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Required outside local development |
| `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` | Production hardening |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Use MySQL instead of SQLite (set `DB_NAME` to enable) |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Gmail SMTP for password-reset e-mails (use an App Password) |

## Tests

```bash
python manage.py test
```

14 API tests cover registration and login, café filtering, review permissions, rating recalculation, and favorites.
CI runs them on every push and pull request, along with `manage.py check` and a missing-migrations check.

## Backend structure

```
Bean_There/     project settings and URL routing
accounts/       custom user model, registration, login, profile, password policy
cafe/           café model, viewset, search/filter logic, load_cafes command
review/         reviews, author-only permission, rating recalculation
favorite/       favorite toggle and list
tests/          API tests
cafes.json      sample café data
```

## Running the full app

1. Start the backend as above (`http://127.0.0.1:8000`).
2. In a second terminal: `cd frontend && npm install && npm run dev`, then open `http://localhost:5173`.

## Contributors

Angel Melindo ([@vhelvet](https://github.com/vhelvet)), Christina Esico ([@christinaesico456](https://github.com/christinaesico456))
and Criselda. The frontend's history comes from
[christinaesico456/bean-there](https://github.com/christinaesico456/bean-there).

## Possible improvements

- Use one authentication scheme throughout: SimpleJWT is configured, but the login endpoint issues DRF tokens.
- Limit each user to one review per café.
- Store opening hours as structured times instead of free text.

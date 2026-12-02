# Bean There — web app (`frontend/`)

Vue 3 single-page app for Bean There: browse cafés, view each café's menu, hours and reviews, sign up / log in, post
reviews, save favorites and manage your profile. It talks to the Django API in [`../backend`](../backend).

**Stack:** Vue 3 · Vite · Vue Router · Pinia · Axios · Tailwind CSS

## Run locally

Start the backend first (see the [main README](../README.md)); it serves the API on `http://127.0.0.1:8000`. Then:

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

`npm run build` creates a production build in `dist/`.

## Structure

```
src/views/        pages: home, sign-up, user profile, one page per café
src/components/   login, search, favorites, settings, user info
src/stores/       Pinia stores: signed-in user, favorites
src/router/       routes
```

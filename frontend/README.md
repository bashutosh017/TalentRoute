# TalentRoute Frontend

The TalentRoute frontend is a React single-page application built with Vite. It provides the public landing page, About page, and login/signup UI prototypes.

## Development

From the repository root:

```bash
cd frontend
npm install
npm run dev
```

Vite starts the frontend and proxies `/api` requests to `http://127.0.0.1:8000` as configured in `vite.config.js`.

Start the backend in a separate terminal:

```bash
uv run uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

## Scripts

| Command | Purpose |
|---|---|
| `npm run dev` | Start the Vite development server |
| `npm run build` | Create the production build in `dist/` |
| `npm run lint` | Run ESLint |
| `npm run preview` | Preview the production build locally |

## Navigation

The application uses URL hash routes:

- `#/home`
- `#/about`
- `#/login`
- `#/signup`

Unknown hash routes fall back to the Home page.

## API integration

The development-only `ApiDemo` component calls:

- `GET /api/health`
- `POST /api/demo`

It is hidden from production builds through `import.meta.env.DEV`.

## Structure

- `src/App.jsx` - pages, navigation, and API demo component
- `src/App.css` - component and page styles
- `src/index.css` - global styles
- `src/assets/` - bundled source assets
- `public/` - public SVG and image assets

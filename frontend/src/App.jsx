import { useEffect, useState } from 'react'
import './App.css'
import DashboardPage from './components/DashboardPage.jsx'


const API_BASE_URL = '/api'

const getStoredToken = () => sessionStorage.getItem('talentroute_token')

const getStoredUser = () => {
  try {
    return JSON.parse(sessionStorage.getItem('talentroute_user') || 'null')
  } catch {
    return null
  }
}

const PROTECTED_PAGES = [
  'dashboard',
  'career-prediction',
  'hunt-jobs',
  'logout',
]

const PUBLIC_PAGES = ['home', 'about', 'login', 'signup']



function Brand() {
  return (
    <a href="#/home" className="brand">
      <span className="brand-mark">T</span>
      <span className="brand-name">TalentRoute</span>
    </a>
  )
}



function Header({ page, token }) {
  const isDashboard = PROTECTED_PAGES.includes(page)

  return (
    <header className="site-header">
      <div className="header-inner">
        <Brand />

        <nav className="main-nav">
          {token ? (
            <>
              <a
                href="#/dashboard"
                className={isDashboard ? 'active' : ''}
              >
                Dashboard
              </a>

              <a href="#/career-prediction">
                Career Prediction
              </a>

              <a href="#/hunt-jobs">
                Hunt Jobs
              </a>

              <a href="#/logout" className="nav-cta">
                Logout
              </a>
            </>
          ) : (
            <>
              <a
                href="#/home"
                className={page === 'home' ? 'active' : ''}
              >
                Home
              </a>

              <a
                href="#/about"
                className={page === 'about' ? 'active' : ''}
              >
                About us
              </a>

              <a href="#/login">
                Log in
              </a>

              <a href="#/signup" className="nav-cta">
                Get started
              </a>
            </>
          )}
        </nav>
      </div>
    </header>
  )
}

function DoodleArtwork() {
  return (
    <div className="hero-artwork" aria-hidden="true">
      <div className="artwork-circle artwork-circle-one" />
      <div className="artwork-circle artwork-circle-two" />

      <div className="artwork-card">
        <span className="artwork-icon">✦</span>
        <span>Discover your direction</span>
      </div>

      <div className="artwork-card artwork-card-bottom">
        <span className="artwork-icon">↗</span>
        <span>Build your future</span>
      </div>
    </div>
  )
}

function ApiDemo() {
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function checkApi() {
    setLoading(true)
    setError('')
    setHealth(null)

    try {
      const response = await fetch(`${API_BASE_URL}/health`)

      if (!response.ok) {
        throw new Error('Backend health check failed.')
      }

      const data = await response.json()
      setHealth(data)
    } catch (err) {
      setError(err.message || 'Unable to connect to backend.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="api-demo">
      <div>
        <strong>Backend connection</strong>
        <p>Check whether the TalentRoute API is running.</p>
      </div>

      <button
        type="button"
        onClick={checkApi}
        disabled={loading}
        className="button button-secondary"
      >
        {loading ? 'Checking...' : 'Check API'}
      </button>

      {health && (
        <pre className="api-response">
          {JSON.stringify(health, null, 2)}
        </pre>
      )}

      {error && <p className="form-error">{error}</p>}
    </div>
  )
}

function HomePage() {
  return (
    <main>
      <section className="hero-section">
        <div className="hero-content">
          <span className="eyebrow">
            YOUR CAREER. YOUR DIRECTION.
          </span>

          <h1>
            Find your path.
            <br />
            <span>Build your future.</span>
          </h1>

          <p>
            Discover career opportunities that match your skills,
            education and ambitions. TalentRoute helps you explore
            your potential and find your next opportunity.
          </p>

          <div className="hero-actions">
            <a href="#/signup" className="button button-primary">
              Get started <span>↗</span>
            </a>

            <a href="#/about" className="button button-secondary">
              Explore TalentRoute
            </a>
          </div>

          <div className="hero-note">
            Designed to connect your skills with opportunities.
          </div>
        </div>

        <DoodleArtwork />
      </section>

      <section className="features-section">
        <div className="section-heading">
          <span className="eyebrow">WHAT YOU CAN DO</span>
          <h2>Your next step starts here.</h2>
        </div>

        <div className="features-grid">
          <article className="feature-card">
            <span className="feature-number">01</span>
            <h3>Career Prediction</h3>
            <p>
              Explore career paths based on your education,
              technical skills and soft skills.
            </p>
          </article>

          <article className="feature-card">
            <span className="feature-number">02</span>
            <h3>Job Hunting</h3>
            <p>
              Search for opportunities that align with your
              career goals and technical interests.
            </p>
          </article>

          <article className="feature-card">
            <span className="feature-number">03</span>
            <h3>Career Direction</h3>
            <p>
              Understand possible career paths and take
              meaningful steps towards your goals.
            </p>
          </article>
        </div>
      </section>

      <section className="api-section">
        <div className="section-heading">
          <span className="eyebrow">DEVELOPER CONNECTION</span>
          <h2>Test the backend connection.</h2>
        </div>

        <ApiDemo />
      </section>
    </main>
  )
}

function AboutPage() {
  return (
    <main className="about-page">
      <section className="about-hero">
        <span className="eyebrow">ABOUT TALENTROUTE</span>

        <h1>
          Turning skills into
          <br />
          <span>opportunities.</span>
        </h1>

        <p>
          TalentRoute is a career exploration and job discovery
          platform designed to help students and job seekers
          identify potential career paths and discover relevant
          opportunities.
        </p>
      </section>

      <section className="about-content">
        <article>
          <h2>Our mission</h2>
          <p>
            To make career exploration more accessible by
            connecting academic backgrounds, technical skills
            and professional ambitions with suitable career
            opportunities.
          </p>
        </article>

        <article>
          <h2>Our vision</h2>
          <p>
            To build a platform where discovering your career
            direction and finding opportunities becomes a
            simpler and more informed process.
          </p>
        </article>
      </section>
    </main>
  )
}


function AuthPage({ type, onAuthenticated }) {
  const isSignup = type === 'signup'

  const [form, setForm] = useState({
    name: '',
    phone: '',
    email: '',
    password: '',
  })

  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  function handleChange(event) {
    const { name, value } = event.target

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  async function handleSubmit(event) {
    event.preventDefault()

    setError('')
    setMessage('')

    if (!form.email.trim() || !form.password) {
      setError('Please enter your email and password.')
      return
    }

    if (isSignup && !form.name.trim()) {
      setError('Please enter your full name.')
      return
    }

    setBusy(true)

    try {
      const endpoint = isSignup
        ? '/auth/register'
        : '/auth/login'

      const payload = isSignup
        ? {
            username: form.name.trim(),
            email: form.email.trim(),
            password: form.password,
          }
        : {
            email: form.email.trim(),
            password: form.password,
          }

      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      })

      const data = await response.json().catch(() => ({}))

      if (!response.ok) {
        const detail = data.detail || data.message

        throw new Error(
          typeof detail === 'string'
            ? detail
            : 'Authentication failed. Please check your details.'
        )
      }

      let authData = data

      if (isSignup) {
        const loginResponse = await fetch(`${API_BASE_URL}/auth/login`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            email: form.email.trim(),
            password: form.password,
          }),
        })

        authData = await loginResponse.json().catch(() => ({}))

        if (!loginResponse.ok) {
          throw new Error(
            typeof authData.detail === 'string'
              ? authData.detail
              : 'Account created, but automatic login failed.'
          )
        }
      }

      const token = authData.access_token || authData.token

      if (!token) {
        throw new Error(
          'Authentication succeeded, but the backend did not return an access token.'
        )
      }

      const user =
        authData.user ||
        authData.profile ||
        (isSignup
          ? {
              name: form.name.trim(),
              email: form.email.trim(),
            }
          : {
              name: form.email.split('@')[0],
              email: form.email,
            })

      onAuthenticated({
        token,
        user,
      })
    } catch (err) {
      setError(err.message || 'Something went wrong.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-container">
        <div className="auth-intro">
          <span className="eyebrow">
            {isSignup ? 'START YOUR JOURNEY' : 'WELCOME BACK'}
          </span>

          <h1>
            {isSignup ? (
              <>
                Create your
                <br />
                <span>account.</span>
              </>
            ) : (
              <>
                Your next step
                <br />
                <span>starts here.</span>
              </>
            )}
          </h1>

          <p>
            {isSignup
              ? 'Join TalentRoute and start discovering your career possibilities.'
              : 'Log in to continue exploring your career opportunities.'}
          </p>
        </div>

        <form className="auth-form" onSubmit={handleSubmit}>
          {isSignup && (
            <>
              <label htmlFor="name">Full name</label>

              <input
                id="name"
                name="name"
                type="text"
                placeholder="Enter your full name"
                value={form.name}
                onChange={handleChange}
                autoComplete="name"
                required
              />

              <label htmlFor="phone">Phone number</label>

              <input
                id="phone"
                name="phone"
                type="tel"
                placeholder="Enter your phone number"
                value={form.phone}
                onChange={handleChange}
                autoComplete="tel"
              />
            </>
          )}

          <label htmlFor="email">Email address</label>

          <input
            id="email"
            name="email"
            type="email"
            placeholder="you@example.com"
            value={form.email}
            onChange={handleChange}
            autoComplete="email"
            required
          />

          <label htmlFor="password">Password</label>

          <input
            id="password"
            name="password"
            type="password"
            placeholder="Enter your password"
            value={form.password}
            onChange={handleChange}
            autoComplete={isSignup ? 'new-password' : 'current-password'}
            required
          />

          {error && (
            <p className="form-error" role="alert">
              {error}
            </p>
          )}

          {message && (
            <p className="form-success">
              {message}
            </p>
          )}

          <button
            type="submit"
            className="button button-primary auth-submit"
            disabled={busy}
          >
            {busy
              ? 'Please wait...'
              : isSignup
                ? 'Create account'
                : 'Log in'}
          </button>

          <p className="auth-switch">
            {isSignup
              ? 'Already have an account? '
              : "Don't have an account? "}

            <a href={isSignup ? '#/login' : '#/signup'}>
              {isSignup ? 'Log in' : 'Sign up'}
            </a>
          </p>
        </form>
      </div>
    </main>
  )
}



function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-inner">
        <Brand />

        <p>
          © {new Date().getFullYear()} TalentRoute.
          Built for better career decisions.
        </p>
      </div>
    </footer>
  )
}

// --------------------------------------------------
// Main application
// --------------------------------------------------

export default function App() {
  const [token, setToken] = useState(getStoredToken)
  const [user, setUser] = useState(getStoredUser)
  const storedPage = window.location.hash.replace('#/', '').split('?')[0] || 'home'
  const initialPage =
    PROTECTED_PAGES.includes(storedPage) && !token ? 'login' : storedPage

  const [page, setPage] = useState(initialPage)

  // Keep the page synchronized with the URL hash.
  useEffect(() => {
    function handleHashChange() {
      const requestedPage =
        window.location.hash.replace('#/', '').split('?')[0] || 'home'

      if (PROTECTED_PAGES.includes(requestedPage) && !token) {
        window.location.hash = '#/login'
        setPage('login')
        return
      }

      if (token && (requestedPage === 'login' || requestedPage === 'signup')) {
        window.location.hash = '#/dashboard'
        setPage('dashboard')
        return
      }

      setPage(requestedPage)
    }

    window.addEventListener('hashchange', handleHashChange)

    return () => {
      window.removeEventListener('hashchange', handleHashChange)
    }
  }, [page, token])

  
  function handleAuthenticated(authData) {
    sessionStorage.setItem('talentroute_token', authData.token)
    sessionStorage.setItem(
      'talentroute_user',
      JSON.stringify(authData.user)
    )

    setToken(authData.token)
    setUser(authData.user)

    window.location.hash = '#/dashboard'
    setPage('dashboard')
  }

  // Handle logout.
  function handleLogout() {
    sessionStorage.removeItem('talentroute_token')
    sessionStorage.removeItem('talentroute_user')

    setToken(null)
    setUser(null)

    window.location.hash = '#/home'
    setPage('home')
  }

  // Invalid route handling.
  const validPage = [
    ...PUBLIC_PAGES,
    ...PROTECTED_PAGES,
  ].includes(page)

  if (!validPage) {
    return (
      <div className="app">
        <Header page="home" token={token} />

        <main className="not-found-page">
          <h1>404</h1>
          <p>We couldn't find that page.</p>
          <a href="#/home" className="button button-primary">
            Back to home
          </a>
        </main>

        <Footer />
      </div>
    )
  }

  return (
    <div className="app">
      <Header page={page} token={token} />

      {page === 'home' && <HomePage />}

      {page === 'about' && <AboutPage />}

      {page === 'login' && (
        <AuthPage
          type="login"
          onAuthenticated={handleAuthenticated}
        />
      )}

      {page === 'signup' && (
        <AuthPage
          type="signup"
          onAuthenticated={handleAuthenticated}
        />
      )}

      {PROTECTED_PAGES.includes(page) && token && (
        <DashboardPage
          page={page}
          user={user}
          token={token}
          onLogout={handleLogout}
        />
      )}

      <Footer />
    </div>
  )
}

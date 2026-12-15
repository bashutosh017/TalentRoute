import { useEffect, useState } from 'react'
import './App.css'

function Brand() {
  return (
    <a className="brand" href="#/home" aria-label="TalentRoute home">
      <span className="brand-mark" aria-hidden="true">
        <i />
        <i />
        <i />
        <i />
      </span>
      <span>Talent<span className="brand-accent">Route</span></span>
    </a>
  )
}

function Header({ page }) {
  return (
    <header className="site-header">
      <Brand />
      <nav className="main-nav" aria-label="Main navigation">
        <a className={page === 'home' ? 'active' : ''} href="#/home">Home</a>
        <a className={page === 'about' ? 'active' : ''} href="#/about">About us</a>
      </nav>
      <div className="header-actions">
        <a className="login-link" href="#/login">Log in</a>
        <a className="button button-small button-dark" href="#/signup">Get started <span aria-hidden="true">↗</span></a>
      </div>
    </header>
  )
}

function DoodleArtwork() {
  return (
    <div className="artwork" aria-label="Illustration of a student finding an internship">
      <div className="art-sun" />
      <svg className="art-squiggle" viewBox="0 0 450 370" fill="none" aria-hidden="true">
        <path d="M56 265c-31-40 3-99 52-83 43 14 26 74 68 67 34-6 28-68 70-74 31-4 39 28 62 25 31-4 30-58 72-61" />
        <path d="M321 72c28-22 60-13 72 8 15 26-9 49-27 67" />
        <path d="M72 84c15-18 37-21 54-9" />
      </svg>
      <span className="art-star star-one" aria-hidden="true">✳</span>
      <span className="art-star star-two" aria-hidden="true">✳</span>
      <span className="art-spark" aria-hidden="true">✦</span>
      <div className="match-card">
        <div className="match-card-top">
          <span className="match-card-icon">✳</span>
          <span className="match-status"><i /> Just for you</span>
        </div>
        <p className="match-label">A ROLE TO EXPLORE</p>
        <h3>Product Design<br />Intern</h3>
        <p className="match-company">Early career <span>·</span> Design</p>
        <div className="match-divider" />
        <div className="match-bottom">
          <div className="avatar-stack" aria-hidden="true"><i>A</i><i>M</i><i>J</i></div>
          <span>Explore similar roles</span>
          <span className="match-arrow">↗</span>
        </div>
      </div>
      <div className="floating-note note-top"><span className="note-check">✓</span><span><b>Good fit!</b><small>Your skills are a match</small></span></div>
      <div className="floating-note note-bottom"><span className="note-emoji">✺</span><span><b>Small steps,</b><small>big beginnings.</small></span></div>
      <span className="art-caption">a little closer to the work you love <span>♡</span></span>
    </div>
  )
}

function ApiDemo() {
  const [apiStatus, setApiStatus] = useState('Checking API...')
  const [text, setText] = useState('Hello from TalentRoute')
  const [result, setResult] = useState('')

  useEffect(() => {
    let active = true

    async function checkApi() {
      try {
        const response = await fetch('/api/health')
        if (!response.ok) {
          throw new Error(`Health check failed (${response.status})`)
        }
        const data = await response.json()
        if (active) setApiStatus(data.message)
      } catch (error) {
        if (active) {
          setApiStatus(error instanceof Error ? error.message : 'API is unavailable.')
        }
      }
    }

    checkApi()
    return () => {
      active = false
    }
  }, [])

  async function submitDemo(event) {
    event.preventDefault()
    setResult('')

    try {
      const response = await fetch('/api/demo', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      })
      const data = await response.json()
      if (!response.ok) {
        throw new Error(data.detail || `Request failed (${response.status})`)
      }
      setResult(`${data.message} Echo: ${data.echo}`)
    } catch (error) {
      setResult(error instanceof Error ? error.message : 'The API request failed.')
    }
  }

  return (
    <section className="api-demo" aria-labelledby="api-demo-title">
      <div>
        <span className="section-kicker">DEVELOPMENT EXAMPLE</span>
        <h2 id="api-demo-title">Frontend to FastAPI</h2>
        <p>GET /api/health <span role="status">{apiStatus}</span></p>
      </div>
      <form onSubmit={submitDemo}>
        <label htmlFor="api-demo-text">POST a sample message</label>
        <div className="api-demo-controls">
          <input
            id="api-demo-text"
            value={text}
            onChange={(event) => setText(event.target.value)}
            maxLength={500}
            required
          />
          <button className="button button-dark" type="submit">Send POST</button>
        </div>
        {result && <p className="api-demo-result" role="status">{result}</p>}
      </form>
    </section>
  )
}

function HomePage() {
  return (
    <>
      <main>
        <section className="home-hero">
          <div className="hero-copy">
            <div className="eyebrow"><span className="eyebrow-dot" /> MADE FOR YOUR FIRST BIG BREAK</div>
            <h1>Your next chapter<br />starts <span>here.</span></h1>
            <p className="hero-description">Finding your first opportunity shouldn’t feel like a full-time job. Find internships that fit your skills, your interests, and the future you’re building.</p>
            <div className="hero-actions">
              <a className="button button-dark" href="#/signup">Find your match <span aria-hidden="true">↗</span></a>
              <a className="text-link" href="#/about">See how it works <span aria-hidden="true">→</span></a>
            </div>
            <div className="hero-proof">
              <div className="proof-avatars" aria-hidden="true"><span>R</span><span>K</span><span>S</span><span>+</span></div>
              <p><b>A good place to start.</b><br />Thoughtfully built for students.</p>
            </div>
          </div>
          <DoodleArtwork />
          <span className="hero-index">01 / YOUR JOURNEY</span>
        </section>
        <section className="value-strip">
          <div className="value-heading"><span className="section-kicker">LESS SCROLLING, MORE STARTING</span><h2>A better first step.</h2></div>
          <div className="value-item"><span className="value-number">01</span><div><h3>Made for early careers</h3><p>Opportunities that welcome new talent.</p></div></div>
          <div className="value-item"><span className="value-number">02</span><div><h3>Find your kind of work</h3><p>Explore roles that fit where you want to go.</p></div></div>
          <div className="value-item"><span className="value-number">03</span><div><h3>Start with confidence</h3><p>Make the next move at your own pace.</p></div></div>
        </section>
        {import.meta.env.DEV && <ApiDemo />}
        <section className="home-cta">
          <span className="section-kicker">THE FIRST YES IS OUT THERE</span>
          <h2>Let’s find your place<br />to begin.</h2>
          <a className="button button-light" href="#/signup">Create your free account <span aria-hidden="true">↗</span></a>
          <span className="cta-doodle" aria-hidden="true">✳</span>
        </section>
      </main>
      <Footer />
    </>
  )
}

function AboutPage() {
  return (
    <>
      <main className="about-page">
        <section className="about-hero">
          <div className="eyebrow"><span className="eyebrow-dot" /> A LITTLE ABOUT US</div>
          <h1>Because everyone<br />deserves a <span>first chance.</span></h1>
          <p>TalentRoute is here to make the jump from learning to doing feel a little less daunting. We bring early-career opportunities closer to the people ready to grow into them.</p>
          <span className="about-doodle about-sun" aria-hidden="true">✳</span>
          <span className="about-doodle about-heart" aria-hidden="true">♡</span>
        </section>
        <section className="about-body">
          <div className="about-statement"><span className="section-kicker">WHY WE’RE HERE</span><h2>Potential is everywhere.<br /><span>Opportunity should be, too.</span></h2></div>
          <div className="about-copy"><p>Starting out can be confusing. Job boards can feel crowded, experience requirements can feel impossible, and it’s not always clear where to begin.</p><p>We’re building a more welcoming way to discover internships: one that puts students and early-career talent first, and helps every next step feel a little more possible.</p><a className="text-link" href="#/signup">Take your first step <span aria-hidden="true">→</span></a></div>
        </section>
        <section className="about-values">
          <div><span className="value-number">01</span><h3>People first</h3><p>There’s more to you than a list of credentials. We want to help you find opportunities where you can learn and contribute.</p></div>
          <div><span className="value-number">02</span><h3>Room to begin</h3><p>Your first role is a starting point, not a finish line. We make space for curiosity, growth, and potential.</p></div>
          <div><span className="value-number">03</span><h3>Progress, together</h3><p>Career journeys look different for everyone. We’re here to make the next step easier to see.</p></div>
        </section>
      </main>
      <Footer />
    </>
  )
}

function AuthPage({ type }) {
  const isSignup = type === 'signup'
  const [message, setMessage] = useState('')

  function handleSubmit(event) {
    event.preventDefault()
    setMessage('Your details are ready. Account access will be available once the sign-in service is connected.')
  }

  return (
    <main className="auth-page">
      <section className="auth-aside">
        <a className="back-home" href="#/home">← <span>Back to home</span></a>
        <div className="auth-aside-content">
          <span className="auth-doodle-star" aria-hidden="true">✳</span>
          <span className="section-kicker">{isSignup ? 'YOUR NEXT CHAPTER' : 'GOOD TO HAVE YOU BACK'}</span>
          <h1>{isSignup ? <>A little closer<br />to <span>what’s next.</span></> : <>Let’s pick up<br />where you <span>left off.</span></>}</h1>
          <p>{isSignup ? 'Make an account and start exploring opportunities made for your next step.' : 'Your next opportunity could be just around the corner.'}</p>
          <div className="auth-aside-note"><span>“</span><p>Big things often start with one small yes.</p></div>
        </div>
        <div className="auth-aside-footer"><Brand /><span>Opportunity, meet possibility.</span></div>
      </section>
      <section className="auth-form-wrap">
        <div className="auth-form-head">
          <span className="section-kicker">{isSignup ? 'START HERE' : 'WELCOME BACK'}</span>
          <h2>{isSignup ? 'Create your account' : 'Log in to TalentRoute'}</h2>
          <p>{isSignup ? 'A few details and you’re on your way.' : 'Enter your details to continue.'}</p>
        </div>
        <form className="auth-form" onSubmit={handleSubmit}>
          {isSignup && <label>Full name<input name="name" type="text" placeholder="Your name" autoComplete="name" required /></label>}
          {isSignup && <label>Phone number<input name="phone" type="tel" placeholder="+91 1234567890" autoComplete="tel" required /></label>}
          <label>Email address<input name="email" type="email" placeholder="you@example.com" autoComplete="email" required /></label>
          <label>Password<input name="password" type="password" placeholder="At least 8 characters" autoComplete={isSignup ? 'new-password' : 'current-password'} minLength="8" required /></label>
          {!isSignup && <div className="form-extra"><label className="remember-check"><input type="checkbox" /> <span>Remember me</span></label><button className="forgot-link" type="button" onClick={() => setMessage('Password reset will be available once the sign-in service is connected.')}>Forgot password?</button></div>}
          <button className="button button-dark auth-submit" type="submit">{isSignup ? 'Create account' : 'Log in'} <span aria-hidden="true">↗</span></button>
          {message && <p className="form-message" role="status">{message}</p>}
        </form>
        <p className="auth-switch">{isSignup ? 'Already have an account?' : 'New around here?'} <a href={isSignup ? '#/login' : '#/signup'}>{isSignup ? 'Log in' : 'Create an account'}</a></p>
        {isSignup && <p className="terms-copy">By creating an account, you agree to our <a href="#/about">Terms of Use</a> and <a href="#/about">Privacy Policy</a>.</p>}
      </section>
    </main>
  )
}

function Footer() {
  return (
    <footer className="site-footer">
      <Brand />
      <span>Made for wherever you’re starting from.</span>
      <div><a href="#/about">About us</a><a href="#/login">Log in</a><a href="#/signup">Get started</a></div>
      <small>© {new Date().getFullYear()} TalentRoute</small>
    </footer>
  )
}

function App() {
  const [page, setPage] = useState(() => window.location.hash.replace('#/', '') || 'home')

  useEffect(() => {
    const updatePage = () => setPage(window.location.hash.replace('#/', '') || 'home')
    window.addEventListener('hashchange', updatePage)
    return () => window.removeEventListener('hashchange', updatePage)
  }, [])

  const currentPage = ['home', 'about', 'login', 'signup'].includes(page) ? page : 'home'

  return (
    <div className={`app-shell page-${currentPage}`}>
      {currentPage !== 'login' && currentPage !== 'signup' && <Header page={currentPage} />}
      {currentPage === 'home' && <HomePage />}
      {currentPage === 'about' && <AboutPage />}
      {(currentPage === 'login' || currentPage === 'signup') && <AuthPage type={currentPage} />}
    </div>
  )
}

export default App

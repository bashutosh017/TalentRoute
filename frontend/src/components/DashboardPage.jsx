
import { useState } from 'react'
import './DashboardPage.css'

const COURSE_BRANCHES = {
  BTech: [
    'Computer Science and Engineering',
    'Information Technology',
    'Artificial Intelligence and Machine Learning',
    'Data Science',
    'Electronics and Communication Engineering',
    'Electrical Engineering',
    'Mechanical Engineering',
    'Civil Engineering',
    'Other',
  ],
  BE: [
    'Computer Science and Engineering',
    'Information Technology',
    'Electronics and Communication Engineering',
    'Electrical Engineering',
    'Mechanical Engineering',
    'Civil Engineering',
    'Other',
  ],
  BSc: [
    'Computer Science',
    'Information Technology',
    'Mathematics',
    'Physics',
    'Chemistry',
    'Statistics',
    'Biotechnology',
    'Other',
  ],
  BCA: ['Computer Applications', 'Other'],
  BBA: ['Business Administration', 'Finance', 'Marketing', 'Human Resources', 'Other'],
  BCom: ['Accounting', 'Finance', 'Commerce', 'Other'],
  BA: ['Economics', 'English', 'Psychology', 'Political Science', 'Other'],
  MSc: ['Computer Science', 'Data Science', 'Mathematics', 'Physics', 'Other'],
  MCA: ['Computer Applications', 'Software Engineering', 'Other'],
  MBA: ['Finance', 'Marketing', 'Human Resources', 'Operations', 'Business Analytics', 'Other'],
  Other: ['Other'],
}

const PLATFORMS = {
  linkedin: 'LinkedIn',
  naukri: 'Naukri',
  indeed: 'Indeed',
  google: 'Google',
}

function platformUrl(platform, query, location = '') {
  const params = new URLSearchParams({ platform, q: query.trim(), location: location.trim() })
  return `/api/redirect?${params}`
}

async function apiRequest(url, options = {}) {
  const token = sessionStorage.getItem('talentroute_token')

  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(data.detail || data.message || `Request failed (${response.status})`)
  }

  return data
}

function WorkspaceHeader({ page, user }) {
  const tabs = [
    { id: 'career-prediction', label: 'Career Prediction', icon: '✳' },
    { id: 'hunt-jobs', label: 'Hunt Jobs', icon: '↗' },
    { id: 'logout', label: 'Logout', icon: '↪' },
  ]

  return (
    <header className="workspace-header">
      <a className="brand" href="#/dashboard">
        <span className="brand-mark" aria-hidden="true">
          <i /><i /><i /><i />
        </span>
        <span>Talent<span className="brand-accent">Route</span></span>
      </a>

      <nav className="workspace-tabs" aria-label="Dashboard navigation">
        {tabs.map((tab) => (
          <a
            key={tab.id}
            href={`#/${tab.id}`}
            className={page === tab.id ? 'workspace-tab active' : 'workspace-tab'}
          >
            <span aria-hidden="true">{tab.icon}</span>
            {tab.label}
          </a>
        ))}
      </nav>

      <div className="workspace-user">
        <span className="user-avatar">
          {(user?.name || user?.email || 'U').charAt(0).toUpperCase()}
        </span>
        <span className="workspace-user-name">{user?.name || 'Your profile'}</span>
      </div>
    </header>
  )
}

function CareerPrediction() {
  const [course, setCourse] = useState('BTech')
  const [branch, setBranch] = useState('')
  const [technicalSkills, setTechnicalSkills] = useState('')
  const [softSkills, setSoftSkills] = useState('')
  const [toolsCertifications, setToolsCertifications] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const data = await apiRequest('/api/career/predict', {
        method: 'POST',
        body: JSON.stringify({
          graduation_course: course,
          branch,
          technical_skills: technicalSkills
            .split(',')
            .map((skill) => skill.trim())
            .filter(Boolean),
          soft_skills: softSkills
            .split(',')
            .map((skill) => skill.trim())
            .filter(Boolean),
          tools_certifications: toolsCertifications
            .split(',')
            .map((tool) => tool.trim())
            .filter(Boolean),
        }),
      })

      setResult(data)
    } catch (err) {
      setError(err.message || 'Unable to generate your career prediction.')
    } finally {
      setLoading(false)
    }
  }

  const branches = COURSE_BRANCHES[course] || ['Other']

  return (
    <section className="workspace-content">
      <div className="workspace-heading">
        <span className="section-kicker">YOUR NEXT CHAPTER</span>
        <h1>Discover your <span>career path.</span></h1>
        <p>Tell us what you have studied and what you can do. We'll help you explore possible career directions.</p>
      </div>

      <div className="workspace-grid">
        <form className="workspace-panel prediction-form" onSubmit={handleSubmit}>
          <div className="panel-heading">
            <span className="panel-icon">✳</span>
            <div>
              <h2>Your academic profile</h2>
              <p>Start with your graduation details.</p>
            </div>
          </div>

          <label>
            Graduation course
            <select
              value={course}
              onChange={(event) => {
                setCourse(event.target.value)
                setBranch('')
              }}
              required
            >
              {Object.keys(COURSE_BRANCHES).map((item) => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </label>

          <label>
            Branch / Specialisation
            <select value={branch} onChange={(event) => setBranch(event.target.value)} required>
              <option value="">Select your branch</option>
              {branches.map((item) => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </label>

          <label>
            Technical skills
            <textarea
              value={technicalSkills}
              onChange={(event) => setTechnicalSkills(event.target.value)}
              placeholder="Example: Python, Java, SQL, Machine Learning"
              rows={3}
              required
            />
            <small>Separate skills with commas. Use skills recognized by the model.</small>
          </label>

          <label>
            Soft skills
            <textarea
              value={softSkills}
              onChange={(event) => setSoftSkills(event.target.value)}
              placeholder="Example: Communication, Teamwork, Problem Solving"
              rows={3}
              required
            />
            <small>Separate skills with commas.</small>
          </label>

          <label>
            Tools &amp; certifications
            <textarea
              value={toolsCertifications}
              onChange={(event) => setToolsCertifications(event.target.value)}
              placeholder="Example: Git, AWS, React"
              rows={3}
            />
            <small>Separate tools and certifications with commas.</small>
          </label>

          <button className="button button-dark workspace-submit" disabled={loading}>
            {loading ? 'Analysing your profile...' : 'Predict my career'}
            <span aria-hidden="true">↗</span>
          </button>
        </form>

        <section className="workspace-panel prediction-output" aria-live="polite">
          <span className="section-kicker">YOUR CAREER INSIGHT</span>
          {!result && !loading && !error && (
            <div className="output-placeholder">
              <span className="output-star">✳</span>
              <h2>Your next step starts here.</h2>
              <p>Your career prediction will appear in this space after you submit your profile.</p>
            </div>
          )}

          {loading && (
            <div className="output-loading">
              <div className="reveal-loader"><i /><i /><i /></div>
              <h2>Finding your direction...</h2>
              <p>Connecting your education and skills to possible career paths.</p>
            </div>
          )}

          {error && <p className="workspace-error" role="alert">{error}</p>}

          {result && (
            <div className="prediction-result reveal-result">
              <span className="result-label">YOUR RECOMMENDED CAREER</span>
              <h2>{result.career || result.predicted_career || result.recommended_career || 'Career prediction ready'}</h2>
              <p>{result.explanation || result.description || result.message || 'Your career analysis has been completed.'}</p>

              {result.unrecognized_skills?.length > 0 && (
                <p className="prediction-warning">
                  Not used by the model: {result.unrecognized_skills.join(', ')}.
                </p>
              )}

              {result.industry_domain && (
                <div className="prediction-industry">
                  <span>Suggested industry</span>
                  <strong>{result.industry_domain}</strong>
                </div>
              )}

              {(result.alternatives || result.alternative_careers || []).length > 0 && (
                <div className="result-list">
                  <h3>Other paths to explore</h3>
                  {(result.alternatives || result.alternative_careers).map((item, index) => (
                    <span key={index}>{typeof item === 'string' ? item : item.name}</span>
                  ))}
                </div>
              )}

              <a className="button button-dark result-action" href={`#/hunt-jobs?goal=${encodeURIComponent(result.career || result.predicted_career || '')}`}>
                Check matching jobs <span aria-hidden="true">↗</span>
              </a>

              {(result.career || result.predicted_career) && (
                <div className="platform-links">
                  <span>Or open directly on:</span>
                  {Object.entries(PLATFORMS).map(([id, name]) => (
                    <a key={id} href={platformUrl(id, result.career || result.predicted_career)} target="_blank" rel="noreferrer">
                      {name} ↗
                    </a>
                  ))}
                </div>
              )}
            </div>
          )}
        </section>
      </div>
    </section>
  )
}

function HuntJobs() {
  const searchParams = new URLSearchParams(window.location.hash.split('?')[1] || '')
  const initialGoal = searchParams.get('goal') || ''
  const initialLocation = searchParams.get('location') || ''
  const [careerGoal, setCareerGoal] = useState(initialGoal)
  const [location, setLocation] = useState(initialLocation)
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [searched, setSearched] = useState(false)
  const [platform, setPlatform] = useState('linkedin')

  function handleRedirect(event) {
    event.preventDefault()
    if (!careerGoal.trim()) return
    window.location.assign(platformUrl(platform, careerGoal, location))
  }

  async function handleSearch() {
    if (!careerGoal.trim() || !location.trim()) return

    setLoading(true)
    setError('')
    setSearched(true)
    setJobs([])

    try {
      const params = new URLSearchParams({
        role: careerGoal.trim(),
        location: location.trim(),
      })
      const data = await apiRequest(`/api/jobs/search?${params}`)
      setJobs(Array.isArray(data) ? data : data.jobs || data.recommendations || [])
    } catch (err) {
      setError(err.message || 'Unable to fetch jobs right now.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="workspace-content">
      <div className="workspace-heading">
        <span className="section-kicker">YOUR NEXT OPPORTUNITY</span>
        <h1>Ready to <span>hunt jobs?</span></h1>
        <p>Search for internships and entry-level opportunities related to your career goal.</p>
      </div>

      <form className="job-search-panel" onSubmit={handleRedirect}>
        <div className="job-search-controls">
          <label className="job-search-field" htmlFor="career-goal">
            What career are you looking for?
            <input
              id="career-goal"
              value={careerGoal}
              onChange={(event) => setCareerGoal(event.target.value)}
              placeholder="Example: Python Developer, Data Analyst, AI/ML Engineer"
              required
            />
          </label>
          <label className="job-search-field" htmlFor="job-location">
            Location
            <input
              id="job-location"
              value={location}
              onChange={(event) => setLocation(event.target.value)}
              placeholder="Example: Bhubaneswar"
            />
          </label>
          <label className="job-search-field" htmlFor="job-platform">
            Platform
            <select id="job-platform" value={platform} onChange={(event) => setPlatform(event.target.value)}>
              {Object.entries(PLATFORMS).map(([id, name]) => (
                <option key={id} value={id}>{name}</option>
              ))}
            </select>
          </label>
          <button className="button button-dark">
            Search on {PLATFORMS[platform]} <span>↗</span>
          </button>
        </div>
        <button type="button" className="search-here" onClick={handleSearch} disabled={loading || !careerGoal.trim() || !location.trim()}>
          {loading ? 'Searching...' : 'Or show results here (needs location)'}
        </button>
      </form>

      <div className="jobs-section">
        <div className="jobs-section-heading">
          <div>
            <span className="section-kicker">OPPORTUNITIES FOR YOU</span>
            <h2>{searched ? 'Search results' : 'Your job matches will appear here'}</h2>
          </div>
          {jobs.length > 0 && <span className="jobs-count">{jobs.length} opportunities</span>}
        </div>

        {loading && <div className="jobs-empty"><div className="reveal-loader"><i /><i /><i /></div><p>Looking for opportunities...</p></div>}
        {error && <p className="workspace-error" role="alert">{error}</p>}

        {!loading && searched && !error && jobs.length === 0 && (
          <div className="jobs-empty">
            <span>⌕</span>
            <h3>No matching jobs found yet.</h3>
            <p>Try a different career title or search again later.</p>
          </div>
        )}

        {!loading && jobs.length > 0 && (
          <div className="job-list">
            {jobs.map((job, index) => (
              <article className="job-card" key={job.id || job.url || index}>
                <div className="job-card-main">
                  <span className="job-company-mark">{(job.company || job.company_name || 'J').charAt(0).toUpperCase()}</span>
                  <div>
                    <h3>{job.title || job.job_title || 'Opportunity'}</h3>
                    <p>{job.company || job.company_name || 'Company not specified'}</p>
                    <div className="job-meta">
                      <span>⌖ {job.location || 'Location not specified'}</span>
                      {job.experience && <span>◷ {job.experience}</span>}
                      {job.salary && <span>₹ {job.salary}</span>}
                    </div>
                  </div>
                </div>
                <a
                  className="job-apply-link"
                  href={job.apply_url || job.url || job.link || '#'}
                  target="_blank"
                  rel="noreferrer"
                >
                  View opportunity ↗
                </a>
                {Array.isArray(job.skills) && job.skills.length > 0 && (
                  <div className="job-skills">
                    {job.skills.map((skill) => <span key={skill}>{skill}</span>)}
                  </div>
                )}
              </article>
            ))}
          </div>
        )}
      </div>
    </section>
  )
}

function LogoutPage({ onLogout }) {
  return (
    <section className="logout-screen">
      <span className="logout-symbol">↪</span>
      <span className="section-kicker">UNTIL NEXT TIME</span>
      <h1>Ready to head <span>out?</span></h1>
      <p>Your progress is tied to your account. You can come back whenever you're ready for your next step.</p>
      <div className="logout-actions">
        <button className="button button-dark" onClick={onLogout}>Yes, log me out</button>
        <a className="text-link" href="#/dashboard">Stay here <span>→</span></a>
      </div>
    </section>
  )
}

export default function DashboardPage({ page, user, onLogout }) {
  return (
    <div className="workspace">
      <WorkspaceHeader page={page} user={user} />
      {page === 'career-prediction' && <CareerPrediction />}
      {page === 'hunt-jobs' && <HuntJobs />}
      {page === 'logout' && <LogoutPage onLogout={onLogout} />}
      {page === 'dashboard' && (
        <section className="workspace-content dashboard-welcome">
          <span className="section-kicker">YOUR TALENTROUTE WORKSPACE</span>
          <h1>A good place to begin<span>.</span></h1>
          <p>Choose a starting point. Discover a career direction or find opportunities that match your goals.</p>
          <div className="dashboard-shortcuts">
            <a href="#/career-prediction" className="shortcut-card">
              <span>✳</span><h2>Career Prediction</h2>
              <p>Explore career paths based on your education and skills.</p>
              <b>Discover your path ↗</b>
            </a>
            <a href="#/hunt-jobs" className="shortcut-card">
              <span>⌕</span><h2>Hunt Jobs</h2>
              <p>Search for internships and jobs related to your career goal.</p>
              <b>Find opportunities ↗</b>
            </a>
          </div>
        </section>
      )}
    </div>
  )
}

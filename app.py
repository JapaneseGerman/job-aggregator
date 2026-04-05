from fastapi import FastAPI, Depends, Query, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
from datetime import datetime
from threading import Thread
import time
import json

from database import engine, get_db, SessionLocal
from models import Base, Job, Favorite
from parser import update_jobs

# Создаем таблицы
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Job Aggregator - Find Jobs in Japan")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Фоновая задача для обновления вакансий каждые 30 минут
def run_periodic_updates():
    while True:
        time.sleep(1800)
        try:
            db = SessionLocal()
            print("🔄 Auto-updating jobs...")
            update_jobs(db)
            db.close()
        except Exception as e:
            print(f"❌ Auto-update error: {e}")

background_thread = Thread(target=run_periodic_updates, daemon=True)

@app.on_event("startup")
async def startup_event():
    db = SessionLocal()
    try:
        count = db.query(Job).count()
        if count == 0:
            print("📊 No jobs found, adding initial data...")
            update_jobs(db)
        else:
            print(f"✅ Database already has {count} jobs")
        background_thread.start()
        print("🔄 Auto-update thread started (every 30 minutes)")
    finally:
        db.close()

# Модели для API
class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    location: Optional[str]
    salary: Optional[str]
    description: Optional[str]
    url: str
    source: str
    experience_level: Optional[str] = "Not specified"
    language_requirement: Optional[str] = "Japanese (preferred)"
    
    model_config = {"from_attributes": True}

class FavoriteRequest(BaseModel):
    job_id: int
    user_id: str = "default_user"

# Мультиязычный HTML
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rothermel Job Aggregator - Find Jobs in Japan</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        :root {
            --yellow: #FFD700;
            --gold: #F5C518;
            --dark: #2D2D2D;
            --black: #1A1A1A;
            --light: #FFF8E7;
            --gray: #4A4A4A;
        }
        
        body {
            --bg-color: var(--light);
            --text-color: var(--black);
            --card-bg: white;
            --border-color: #E5E5E5;
            --header-bg: linear-gradient(135deg, var(--yellow) 0%, var(--gold) 100%);
            --header-text: var(--black);
            --filter-bg: white;
            --job-title-color: var(--dark);
        }
        
        body.dark {
            --bg-color: var(--black);
            --text-color: var(--yellow);
            --card-bg: #2A2A2A;
            --border-color: #3A3A3A;
            --header-bg: linear-gradient(135deg, #3A3A3A 0%, #1A1A1A 100%);
            --header-text: var(--yellow);
            --filter-bg: #2A2A2A;
            --job-title-color: var(--yellow);
        }
        
        body {
            background: var(--bg-color);
            color: var(--text-color);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            min-height: 100vh;
            transition: all 0.3s ease;
        }
        
        /* Language and theme switches */
        .controls {
            position: fixed;
            top: 20px;
            right: 20px;
            display: flex;
            gap: 10px;
            z-index: 1000;
        }
        
        .lang-switch, .theme-switch {
            background: var(--card-bg);
            border: 2px solid var(--yellow);
            border-radius: 30px;
            padding: 8px 16px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s;
        }
        
        .lang-switch:hover, .theme-switch:hover {
            background: var(--yellow);
            color: var(--black);
        }
        
        .theme-switch {
            background: var(--card-bg);
            color: var(--text-color);
        }
        
        .header {
            background: var(--header-bg);
            color: var(--header-text);
            padding: 40px 20px;
            text-align: center;
            border-bottom: 4px solid var(--yellow);
        }
        
        .badger-icon {
            font-size: 4em;
            filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.2));
        }
        
        .header h1 {
            font-size: 2.5em;
            margin: 10px 0;
        }
        
        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .filters {
            background: var(--filter-bg);
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border: 1px solid var(--yellow);
        }
        
        .filter-group {
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }
        
        .filter-group input, .filter-group select {
            padding: 12px 15px;
            border: 2px solid var(--border-color);
            border-radius: 10px;
            font-size: 14px;
            flex: 1;
            min-width: 150px;
            background: var(--card-bg);
            color: var(--text-color);
        }
        
        .filter-group button {
            background: linear-gradient(135deg, var(--yellow), var(--gold));
            color: var(--black);
            border: none;
            padding: 12px 25px;
            border-radius: 10px;
            cursor: pointer;
            font-weight: bold;
        }
        
        .filter-group button:hover {
            transform: scale(1.02);
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        }
        
        .jobs-count {
            margin-bottom: 15px;
            font-weight: bold;
        }
        
        .jobs-grid {
            display: grid;
            gap: 20px;
        }
        
        .job-card {
            background: var(--card-bg);
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            transition: transform 0.2s;
            border-left: 4px solid var(--yellow);
        }
        
        .job-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 5px 20px rgba(0,0,0,0.15);
        }
        
        .job-title {
            font-size: 1.2em;
            font-weight: bold;
            color: var(--job-title-color);
            margin-bottom: 8px;
        }
        
        .job-company {
            font-weight: 600;
            margin-bottom: 8px;
        }
        
        .job-details {
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
            margin-bottom: 12px;
            font-size: 0.9em;
        }
        
        .job-salary {
            color: var(--gold);
            font-weight: bold;
        }
        
        .job-experience {
            background: var(--yellow);
            color: var(--black);
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.8em;
        }
        
        .job-language {
            background: var(--dark);
            color: var(--yellow);
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.8em;
        }
        
        .job-description {
            font-size: 0.9em;
            line-height: 1.5;
            margin-bottom: 15px;
        }
        
        .job-actions {
            display: flex;
            gap: 10px;
        }
        
        .btn-favorite {
            background: var(--yellow);
            color: var(--black);
            border: none;
            padding: 8px 16px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
            font-weight: bold;
        }
        
        .btn-apply {
            background: var(--dark);
            color: var(--yellow);
            border: none;
            padding: 8px 16px;
            border-radius: 8px;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            font-size: 14px;
        }
        
        .loading {
            text-align: center;
            padding: 50px;
        }
        
        .favorites-section {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid var(--yellow);
        }
        
        .favorites-section h2 {
            margin-bottom: 15px;
        }
        
        .footer {
            text-align: center;
            padding: 30px;
            background: var(--dark);
            color: var(--yellow);
            margin-top: 40px;
        }
        
        .update-badge {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: var(--yellow);
            color: var(--black);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
            z-index: 1000;
        }
        
        @media (max-width: 768px) {
            .filter-group {
                flex-direction: column;
            }
            .job-details {
                flex-direction: column;
                gap: 8px;
            }
            .controls {
                top: 10px;
                right: 10px;
            }
        }
    </style>
</head>
<body>
    <div class="controls">
        <button class="lang-switch" onclick="switchLanguage()">🇯🇵 日本語</button>
        <button class="theme-switch" onclick="toggleTheme()">🌙</button>
    </div>
    
    <div class="header">
        <div class="badger-icon">🦡</div>
        <h1 id="site-title">Rothermel Job Aggregator</h1>
        <p id="site-subtitle">Find your dream job in Japan</p>
    </div>
    
    <div class="container">
        <div class="filters">
            <div class="filter-group">
                <input type="text" id="search" placeholder="🔎 Job title or company...">
                <input type="text" id="location" placeholder="📍 Location (Tokyo, Osaka...)">
                <input type="number" id="minSalary" placeholder="💰 Min salary (JPY)">
                <select id="experience">
                    <option value="">🎓 Experience level</option>
                    <option value="Entry / Junior">Entry / Junior</option>
                    <option value="Mid-Level">Mid-Level</option>
                    <option value="Senior">Senior</option>
                    <option value="Lead / Manager">Lead / Manager</option>
                </select>
                <select id="language">
                    <option value="">🌐 Language</option>
                    <option value="English Only">English Only</option>
                    <option value="日本語">日本語 (N1/N2)</option>
                    <option value="Bilingual">Bilingual</option>
                </select>
                <button onclick="searchJobs()" id="search-btn">Search Jobs</button>
            </div>
        </div>
        
        <div class="jobs-count" id="jobsCount">Loading jobs...</div>
        <div class="jobs-grid" id="jobsList"></div>
        
        <div class="favorites-section" id="favoritesSection" style="display: none;">
            <h2 id="saved-title">⭐ Saved Jobs</h2>
            <div class="jobs-grid" id="favoritesList"></div>
        </div>
    </div>
    
    <div class="footer">
        <p>✨ Created by <strong>ROMAN ROTHERMEL</strong> | Job Aggregator ✨</p>
    </div>
    
    <div class="update-badge" id="updateBadge">
        🔄 Auto-updates every 30 minutes
    </div>
    
    <script>
        // Language translations
        const translations = {
            en: {
                title: "Rothermel Job Aggregator",
                subtitle: "Find your dream job in Japan",
                search_placeholder: "🔎 Job title or company...",
                location_placeholder: "📍 Location (Tokyo, Osaka...)",
                salary_placeholder: "💰 Min salary (JPY)",
                experience: "🎓 Experience level",
                language: "🌐 Language",
                search_btn: "Search Jobs",
                saved: "⭐ Saved Jobs",
                update: "🔄 Auto-updates every 30 minutes",
                footer: "✨ Created by ROMAN ROTHERMEL | Job Aggregator ✨",
                save: "Save",
                saved_text: "Saved",
                apply: "Apply →",
                no_jobs: "No jobs found. Try different search criteria.",
                loading: "Loading jobs..."
            },
            ja: {
                title: "ロテルメル求人アグリゲーター",
                subtitle: "日本で夢の仕事を見つけよう",
                search_placeholder: "🔎 職種・会社名を検索...",
                location_placeholder: "📍 勤務地 (東京、大阪...)",
                salary_placeholder: "💰 最低年収 (JPY)",
                experience: "🎓 経験レベル",
                language: "🌐 言語",
                search_btn: "検索",
                saved: "⭐ 保存した求人",
                update: "🔄 30分ごとに自動更新",
                footer: "✨ Created by ROMAN ROTHERMEL | 求人アグリゲーター ✨",
                save: "保存",
                saved_text: "保存済み",
                apply: "応募する →",
                no_jobs: "求人が見つかりません。検索条件を変えてみてください。",
                loading: "求人を読み込み中..."
            }
        };
        
        let currentLang = localStorage.getItem('language') || 'en';
        let favorites = new Set();
        
        function switchLanguage() {
            currentLang = currentLang === 'en' ? 'ja' : 'en';
            localStorage.setItem('language', currentLang);
            updateUILanguage();
            loadJobs();
            loadFavorites();
        }
        
        function updateUILanguage() {
            const t = translations[currentLang];
            document.getElementById('site-title').textContent = t.title;
            document.getElementById('site-subtitle').textContent = t.subtitle;
            document.getElementById('search').placeholder = t.search_placeholder;
            document.getElementById('location').placeholder = t.location_placeholder;
            document.getElementById('minSalary').placeholder = t.salary_placeholder;
            document.querySelector('#experience option:first-child').textContent = t.experience;
            document.querySelector('#language option:first-child').textContent = t.language;
            document.getElementById('search-btn').textContent = t.search_btn;
            document.getElementById('saved-title').textContent = t.saved;
            document.getElementById('updateBadge').innerHTML = t.update;
            document.querySelector('.footer p').innerHTML = t.footer;
        }
        
        function toggleTheme() {
            document.body.classList.toggle('dark');
            const theme = document.body.classList.contains('dark') ? 'dark' : 'light';
            localStorage.setItem('theme', theme);
            const themeBtn = document.querySelector('.theme-switch');
            themeBtn.textContent = theme === 'dark' ? '☀️' : '🌙';
        }
        
        // Load saved theme
        const savedTheme = localStorage.getItem('theme');
        if (savedTheme === 'dark') {
            document.body.classList.add('dark');
            document.querySelector('.theme-switch').textContent = '☀️';
        }
        
        // Load saved language
        updateUILanguage();
        
        async function loadJobs() {
            const search = document.getElementById('search').value;
            const location = document.getElementById('location').value;
            const minSalary = document.getElementById('minSalary').value;
            const experience = document.getElementById('experience').value;
            const language = document.getElementById('language').value;
            
            let url = '/api/jobs?limit=100';
            if (search) url += `&search=${encodeURIComponent(search)}`;
            if (location) url += `&location=${encodeURIComponent(location)}`;
            if (minSalary) url += `&min_salary=${minSalary}`;
            if (experience) url += `&experience=${experience}`;
            if (language) url += `&language=${language}`;
            
            try {
                const response = await fetch(url);
                const jobs = await response.json();
                
                const t = translations[currentLang];
                document.getElementById('jobsCount').innerHTML = `📊 ${jobs.length} ${currentLang === 'en' ? 'jobs found' : '件の求人が見つかりました'}`;
                
                const jobsList = document.getElementById('jobsList');
                jobsList.innerHTML = '';
                
                if (jobs.length === 0) {
                    jobsList.innerHTML = `<div class="loading">${t.no_jobs}</div>`;
                    return;
                }
                
                jobs.forEach(job => {
                    const jobCard = createJobCard(job);
                    jobsList.appendChild(jobCard);
                });
            } catch (error) {
                console.error('Error:', error);
            }
        }
        
        function createJobCard(job) {
            const div = document.createElement('div');
            div.className = 'job-card';
            const t = translations[currentLang];
            const isSaved = favorites.has(job.id);
            
            div.innerHTML = `
                <div class="job-title">${escapeHtml(job.title)}</div>
                <div class="job-company">🏢 ${escapeHtml(job.company)}</div>
                <div class="job-details">
                    <span>📍 ${escapeHtml(job.location || 'Not specified')}</span>
                    <span class="job-salary">💰 ${escapeHtml(job.salary || 'Negotiable')}</span>
                    <span class="job-experience">🎓 ${escapeHtml(job.experience_level || 'Not specified')}</span>
                    <span class="job-language">🌐 ${escapeHtml(job.language_requirement || 'Japanese (preferred)')}</span>
                </div>
                <div class="job-description">${escapeHtml((job.description || '').substring(0, 200))}...</div>
                <div class="job-actions">
                    <button class="btn-favorite" onclick="toggleFavorite(${job.id})">
                        ${isSaved ? '⭐ ' + t.saved_text : '☆ ' + t.save}
                    </button>
                    <a href="${job.url}" target="_blank" class="btn-apply">${t.apply}</a>
                </div>
            `;
            return div;
        }
        
        async function toggleFavorite(jobId) {
            const t = translations[currentLang];
            if (favorites.has(jobId)) {
                await fetch(`/api/favorites/${jobId}`, { method: 'DELETE' });
                favorites.delete(jobId);
            } else {
                await fetch('/api/favorites', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ job_id: jobId })
                });
                favorites.add(jobId);
            }
            loadJobs();
            loadFavorites();
        }
        
        async function loadFavorites() {
            try {
                const response = await fetch('/api/favorites');
                const jobs = await response.json();
                
                const section = document.getElementById('favoritesSection');
                const list = document.getElementById('favoritesList');
                
                if (jobs.length > 0) {
                    section.style.display = 'block';
                    list.innerHTML = '';
                    jobs.forEach(job => {
                        const jobCard = createJobCard(job);
                        list.appendChild(jobCard);
                        favorites.add(job.id);
                    });
                } else {
                    section.style.display = 'none';
                }
            } catch (error) {
                console.error('Error:', error);
            }
        }
        
        function searchJobs() {
            loadJobs();
        }
        
        function escapeHtml(text) {
            if (!text) return '';
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        // Initial load
        loadJobs();
        loadFavorites();
        
        // Auto-refresh every 5 minutes
        setInterval(() => {
            loadJobs();
            loadFavorites();
        }, 300000);
    </script>
</body>
</html>
"""

# API эндпоинты
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Job Aggregator"}
@app.get("/")
async def home():
    return HTMLResponse(content=HTML_PAGE)

@app.get("/api/jobs")
async def get_jobs(
    db: Session = Depends(get_db),
    search: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    min_salary: Optional[int] = Query(None),
    experience: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=200)
):
    query = db.query(Job).filter(Job.is_active == True)
    
    if search:
        query = query.filter(
            (Job.title.contains(search)) | (Job.company.contains(search))
        )
    if location:
        query = query.filter(Job.location.contains(location))
    if min_salary:
        query = query.filter(Job.salary_min >= min_salary)
    if experience:
        query = query.filter(Job.experience_level == experience)
    if language:
        query = query.filter(Job.language_requirement.contains(language))
    
    jobs = query.limit(limit).all()
    return jobs

@app.get("/api/jobs/{job_id}")
async def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@app.post("/api/favorites")
async def add_favorite(fav: FavoriteRequest, db: Session = Depends(get_db)):
    existing = db.query(Favorite).filter(
        Favorite.job_id == fav.job_id,
        Favorite.user_id == fav.user_id
    ).first()
    if existing:
        return {"message": "Already in favorites"}
    favorite = Favorite(job_id=fav.job_id, user_id=fav.user_id)
    db.add(favorite)
    db.commit()
    return {"message": "Added to favorites"}

@app.get("/api/favorites")
async def get_favorites(user_id: str = "default_user", db: Session = Depends(get_db)):
    favorites = db.query(Favorite).filter(Favorite.user_id == user_id).all()
    job_ids = [f.job_id for f in favorites]
    jobs = db.query(Job).filter(Job.id.in_(job_ids)).all() if job_ids else []
    return jobs

@app.delete("/api/favorites/{job_id}")
async def remove_favorite(job_id: int, user_id: str = "default_user", db: Session = Depends(get_db)):
    favorite = db.query(Favorite).filter(
        Favorite.job_id == job_id,
        Favorite.user_id == user_id
    ).first()
    if favorite:
        db.delete(favorite)
        db.commit()
        return {"message": "Removed from favorites"}
    raise HTTPException(status_code=404, detail="Not found")

@app.post("/api/update-jobs")
async def trigger_update(db: Session = Depends(get_db)):
    update_jobs(db)
    return {"message": "Jobs updated"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
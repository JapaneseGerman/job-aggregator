import requests
import random
from datetime import datetime
from typing import List, Dict
import re
from bs4 import BeautifulSoup

def parse_salary(text: str) -> tuple:
    """Извлечение зарплаты из текста"""
    if not text:
        return None, None, None
    
    # Убираем символы валют и пробелы
    clean_text = text.replace('¥', '').replace(',', '').replace(' ', '')
    
    # Ищем числа
    numbers = re.findall(r'(\d+)', clean_text)
    
    if len(numbers) >= 2:
        min_sal = float(numbers[0])
        max_sal = float(numbers[1])
        return f"{int(min_sal):,} - {int(max_sal):,}", min_sal, max_sal
    elif len(numbers) == 1:
        sal = float(numbers[0])
        return f"{int(sal):,}", sal, sal
    
    return None, None, None

def get_experience_level(title: str, description: str) -> str:
    """Определение уровня опыта"""
    text = (title + " " + description).lower()
    if any(word in text for word in ['junior', 'entry', '初級', '新人', 'intern']):
        return "Entry / Junior"
    elif any(word in text for word in ['senior', 'リード', '主任', 'lead']):
        return "Senior"
    elif any(word in text for word in ['manager', 'マネージャー', 'director']):
        return "Lead / Manager"
    else:
        return "Mid-Level"

def get_language_requirement(description: str) -> str:
    """Определение языковых требований"""
    text = description.lower()
    if 'japanese' in text and 'english' in text:
        return "Bilingual (日本語 + English)"
    elif 'english' in text:
        return "English Only"
    else:
        return "日本語 (N1/N2 preferred)"

def scrape_wantedly() -> List[Dict]:
    """Парсинг вакансий с Wantedly (публичный API)"""
    jobs = []
    try:
        # Wantedly публичный API (без ключа)
        url = "https://www.wantedly.com/api/v1/projects?limit=30"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        data = response.json()
        
        for project in data.get('data', []):
            job = {
                "title": project.get('title', '')[:100],
                "company": project.get('company', {}).get('name', '')[:50],
                "location": project.get('location', 'Tokyo'),
                "salary": project.get('salary_range', 'Negotiable'),
                "description": project.get('description', '')[:500],
                "url": f"https://www.wantedly.com/projects/{project.get('id')}",
                "source": "Wantedly"
            }
            jobs.append(job)
        print(f"✅ Wantedly: {len(jobs)} jobs")
    except Exception as e:
        print(f"⚠️ Wantedly error: {e}")
    
    return jobs

def scrape_indeed_rss() -> List[Dict]:
    """Парсинг вакансий с Indeed RSS"""
    jobs = []
    try:
        keywords = ['python', 'developer', 'engineer', 'software']
        for keyword in keywords:
            url = f"https://rss.indeed.com/rss?q={keyword}+developer&l=Tokyo"
            response = requests.get(url, timeout=15)
            soup = BeautifulSoup(response.content, 'xml')
            
            for item in soup.find_all('item')[:10]:
                title = item.find('title').text if item.find('title') else ''
                description = item.find('description').text if item.find('description') else ''
                link = item.find('link').text if item.find('link') else ''
                
                # Извлекаем компанию из заголовка
                company_match = re.search(r'at\s+(.+?)(?:\s|-|$)', title)
                company = company_match.group(1) if company_match else 'Unknown Company'
                
                job = {
                    "title": title[:100],
                    "company": company[:50],
                    "location": "Tokyo",
                    "salary": "Negotiable",
                    "description": description[:500],
                    "url": link,
                    "source": "Indeed"
                }
                jobs.append(job)
        print(f"✅ Indeed: {len(jobs)} jobs")
    except Exception as e:
        print(f"⚠️ Indeed error: {e}")
    
    return jobs

def generate_mock_jobs() -> List[Dict]:
    """Генерация демо-вакансий (если API не работают)"""
    companies = [
        "Rakuten", "LINE", "Mercari", "PayPay", "SmartHR", "Google Japan",
        "Amazon Japan", "Microsoft Japan", "Sony", "Toyota", "SoftBank"
    ]
    
    locations = ["Tokyo, Shibuya", "Tokyo, Shinjuku", "Osaka, Umeda", "Fukuoka, Tenjin"]
    
    titles = [
        "Python Developer", "Software Engineer", "Backend Engineer",
        "Full Stack Developer", "DevOps Engineer", "Data Scientist"
    ]
    
    jobs = []
    for i in range(30):
        job = {
            "title": random.choice(titles),
            "company": random.choice(companies),
            "location": random.choice(locations),
            "salary": "¥5,000,000 - ¥8,000,000",
            "description": "Great opportunity to work with modern technologies. International team, flexible hours.",
            "url": f"https://example.com/job/{i}",
            "source": "Job Board"
        }
        jobs.append(job)
    
    print(f"✅ Generated {len(jobs)} mock jobs")
    return jobs

def scrape_all_sources() -> List[Dict]:
    """Сбор вакансий со всех источников"""
    all_jobs = []
    
    print("📊 Scraping Wantedly...")
    wantedly_jobs = scrape_wantedly()
    if wantedly_jobs:
        all_jobs.extend(wantedly_jobs)
        print(f"   ✅ Got {len(wantedly_jobs)} jobs from Wantedly")
    else:
        print("   ⚠️ Wantedly returned no jobs")
    
    print("📊 Scraping Indeed RSS...")
    indeed_jobs = scrape_indeed_rss()
    if indeed_jobs:
        all_jobs.extend(indeed_jobs)
        print(f"   ✅ Got {len(indeed_jobs)} jobs from Indeed")
    else:
        print("   ⚠️ Indeed returned no jobs")
    
    # Если реальных вакансий нет - используем улучшенные мок-данные с реальными ссылками
    if len(all_jobs) < 10:
        print("📊 Generating realistic demo jobs with real company links...")
        all_jobs.extend(generate_realistic_jobs_with_links())
    
    # Удаляем дубликаты
    seen = set()
    unique_jobs = []
    for job in all_jobs:
        key = f"{job['title']}_{job['company']}"
        if key not in seen:
            seen.add(key)
            unique_jobs.append(job)
    
    print(f"✅ Total: {len(unique_jobs)} unique jobs")
    return unique_jobs

def generate_realistic_jobs_with_links() -> List[Dict]:
    """Генерация демо-вакансий с реальными ссылками на компании"""
    
    real_companies = [
        {"name": "Rakuten", "url": "https://rakuten.careers"},
        {"name": "LINE", "url": "https://career.linecorp.com"},
        {"name": "Mercari", "url": "https://careers.mercari.com"},
        {"name": "PayPay", "url": "https://about.paypay.co.jp/careers"},
        {"name": "SmartHR", "url": "https://smarthr.jp/careers"},
        {"name": "Google Japan", "url": "https://careers.google.com/locations/tokyo"},
        {"name": "Amazon Japan", "url": "https://amazon.jobs/en/locations/tokyo-japan"},
        {"name": "Microsoft Japan", "url": "https://careers.microsoft.com/locations/japan"},
        {"name": "Sony", "url": "https://www.sony.com/en/SonyInfo/Careers"},
        {"name": "Toyota", "url": "https://toyota.roleplayer.com"},
    ]
    
    titles = [
        "Senior Python Developer", "Software Engineer", "Backend Engineer",
        "Full Stack Developer", "DevOps Engineer", "Data Scientist"
    ]
    
    jobs = []
    for i, company in enumerate(real_companies):
        job = {
            "title": titles[i % len(titles)],
            "company": company["name"],
            "location": "Tokyo",
            "salary": "¥6,000,000 - ¥9,000,000",
            "description": f"We are looking for an experienced engineer to join our team in Tokyo. Great benefits and work-life balance.",
            "url": company["url"],
            "source": company["name"]
        }
        jobs.append(job)
    
    return jobs

def update_jobs(db_session):
    """Обновление вакансий в базе данных"""
    from models import Job
    
    print("🔄 Updating jobs from all sources...")
    jobs = scrape_all_sources()
    
    # Очищаем старые вакансии
    db_session.query(Job).delete()
    
    # Добавляем новые
    for job_data in jobs:
        salary, salary_min, salary_max = parse_salary(job_data.get("salary", ""))
        description = job_data.get("description", "")
        
        job = Job(
            title=job_data["title"][:200] if job_data["title"] else "Unknown",
            company=job_data["company"][:100] if job_data["company"] else "Unknown",
            location=job_data.get("location", "Japan"),
            salary=salary,
            salary_min=salary_min,
            salary_max=salary_max,
            description=description[:1500],
            url=job_data.get("url", "#"),
            source=job_data.get("source", "Job Board"),
            experience_level=get_experience_level(job_data.get("title", ""), description),
            language_requirement=get_language_requirement(description),
            posted_date=datetime.now(),
            is_active=True
        )
        db_session.add(job)
    
    db_session.commit()
    print(f"✅ Added {len(jobs)} jobs to database")
# 🦡 Rothermel Job Aggregator

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com)
[![Tests](https://img.shields.io/badge/tests-pytest-orange.svg)](https://pytest.org)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://docker.com)

A job search platform that aggregates IT job listings in Japan from multiple sources. Features search, filtering, favorites, bilingual UI (English/日本語), dark mode, and automatic data refresh.

求人検索プラットフォーム。複数のソースから日本のIT求人を集約。検索、フィルタリング、お気に入り、バイリンガルUI（英語/日本語）、ダークモード、自動更新を搭載。

---

## 🌐 Live Demo / デモ

> [https://job-aggregator-vg3n.onrender.com](https://job-aggregator-vg3n.onrender.com)

---

## ✨ Features / 機能

| Feature | Description |
|---------|-------------|
| 🔍 **Search & Filter** | By title, company, location, salary, experience, language |
| ⭐ **Favorites** | Save interesting jobs to your personal list |
| 🌙 **Dark/Light Theme** | Theme preference saved in localStorage |
| 🇯🇵 **Bilingual UI** | Switch between English and Japanese |
| 🔄 **Auto-Update** | Jobs refresh every 30 minutes in background |
| 📊 **Real Data** | Scrapes Wantedly API and Indeed RSS |

| 機能 | 説明 |
|------|------|
| 🔍 **検索とフィルター** | 職種、企業、場所、給与、経験、言語で絞り込み |
| ⭐ **お気に入り** | 興味のある求人を保存 |
| 🌙 **ダーク/ライトテーマ** | テーマ設定をローカルに保存 |
| 🇯🇵 **バイリンガルUI** | 英語と日本語を切り替え可能 |
| 🔄 **自動更新** | 30分ごとに求人情報を更新 |
| 📊 **リアルデータ** | Wantedly APIとIndeed RSSから取得 |

---

## 🛠️ Tech Stack / 技術スタック

| Category | Technologies |
|----------|--------------|
| Backend | Python, FastAPI, SQLAlchemy |
| Database | SQLite / PostgreSQL |
| Frontend | HTML5, CSS3, JavaScript |
| Parsing | BeautifulSoup4, Requests, RSS |
| Testing | Pytest |
| Deployment | Docker, Render.com |

---

## 📦 Installation / インストール

### Local Development / ローカル開発

```bash
# Clone repository / リポジトリをクローン
git clone https://github.com/JapaneseGerman/job-aggregator.git
cd job-aggregator

# Create virtual environment / 仮想環境を作成
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies / 依存関係をインストール
pip install -r requirements.txt

# Run application / アプリケーションを実行
python app.py
Open http://localhost:8000

🐳 Docker Deployment / Dockerデプロイ
bash
# Build image / イメージをビルド
docker build -t job-aggregator .

# Run container / コンテナを実行
docker run -p 8000:8000 job-aggregator
🧪 Running Tests / テスト実行
bash
pytest tests/ -v
📁 Project Structure / プロジェクト構造
text
job-aggregator/
├── app.py              # FastAPI main application
├── parser.py           # Job scraping from Wantedly & Indeed
├── models.py           # SQLAlchemy database models
├── database.py         # Database configuration
├── requirements.txt    # Python dependencies
├── Dockerfile          # Docker configuration
├── tests/
│   ├── test_api.py     # API endpoint tests
│   └── test_parser.py  # Parser function tests
└── README.md           # This file
🔗 API Endpoints / APIエンドポイント
Method	Endpoint	Description
GET	/api/jobs	Get all jobs with filters
GET	/api/jobs/{id}	Get specific job
POST	/api/favorites	Save job to favorites
GET	/api/favorites	Get saved jobs
DELETE	/api/favorites/{id}	Remove from favorites
POST	/api/update-jobs	Manually trigger update
GET	/health	Health check
📊 Data Sources / データソース
Wantedly API - Popular Japanese tech job platform

Indeed RSS - Global job search engine

Mock Data - Fallback when APIs are unavailable

🚀 Future Improvements / 今後の改善予定
User authentication system / ユーザー認証

Email job alerts / メールアラート

Telegram bot notifications / Telegram通知

Resume upload and analysis / 履歴書アップロードと分析

Salary statistics dashboard / 給与統計ダッシュボード

👨‍💻 Author / 作者
ROMAN ROTHERMEL

GitHub: @JapaneseGerman

📄 License / ライセンス
MIT

🙏 Acknowledgments / 謝辞
Wantedly for providing API access

Indeed for RSS feeds

FastAPI, SQLAlchemy, and all open-source contributors

Built for job seekers in Japan 🇯🇵 | 日本の求職者のために開発 🇯🇵
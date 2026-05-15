# Resume Screening & ATS Match AI

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

An AI-powered web application that analyzes resumes against job descriptions, providing ATS scoring, semantic matching, skill gap analysis, and actionable recommendations for job seekers.

## 🎯 Overview

This application helps job seekers understand how well their resume matches a specific job description. It uses advanced NLP techniques and machine learning to provide insights that mimic how Applicant Tracking Systems (ATS) evaluate candidates.

### Key Features

- **PDF Resume Parsing**: Extract text from PDF resumes with support for multi-page documents
- **ATS Scoring**: Calculate compatibility scores (0-100) based on multiple factors
- **Semantic Similarity**: Use state-of-the-art sentence embeddings to match meaning, not just keywords
- **Skill Gap Analysis**: Identify missing skills and highlight areas for improvement
- **Actionable Recommendations**: Get personalized suggestions to improve your resume
- **Professional UI**: Clean, modern interface with interactive visualizations

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Streamlit App                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │ Resume   │ │   ATS    │ │  Skill   │ │  Recommendation  │   │
│  │ Overview │ │ Analysis │ │   Gap    │ │     Engine       │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐   ┌─────────────────┐   ┌───────────────┐
│  PDF Parser   │   │  Skill Extractor│   │ Embedding     │
│  (PyMuPDF)    │   │  (Pattern Match)│   │ Engine (SBERT)│
└───────────────┘   └─────────────────┘   └───────────────┘
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐   ┌─────────────────┐   ┌───────────────┐
│Resume Parser  │   │    ATS Scorer    │   │  ATS Scorer   │
│(Structure)   │   │   (Scoring)      │   │ (Scoring)     │
└───────────────┘   └─────────────────┘   └───────────────┘
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Web Framework | Streamlit |
| Data Processing | Pandas, NumPy |
| PDF Parsing | PyMuPDF |
| NLP/Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| ML Utilities | scikit-learn |
| Visualizations | Plotly |
| Environment | python-dotenv |

## 📁 Project Structure

```
resume-ats-analyzer/
├── app/
│   └── app.py              # Main Streamlit application
├── src/
│   ├── __init__.py         # Package initialization
│   ├── pdf_parser.py       # PDF text extraction
│   ├── resume_parser.py    # Structured resume parsing
│   ├── skill_extractor.py  # Technical skill detection
│   ├── embedding_engine.py # Semantic similarity
│   ├── ats_scorer.py       # ATS scoring logic
│   └── recommendation_engine.py  # Actionable suggestions
├── tests/
│   └── test_app.py         # Unit and integration tests
├── requirements.txt        # Python dependencies
├── .gitignore              # Git ignore patterns
├── .env                    # Environment variables (example)
└── README.md               # This file
```

## 🚀 Setup

### Prerequisites

- Python 3.9 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd resume-ats-analyzer
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv

   # Windows
   .\venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download NLP models**
   ```bash
   python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
   ```

### Running the Application

```bash
cd project_root
streamlit run app/app.py
```

The application will be available at `http://localhost:8501`

## 📊 How It Works

### ATS Scoring Breakdown

The overall ATS score (0-100) is calculated using weighted components:

| Component | Weight | Description |
|-----------|--------|-------------|
| Skill Match | 35% | Matching skills between resume and job |
| Semantic Similarity | 30% | Meaning-level matching using embeddings |
| Keyword Match | 25% | Exact keyword matching |
| Format Score | 10% | Resume structure and readability |

### Score Grades

| Score Range | Grade | Interpretation |
|------------|-------|---------------|
| 85-100 | A+ | Excellent match |
| 80-84 | A | Very good match |
| 75-79 | B+ | Good match |
| 70-74 | B | Above average |
| 65-69 | C+ | Moderate match |
| 60-64 | C | Below average |
| < 60 | D/F | Poor match - needs improvement |

## 🖥️ Screenshots

*Placeholder for application screenshots*

### Resume Overview Tab
```
┌────────────────────────────────────────────────────────────┐
│  Resume ATS Analyzer                                      │
│  ┌────────┬────────┬────────────┬──────────────┐         │
│  │ Resume │  ATS   │   Skill    │             │         │
│  │Overview│Analysis│ Gap       │ Recommendations│       │
│  └────────┴────────┴────────────┴──────────────┘         │
│                                                            │
│  Word Count │ Skills Found │ Email        │ Experience     │
│     542    │    12        │ jd@email.com │     3         │
│                                                            │
│  👤 Candidate Information                                 │
│  Name: John Doe      Email: john@example.com              │
│  Phone: 555-1234                                       │
└────────────────────────────────────────────────────────────┘
```

### ATS Analysis Tab
```
┌────────────────────────────────────────────────────────────┐
│  ATS Analysis                                              │
│  ┌──────────────────┐  Score Breakdown                     │
│  │     78.5         │  Skill Match    ████████░░  75%     │
│  │        B         │  Keyword Match  ███████░░░  70%     │
│  │   [GAUGE]        │  Semantic       ████████░░  85%     │
│  └──────────────────┘  Format Score   ████████░░  90%     │
└────────────────────────────────────────────────────────────┘
```

## 🌐 Deployment

### Streamlit Community Cloud

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git push
   ```

2. **Connect to Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Connect your GitHub repository
   - Select the repository and branch
   - Deploy!

### Local Deployment

```bash
# Build for production
streamlit run app/app.py

# Or with custom port
streamlit run app/app.py --server.port 8080
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## 🔮 Future Improvements

- [ ] Support for DOCX file uploads
- [ ] Integration with LinkedIn profiles
- [ ] Historical tracking of resume versions
- [ ] Industry-specific scoring models
- [ ] Multi-language support
- [ ] Custom skill dictionary per user
- [ ] Cover letter analysis
- [ ] Interview preparation suggestions
- [ ] Integration with job boards (Indeed, LinkedIn)
- [ ] Exportable PDF reports

## 📋 Requirements

```
streamlit>=1.28.0
pandas>=2.0.0
numpy>=1.24.0
plotly>=5.18.0
PyMuPDF>=1.23.0
sentence-transformers>=2.2.0
scikit-learn>=1.3.0
spacy>=3.7.0
python-dotenv>=1.0.0
```

## ⚠️ Limitations

1. **PDF Text Extraction**: Scanned/image PDFs may not extract well
2. **Skill Detection**: Based on pattern matching, may miss context
3. **Semantic Understanding**: Current model may miss nuance
4. **Format Sensitivity**: Tables and complex layouts may affect scoring

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👤 Author

Built with ❤️ for job seekers everywhere.

---

⭐ If you find this useful, please give it a star!
"""
Resume Screening & ATS Match AI - Streamlit Frontend

A professional web application for analyzing resumes against job descriptions.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pdf_parser import PDFParser
from src.resume_parser import ResumeParser
from src.skill_extractor import SkillExtractor
from src.embedding_engine import EmbeddingEngine
from src.ats_scorer import ATSScorer
from src.recommendation_engine import RecommendationEngine

# Page configuration
st.set_page_config(
    page_title="Resume ATS Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f8ff;
        border-radius: 10px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .score-high { color: #28a745; }
    .score-medium { color: #ffc107; }
    .score-low { color: #dc3545; }
    .section-header {
        font-size: 1.3rem;
        font-weight: 600;
        color: #333;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 0.5rem;
    }
    .skill-tag {
        background-color: #e3f2fd;
        border-radius: 15px;
        padding: 0.3rem 0.8rem;
        margin: 0.2rem;
        display: inline-block;
        font-size: 0.85rem;
    }
    .skill-tag-missing {
        background-color: #ffebee;
        color: #c62828;
    }
    .skill-tag-matching {
        background-color: #e8f5e9;
        color: #2e7d32;
    }
    .recommendation-card {
        background-color: #1e293b;
        color: white;
        border-left: 4px solid #1f77b4;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 5px 5px 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .impact-high { border-left-color: #dc3545; }
    .impact-medium { border-left-color: #ffc107; }
    .impact-low { border-left-color: #28a745; }
</style>
""", unsafe_allow_html=True)


def get_score_color(score):
    """Return color based on score value."""
    if score >= 80:
        return '#28a745'
    elif score >= 60:
        return '#ffc107'
    else:
        return '#dc3545'


def create_gauge_chart(score, title, height=280):
    """Create a gauge chart for scores."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#333"},
            'bar': {'color': get_score_color(score)},
            'bgcolor': "#f8f9fa",
            'borderwidth': 2,
            'bordercolor': "#ddd",
            'steps': [
                {'range': [0, 60], 'color': '#ffcccc'},
                {'range': [60, 80], 'color': '#fff3cd'},
                {'range': [80, 100], 'color': '#d4edda'}
            ],
        },
        title={'text': title, 'font': {'size': 16}}
    ))
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="white",
    )
    return fig


def create_score_breakdown_chart(breakdown):
    """Create bar chart for score components."""
    components = {
        'Skill Match': breakdown.get('skill_match_score', 0),
        'Keyword Match': breakdown.get('keyword_match_score', 0),
        'Semantic Similarity': breakdown.get('semantic_similarity_score', 0),
        'Format Score': breakdown.get('format_score', 0),
    }

    df = pd.DataFrame({
        'Component': list(components.keys()),
        'Score': list(components.values())
    })

    fig = px.bar(
        df,
        x='Component',
        y='Score',
        color='Score',
        color_continuous_scale=['#ff6b6b', '#ffd93d', '#6bcb77'],
        range_color=[0, 100]
    )

    fig.update_layout(
        height=300,
        xaxis_title='',
        yaxis_title='Score',
        showlegend=False,
        margin=dict(l=20, r=20, t=40, b=20),
    )

    for idx, row in df.iterrows():
        fig.add_annotation(
            x=row['Component'],
            y=row['Score'] + 2,
            text=f"{row['Score']:.1f}",
            showarrow=False,
            font=dict(size=12)
        )

    return fig


def create_skill_match_chart(matching, missing):
    """Create a pie chart for skill match ratio."""
    if not matching and not missing:
        return None

    fig = px.pie(
        values=[len(matching), len(missing)],
        names=['Matching', 'Missing'],
        color=['Matching', 'Missing'],
        color_discrete_map={'Matching': '#28a745', 'Missing': '#dc3545'},
        hole=0.4
    )
    fig.update_layout(
        height=250,
        showlegend=True,
        margin=dict(l=20, r=20, t=20, b=20),
    )
    return fig


def render_skill_tags(skills, tag_type='default'):
    """Render skills as styled tags."""
    if not skills:
        return ""

    html_parts = []
    for skill in skills:
        css_class = 'skill-tag'
        if tag_type == 'matching':
            css_class += ' skill-tag-matching'
        elif tag_type == 'missing':
            css_class += ' skill-tag-missing'

        html_parts.append(f'<span class="{css_class}">{skill}</span>')

    return ''.join(html_parts)


def main():
    """Main application entry point."""

    # Header
    st.markdown('<h1 class="main-header">📄 Resume ATS Analyzer</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">AI-powered resume screening and job description matching</p>',
        unsafe_allow_html=True
    )

    # Initialize session state
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'results' not in st.session_state:
        st.session_state.results = None

    # Sidebar for inputs
    with st.sidebar:
        st.header("📥 Input")

        # PDF Upload
        st.subheader("Upload Resume (PDF)")
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=['pdf'],
            help="Upload your resume in PDF format"
        )

        # Job Description Input
        st.subheader("Job Description")
        job_description = st.text_area(
            "Paste job description here",
            height=200,
            placeholder="Paste the full job description here...",
            help="Copy and paste the complete job description"
        )

        # Analyze button
        analyze_button = st.button("🔍 Analyze Resume", type="primary", use_container_width=True)

        # Reset button
        if st.button("🔄 Reset", use_container_width=True):
            st.session_state.analysis_complete = False
            st.session_state.results = None
            st.rerun()

    # Process inputs when analyze is clicked
    if analyze_button:
        if not uploaded_file:
            st.error("Please upload a resume PDF file.")
            return
        if not job_description:
            st.error("Please paste a job description.")
            return

        with st.spinner("Processing resume..."):
            try:
                # Initialize components
                pdf_parser = PDFParser()
                resume_parser = ResumeParser()
                skill_extractor = SkillExtractor()
                ats_scorer = ATSScorer()
                recommendation_engine = RecommendationEngine()

                # Extract PDF text
                pdf_bytes = uploaded_file.getvalue()
                resume_text, pdf_metadata = pdf_parser.extract_from_bytes(pdf_bytes)

                if not resume_text or len(resume_text.strip()) < 50:
                    st.error("Could not extract sufficient text from the PDF. Please ensure it's a valid PDF with text content.")
                    return

                # Parse resume
                parsed_resume = resume_parser.parse(resume_text)

                # Extract skills
                resume_skills_dict = skill_extractor.extract_skills(resume_text)
                resume_skills = skill_extractor.extract_all_skills(resume_text)
                job_skills = skill_extractor.extract_all_skills(job_description)

                # Calculate ATS score
                ats_result = ats_scorer.calculate_ats_score(resume_text, job_description)

                # Generate recommendations
                recommendations = recommendation_engine.generate_recommendations(
                    ats_result, resume_text, job_description
                )

                # Compute similarity
                embedding_engine = EmbeddingEngine()
                embedding_engine.load_model()
                similarity_scores = embedding_engine.compute_text_similarity_with_summary(
                    resume_text, job_description
                )

                # Store results
                st.session_state.results = {
                    'resume_text': resume_text,
                    'parsed_resume': parsed_resume,
                    'resume_skills': resume_skills,
                    'resume_skills_dict': resume_skills_dict,
                    'job_skills': job_skills,
                    'ats_result': ats_result,
                    'recommendations': recommendations,
                    'similarity_scores': similarity_scores,
                    'pdf_metadata': pdf_metadata,
                }
                st.session_state.analysis_complete = True

            except Exception as e:
                st.error(f"Error during analysis: {str(e)}")
                import traceback
                st.code(traceback.format_exc())

    # Create tabs
    if st.session_state.analysis_complete and st.session_state.results:
        tab_names = ["📋 Resume Overview", "📊 ATS Analysis", "🎯 Skill Gap Analysis", "💡 Recommendations"]
    else:
        tab_names = ["📋 Resume Overview", "📊 ATS Analysis", "🎯 Skill Gap Analysis", "💡 Recommendations"]

    tabs = st.tabs(tab_names)

    # Display results if analysis is complete
    if st.session_state.analysis_complete and st.session_state.results:
        results = st.session_state.results

        # Tab 1: Resume Overview
        with tabs[0]:
            st.markdown("## Resume Overview")

            # Key metrics
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("📄 Word Count", len(results['resume_text'].split()))

            with col2:
                st.metric("🛠️ Skills Found", len(results['resume_skills']))

            with col3:
                st.metric("📧 Email", results['parsed_resume'].get('email', 'Not found'))

            with col4:
                st.metric("📅 Experience", len(results['parsed_resume'].get('experience', [])))

            st.divider()

            # Candidate Information
            st.markdown("### 👤 Candidate Information")

            info_col1, info_col2 = st.columns(2)

            with info_col1:
                name = results['parsed_resume'].get('name', 'Not detected')
                st.text_input("Name", value=name if name else "Not detected", disabled=True)

                email = results['parsed_resume'].get('email', 'Not found')
                st.text_input("Email", value=email, disabled=True)

            with info_col2:
                phone = results['parsed_resume'].get('phone', 'Not found')
                st.text_input("Phone", value=phone, disabled=True)

            st.divider()

            # Education
            education = results['parsed_resume'].get('education', [])
            if education:
                st.markdown("### 🎓 Education")
                for edu in education:
                    with st.expander(f"{edu.get('degree', 'Degree')} - {edu.get('institution', 'Institution')}"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Degree:** {edu.get('degree', 'N/A')}")
                            st.write(f"**Field:** {edu.get('field', 'N/A')}")
                        with col2:
                            st.write(f"**Institution:** {edu.get('institution', 'N/A')}")
                            st.write(f"**Year:** {edu.get('year', 'N/A')}")

            st.divider()

            # Experience
            experience = results['parsed_resume'].get('experience', [])
            if experience:
                st.markdown("### 💼 Experience")
                for i, exp in enumerate(experience[:5]):
                    with st.expander(f"{exp.get('title', 'Position')} #{i+1}"):
                        st.write(f"**Title:** {exp.get('title', 'N/A')}")
                        st.write(f"**Company:** {exp.get('company', 'N/A')}")
                        st.write(f"**Duration:** {exp.get('duration', 'N/A')}")

            st.divider()

            # Projects
            projects = results['parsed_resume'].get('projects', [])
            if projects:
                st.markdown("### 🚀 Projects")
                for proj in projects[:5]:
                    with st.expander(f"{proj.get('name', 'Project')}"):
                        st.write(proj.get('description', '')[:300])
                        if proj.get('technologies'):
                            st.write(f"**Technologies:** {', '.join(proj.get('technologies', []))}")

            st.divider()

            # Certifications
            certifications = results['parsed_resume'].get('certifications', [])
            if certifications:
                st.markdown("### 📜 Certifications")
                for cert in certifications:
                    year = cert.get("year", "")
                    name = cert.get("name", "Certification")
                    if year:
                        st.write(f"• {name} ({year})")
                    else:
                        st.write(f"• {name}")

            st.divider()

            # Skills Display
            st.markdown("### 🛠️ Extracted Skills")

            skill_col1, skill_col2 = st.columns(2)

            with skill_col1:
                st.markdown("#### By Category")
                for category, skills in results['resume_skills_dict'].items():
                    if skills:
                        with st.expander(f"{category.replace('_', ' ').title()} ({len(skills)})"):
                            st.markdown(render_skill_tags(skills), unsafe_allow_html=True)

            with skill_col2:
                st.markdown("#### All Skills")
                st.markdown(render_skill_tags(results['resume_skills'], 'matching'), unsafe_allow_html=True)

            st.divider()

            # Raw Text Preview
            st.markdown("### 📃 Extracted Text Preview")
            with st.expander("View extracted resume text"):
                st.text_area(
                    "Resume Text",
                    value=results['resume_text'][:3000] + ("..." if len(results['resume_text']) > 3000 else ""),
                    height=300,
                    disabled=True
                )

        # Tab 2: ATS Analysis
        with tabs[1]:
            st.markdown("## ATS Analysis")

            ats_result = results['ats_result']

            # Main ATS Score Gauge
            col1, col2 = st.columns([1, 1])

            with col1:
                fig = create_gauge_chart(ats_result['overall_score'], "Overall ATS Score")
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                grade = ats_result.get('grade', 'N/A')
                score = ats_result['overall_score']

                st.markdown("### 📈 Score Breakdown")

                grade_color = get_score_color(score)
                st.markdown(f"""
                    <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #f8f9fa, #e9ecef); border-radius: 10px;">
                        <div style="font-size: 3rem; font-weight: bold; color: {grade_color};">{score:.1f}</div>
                        <div style="font-size: 1.5rem; color: #666;">Grade: {grade}</div>
                    </div>
                """, unsafe_allow_html=True)

                st.markdown("#### Component Scores")
                breakdown = ats_result.get('breakdown', {})
                for component, score_val in breakdown.items():
                    component_name = component.replace('_score', '').replace('_', ' ').title()
                    st.progress(score_val / 100, text=f"{component_name}: {score_val:.1f}%")

            # Score breakdown chart
            st.markdown("### 📊 Score Components")
            fig = create_score_breakdown_chart(breakdown)
            st.plotly_chart(fig, use_container_width=True)

            st.divider()

            # Similarity Scores
            st.markdown("### 🔗 Semantic Similarity Scores")

            sim_scores = results['similarity_scores']
            sim_col1, sim_col2, sim_col3 = st.columns(3)

            with sim_col1:
                st.metric("Overall Similarity", f"{sim_scores.get('overall_similarity', 0) * 100:.1f}%")

            with sim_col2:
                st.metric("Experience Match", f"{sim_scores.get('experience_similarity', 0) * 100:.1f}%")

            with sim_col3:
                st.metric("Skills Match", f"{sim_scores.get('skills_similarity', 0) * 100:.1f}%")

            st.divider()

            # Penalties
            penalties = ats_result.get('penalties', {})
            if penalties.get('total_penalty', 0) > 0:
                st.markdown("### ⚠️ Penalties Applied")

                penalty_col1, penalty_col2 = st.columns(2)

                with penalty_col1:
                    st.metric("Total Penalty", f"-{penalties['total_penalty']:.0f} points")

                    if penalties.get('critical_missing'):
                        st.markdown("**Critical Skills Missing:**")
                        for skill in penalties['critical_missing']:
                            st.error(f"❌ {skill.title()}")

                with penalty_col2:
                    if penalties.get('nice_to_have_missing'):
                        st.markdown("**Nice to Have Missing:**")
                        for skill in penalties['nice_to_have_missing']:
                            st.warning(f"⚠️ {skill.title()}")

        # Tab 3: Skill Gap Analysis
        with tabs[2]:
            st.markdown("## Skill Gap Analysis")

            skill_analysis = results['ats_result'].get('skill_analysis', {})

            # Match statistics
            match_col1, match_col2, match_col3, match_col4 = st.columns(4)

            with match_col1:
                st.metric("✅ Matching Skills", len(skill_analysis.get('matching_skills', [])))

            with match_col2:
                st.metric("❌ Missing Skills", len(skill_analysis.get('missing_skills', [])))

            with match_col3:
                st.metric("🎁 Extra Skills", len(skill_analysis.get('extra_skills', [])))

            with match_col4:
                match_rate = skill_analysis.get('match_rate', 0)
                st.metric("📈 Match Rate", f"{match_rate:.1f}%")

            st.divider()

            # Skill visualization
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### ✅ Matching Skills")
                matching = skill_analysis.get('matching_skills', [])
                if matching:
                    st.markdown(render_skill_tags(matching, 'matching'), unsafe_allow_html=True)
                else:
                    st.info("No matching skills found.")

            with col2:
                st.markdown("### ❌ Missing Skills")
                missing = skill_analysis.get('missing_skills', [])
                if missing:
                    st.markdown(render_skill_tags(missing, 'missing'), unsafe_allow_html=True)
                else:
                    st.success("Great! You have all the required skills!")

            st.divider()

            # Skill match chart
            st.markdown("### 📊 Skill Match Distribution")
            fig = create_skill_match_chart(matching, missing)
            if fig:
                st.plotly_chart(fig, use_container_width=True)

            st.divider()

            # Job requirements table
            st.markdown("### 📋 Job Requirements Analysis")

            job_skills = results['job_skills']
            critical_skills = {'python', 'java', 'javascript', 'sql', 'aws', 'docker'}

            comparison_data = {
                'Skill': [],
                'In Resume': [],
                'Priority': []
            }

            for skill in job_skills:
                comparison_data['Skill'].append(skill)
                comparison_data['In Resume'].append('✅' if skill.lower() in [s.lower() for s in matching] else '❌')
                comparison_data['Priority'].append('🔴 High' if skill.lower() in critical_skills else '🟡 Medium')

            if comparison_data['Skill']:
                df = pd.DataFrame(comparison_data)
                st.dataframe(df, use_container_width=True, hide_index=True)

        # Tab 4: Recommendations
        with tabs[3]:
            st.markdown("## 💡 Improvement Recommendations")

            recommendations = results['recommendations']

            # Summary
            summary = results['ats_result'].get('recommendations', [])
            if summary:
                for rec in summary:
                    st.info(rec)

            st.divider()

            # Priority sections
            priority_sections = [
                ('critical', '🔴 Critical Actions', 'impact-high'),
                ('high_priority', '🟡 High Priority', 'impact-medium'),
                ('medium_priority', '🔵 Medium Priority', 'impact-low'),
                ('tips', '💬 Tips', ''),
            ]

            for priority_key, title, css_class in priority_sections:
                items = recommendations.get(priority_key, [])
                if items:
                    st.markdown(f"### {title} ({len(items)})")

                    for item in items:
                        impact = item.get('impact', '')
                        card_class = f'recommendation-card impact-{impact.lower()}' if impact else 'recommendation-card'

                        st.markdown(f"""
                            <div class="{card_class}">
                                <h4 style="color:white;">{item.get('title', 'Recommendation')}</h4>
                                <p style="color:#e2e8f0;">{item.get('description', '')}</p>
                                <p style="color:#cbd5e1;"><strong>Action:</strong> {item.get('action', '')}</p>
                            </div>
                        """, unsafe_allow_html=True)

                        st.divider()

            st.divider()

            # Learning paths
            missing_skills = results['ats_result'].get('skill_analysis', {}).get('missing_skills', [])
            if missing_skills:
                st.markdown("### 📚 Suggested Learning Path")

                # Quick wins
                quick_skills = ['docker', 'git', 'sql', 'aws', 'api']
                quick_wins = [s for s in missing_skills if s.lower() in quick_skills]

                if quick_wins:
                    with st.expander("🚀 Quick Wins (1-2 weeks)"):
                        for skill in quick_wins[:5]:
                            st.write(f"• **{skill}** - Quick tutorial available")

                # Medium effort
                medium_skills = ['kubernetes', 'react', 'python', 'machine learning']
                medium = [s for s in missing_skills if s.lower() in medium_skills]

                if medium:
                    with st.expander("📈 Medium Effort (1-2 months)"):
                        for skill in medium[:5]:
                            st.write(f"• **{skill}** - Course recommended")

                # Long term
                long_term = [s for s in missing_skills if s.lower() not in quick_skills + medium_skills]
                if long_term:
                    with st.expander("🎓 Long-term Investment"):
                        for skill in long_term[:5]:
                            st.write(f"• **{skill}** - Deep dive needed")

    else:
        # Empty state
        with tabs[0]:
            st.markdown("""
            <div style="text-align: center; padding: 60px 20px; background: #f8f9fa; border-radius: 10px; margin: 20px 0;">
                <h2 style="color: #666;">👋 Welcome to Resume ATS Analyzer</h2>
                <p style="color: #888; font-size: 1.1rem; margin-top: 20px;">
                    Upload your resume and paste a job description to get started
                </p>
                <div style="margin-top: 30px; color: #666;">
                    <p>📄 Supported: PDF resumes</p>
                    <p>🔍 Features: ATS scoring, skill matching, semantic analysis</p>
                    <p>💡 Recommendations: Personalized improvement suggestions</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Show placeholder content for other tabs
        with tabs[1]:
            st.info("👆 Upload a resume and job description to see ATS analysis")

        with tabs[2]:
            st.info("👆 Upload a resume and job description to see skill gap analysis")

        with tabs[3]:
            st.info("👆 Upload a resume and job description to see recommendations")

        # Example job description
        with st.expander("📝 Try with an example job description"):
            example_jd = """Senior Software Engineer

We are looking for a Senior Software Engineer with 5+ years of experience in Python, JavaScript, and cloud technologies.

Requirements:
- Strong proficiency in Python and JavaScript
- Experience with React, Node.js, or Django
- AWS or GCP experience
- Docker and Kubernetes experience
- SQL and NoSQL databases
- Git version control
- Agile methodology experience

Nice to have:
- Machine learning experience
- Terraform or Infrastructure as Code
- Microservices architecture
- CI/CD pipeline experience
"""
            st.text_area("Example Job Description", value=example_jd, height=300, disabled=True)


if __name__ == "__main__":
    main()

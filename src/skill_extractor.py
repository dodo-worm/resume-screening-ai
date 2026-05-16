import re


class SkillExtractor:
    def __init__(self):
        self.skills_database = [
            "python", "sql", "pandas", "numpy", "scikit-learn",
            "machine learning", "deep learning", "nlp", "tensorflow",
            "pytorch", "xgboost", "aws", "docker", "git",
            "streamlit", "plotly", "tableau", "power bi",
            "rest api", "data analysis", "feature engineering",
            "flask", "fastapi", "opencv", "matplotlib", "seaborn",
            "data structures", "algorithms", "mongodb", "postgresql"
        ]

    def extract_skills(self, text):
        if not text:
            return []

        text = text.lower()
        found_skills = []

        for skill in self.skills_database:
            if re.search(rf"\b{re.escape(skill)}\b", text):
                found_skills.append(skill)

        return list(set(found_skills))

    def extract_all_skills(self, text):
        return self.extract_skills(text)

    def compare_skills(self, resume_skills, job_skills):
        resume_set = set([s.lower() for s in resume_skills])
        job_set = set([s.lower() for s in job_skills])

        matched = list(resume_set.intersection(job_set))
        missing = list(job_set - resume_set)

        match_percentage = 0
        if job_set:
            match_percentage = (len(matched) / len(job_set)) * 100

        return {
            "matched_skills": matched,
            "missing_skills": missing,
            "match_percentage": match_percentage
        }
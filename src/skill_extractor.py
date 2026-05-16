import re


class SkillExtractor:
    def __init__(self):
        self.skills_database = [
            "python", "sql", "pandas", "numpy", "scikit-learn",
            "machine learning", "deep learning", "nlp", "tensorflow",
            "pytorch", "xgboost", "aws", "docker", "git",
            "streamlit", "plotly", "tableau", "power bi",
            "rest api", "data analysis", "feature engineering"
        ]

    def extract_skills(self, text):
        text = text.lower()
        found_skills = []

        for skill in self.skills_database:
            if re.search(rf"\b{re.escape(skill)}\b", text):
                found_skills.append(skill)

        return list(set(found_skills))
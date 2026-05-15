"""
ATS Scorer Module

Calculates ATS (Applicant Tracking System) compatibility scores.
Combines skill matching, semantic similarity, keyword analysis, and penalties.
"""

import re
from typing import Dict, List, Tuple
from .skill_extractor import SkillExtractor
from .embedding_engine import EmbeddingEngine


class ATSScorer:
    """Calculate ATS compatibility scores for resume-job description pairs."""

    def __init__(self):
        self.skill_extractor = SkillExtractor()
        self.embedding_engine = EmbeddingEngine()

        # Critical skills that heavily impact ATS score
        self.critical_skills = {
            'python', 'java', 'javascript', 'sql', 'aws', 'docker',
            'kubernetes', 'react', 'angular', 'vue', 'node.js', 'django',
            'flask', 'spring', 'git', 'linux', 'machine learning',
            'tensorflow', 'pytorch', 'sql', 'postgresql', 'mongodb',
            'rest api', 'microservices', 'agile', 'scrum',
        }

        # Nice-to-have skills (smaller penalty for missing)
        self.nice_to_have = {
            'scala', 'cassandra', 'elasticsearch', 'redis', 'kafka',
            'spark', 'airflow', 'dbt', 'snowflake', 'bigquery',
            'gcp', 'azure', 'terraform', 'ansible', 'jenkins',
        }

    def calculate_ats_score(self, resume_text: str, job_description: str) -> Dict[str, any]:
        """
        Calculate comprehensive ATS score.

        Args:
            resume_text: Extracted resume text
            job_description: Job description text

        Returns:
            Dictionary containing score and detailed breakdown
        """
        # Extract skills from both texts
        resume_skills = self.skill_extractor.extract_all_skills(resume_text)
        job_skills = self.skill_extractor.extract_all_skills(job_description)

        skill_comparison = self.skill_extractor.compare_skills(resume_skills, job_skills)

        # Calculate component scores
        skill_score = self._calculate_skill_score(skill_comparison)
        keyword_score = self._calculate_keyword_score(resume_text, job_description)
        semantic_score = self._calculate_semantic_score(resume_text, job_description)
        format_score = self._calculate_format_score(resume_text)

        # Weighted average
        weights = {
            'skill_match': 0.35,
            'keyword_match': 0.25,
            'semantic_similarity': 0.30,
            'format_score': 0.10,
        }

        final_score = (
            skill_score * weights['skill_match'] +
            keyword_score * weights['keyword_match'] +
            semantic_score * weights['semantic_similarity'] +
            format_score * weights['format_score']
        )

        # Apply penalties for missing critical skills
        penalties = self._calculate_critical_skill_penalties(
            skill_comparison['missing_skills']
        )
        final_score = max(0, final_score - penalties['total_penalty'])

        return {
            'overall_score': round(final_score, 2),
            'grade': self._get_grade(final_score),
            'breakdown': {
                'skill_match_score': round(skill_score, 2),
                'keyword_match_score': round(keyword_score, 2),
                'semantic_similarity_score': round(semantic_score, 2),
                'format_score': round(format_score, 2),
            },
            'weights_used': weights,
            'penalties': penalties,
            'skill_analysis': skill_comparison,
            'recommendations': self._generate_quick_recommendations(
                skill_comparison, final_score
            ),
        }

    def _calculate_skill_score(self, skill_comparison: Dict) -> float:
        """Calculate skill match score (0-100)."""
        match_rate = skill_comparison['match_rate']
        match_count = skill_comparison['match_count']
        missing_count = skill_comparison['missing_count']

        # Base score from match rate
        score = match_rate

        # Bonus for having many matching skills
        if match_count >= 5:
            score = min(100, score + 5)
        if match_count >= 10:
            score = min(100, score + 5)

        # Penalty for too many missing skills
        if missing_count > 10:
            score = max(0, score - 10)
        elif missing_count > 5:
            score = max(0, score - 5)

        return min(100, max(0, score))

    def _calculate_keyword_score(self, resume_text: str, job_description: str) -> float:
        """Calculate keyword match score (0-100)."""
        # Extract important keywords from job description
        job_keywords = self._extract_keywords(job_description)

        if not job_keywords:
            return 50  # Neutral score if no keywords found

        # Count how many keywords appear in resume
        resume_lower = resume_text.lower()
        matched = sum(1 for kw in job_keywords if kw.lower() in resume_lower)

        score = (matched / len(job_keywords)) * 100

        # Bonus for exact phrase matches (job titles, specific tools)
        exact_matches = self._count_exact_matches(resume_text, job_description)
        if exact_matches > 0:
            score = min(100, score + exact_matches * 2)

        return min(100, max(0, score))

    def _calculate_semantic_score(self, resume_text: str, job_description: str) -> float:
        """Calculate semantic similarity score (0-100)."""
        similarity = self.embedding_engine.compute_similarity(
            resume_text, job_description
        )
        return similarity * 100

    def _calculate_format_score(self, resume_text: str) -> float:
        """Calculate resume format score (0-100)."""
        score = 100

        # Check for common ATS-friendly elements
        text_lower = resume_text.lower()

        # Check length (ideal is 1-2 pages of text)
        word_count = len(resume_text.split())
        if word_count < 200:
            score -= 20  # Too short
        elif word_count > 1500:
            score -= 10  # Might be too long

        # Check for bullet points (good for ATS)
        bullet_count = resume_text.count('•') + resume_text.count('-') + resume_text.count('*')
        if bullet_count < 5:
            score -= 5

        # Check for contact info
        has_email = '@' in resume_text
        if not has_email:
            score -= 5

        # Check for section headers
        common_headers = ['experience', 'education', 'skills', 'projects']
        headers_found = sum(1 for h in common_headers if h in text_lower)
        if headers_found < 2:
            score -= 10

        return min(100, max(0, score))

    def _calculate_critical_skill_penalties(self, missing_skills: List[str]) -> Dict:
        """Calculate penalties for missing critical skills."""
        total_penalty = 0
        critical_missing = []
        nice_missing = []

        missing_lower = [s.lower() for s in missing_skills]

        for skill in missing_lower:
            if skill in self.critical_skills:
                total_penalty += 8  # 8 points penalty per critical skill
                critical_missing.append(skill)
            elif skill in self.nice_to_have:
                total_penalty += 3  # 3 points penalty per nice-to-have
                nice_missing.append(skill)

        # Cap total penalty
        total_penalty = min(total_penalty, 25)

        return {
            'total_penalty': total_penalty,
            'critical_missing': critical_missing,
            'nice_to_have_missing': nice_missing,
            'critical_penalty': len(critical_missing) * 8,
            'nice_to_have_penalty': len(nice_missing) * 3,
        }

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text."""
        # Common job-specific terms to look for
        important_terms = [
            'required', 'preferred', 'minimum', 'must have', 'experience with',
            'proficiency in', 'knowledge of', 'familiarity with',
        ]

        keywords = []

        # Extract terms after important phrases
        text_lower = text.lower()
        for term in important_terms:
            pattern = rf'{term}[\s:]+([A-Za-z0-9\s\.\+\#\/]+?)(?:\.|,|;|\n)'
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                keywords.extend(match.group(1).split())

        # Extract capitalized terms (likely specific technologies)
        capitalized = re.findall(r'\b[A-Z][a-zA-Z0-9\+\#]+(?:\+[A-Z][a-zA-Z0-9]+)*\b', text)
        keywords.extend(capitalized)

        # Remove duplicates and short words
        keywords = [k.strip() for k in keywords if len(k) > 2]
        return list(set(keywords))

    def _count_exact_matches(self, resume_text: str, job_description: str) -> int:
        """Count exact phrase matches between resume and job description."""
        count = 0

        # Extract potential phrases from job description
        phrases = []

        # Look for quoted phrases
        phrases.extend(re.findall(r'"([^"]+)"', job_description))

        # Look for technology stacks (words with + or /)
        phrases.extend(re.findall(r'\b[A-Za-z0-9\+\#\/]+\+[A-Za-z0-9\+\#\/]+\b', job_description))

        # Look for specific job titles
        job_title_patterns = [
            r'(?:Senior|Junior|Lead|Principal|Staff)\s+[A-Za-z\s]+',
            r'[A-Za-z\s]+Engineer',
            r'[A-Za-z\s]+Developer',
            r'[A-Za-z\s]+Manager',
        ]
        for pattern in job_title_patterns:
            phrases.extend(re.findall(pattern, job_description, re.IGNORECASE))

        # Count matches in resume
        resume_lower = resume_text.lower()
        for phrase in phrases:
            if phrase.lower() in resume_lower:
                count += 1

        return count

    def _get_grade(self, score: float) -> str:
        """Convert numeric score to letter grade."""
        if score >= 90:
            return 'A+'
        elif score >= 85:
            return 'A'
        elif score >= 80:
            return 'B+'
        elif score >= 75:
            return 'B'
        elif score >= 70:
            return 'C+'
        elif score >= 65:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'

    def _generate_quick_recommendations(self, skill_comparison: Dict, score: float) -> List[str]:
        """Generate quick recommendations based on analysis."""
        recommendations = []

        missing = skill_comparison['missing_skills']
        if len(missing) > 0:
            recommendations.append(
                f"Add these missing skills: {', '.join(missing[:5])}"
            )
            if len(missing) > 5:
                recommendations.append(
                    f"... and {len(missing) - 5} more skills"
                )

        if score < 70:
            recommendations.append(
                "Consider reformatting your resume for better ATS readability"
            )

        if len(skill_comparison['matching_skills']) > 0:
            recommendations.append(
                f"Highlight your matching skills ({len(skill_comparison['matching_skills'])}) "
                "more prominently in your resume"
            )

        return recommendations

    def get_detailed_breakdown(self, resume_text: str, job_description: str) -> Dict:
        """Get detailed breakdown of ATS scoring components."""
        result = self.calculate_ats_score(resume_text, job_description)

        # Add more detailed analysis
        resume_skills = self.skill_extractor.extract_all_skills(resume_text)
        job_skills = self.skill_extractor.extract_all_skills(job_description)

        # Categorize skills by importance
        resume_critical = [s for s in resume_skills if s.lower() in self.critical_skills]
        resume_nice = [s for s in resume_skills if s.lower() in self.nice_to_have]

        result['skill_categories'] = {
            'resume_critical_skills': resume_critical,
            'resume_nice_to_have_skills': resume_nice,
            'total_skills_in_resume': len(resume_skills),
            'total_skills_in_job': len(job_skills),
        }

        # Word count analysis
        result['word_analysis'] = {
            'resume_word_count': len(resume_text.split()),
            'job_description_word_count': len(job_description.split()),
        }

        return result
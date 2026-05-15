"""
Recommendation Engine Module

Generates actionable recommendations for resume improvement based on:
- Missing skills analysis
- Low ATS scores
- Weak match areas
- Industry best practices
"""

from typing import Dict, List, Tuple


class RecommendationEngine:
    """Generate actionable resume improvement recommendations."""

    def __init__(self):
        # Skill priority groupings
        self.skill_priorities = {
            'must_have': {
                'python', 'java', 'javascript', 'sql', 'aws', 'docker',
                'git', 'linux', 'rest api', 'api', 'agile', 'scrum',
                'machine learning', 'data analysis', 'communication',
            },
            'highly_valued': {
                'kubernetes', 'react', 'node.js', 'django', 'flask', 'sql',
                'postgresql', 'mongodb', 'microservices', 'ci/cd', 'devops',
                'tensorflow', 'pytorch', 'cloud', 'aws', 'azure', 'gcp',
                'spring', 'react', 'angular', 'vue', 'typescript',
            },
            'differentiators': {
                'scala', 'kafka', 'spark', 'airflow', 'dbt', 'snowflake',
                'elasticsearch', 'redis', 'cassandra', 'terraform', 'ansible',
                'graphql', 'gRPC', 'machine learning', 'deep learning',
                'nlp', 'computer vision', 'llm', 'generative ai',
            },
        }

        # Industry-specific skill recommendations
        self.industry_skills = {
            'software_engineering': [
                'system design', 'distributed systems', 'clean code',
                'testing', 'code review', 'refactoring',
            ],
            'data_science': [
                'statistics', 'machine learning', 'deep learning',
                'data visualization', 'feature engineering', 'mlops',
            ],
            'devops': [
                'infrastructure as code', 'monitoring', 'logging',
                'security', 'backup', 'disaster recovery',
            ],
            'web_development': [
                'responsive design', 'accessibility', 'seo',
                'performance optimization', 'web security',
            ],
        }

    def generate_recommendations(
        self,
        ats_result: Dict,
        resume_text: str,
        job_description: str
    ) -> Dict[str, List[Dict]]:
        """
        Generate comprehensive recommendations.

        Args:
            ats_result: Result from ATSScorer
            resume_text: Full resume text
            job_description: Full job description

        Returns:
            Dictionary with categorized recommendations
        """
        recommendations = {
            'critical': [],
            'high_priority': [],
            'medium_priority': [],
            'tips': [],
        }

        skill_analysis = ats_result.get('skill_analysis', {})
        missing_skills = skill_analysis.get('missing_skills', [])
        matching_skills = skill_analysis.get('matching_skills', [])
        breakdown = ats_result.get('breakdown', {})

        # Critical recommendations (score below 60)
        if ats_result['overall_score'] < 60:
            recommendations['critical'].append({
                'title': 'Low ATS Score - Immediate Action Required',
                'description': (
                    f"Your current ATS score is {ats_result['overall_score']}/100. "
                    "This significantly reduces your chances of getting past initial screening."
                ),
                'action': 'Focus on adding missing critical skills and optimizing keyword placement.',
                'impact': 'High',
            })

        # Skill gap recommendations
        if missing_skills:
            self._add_skill_recommendations(
                missing_skills, recommendations, matching_skills
            )

        # Low component scores
        self._add_component_recommendations(breakdown, recommendations, resume_text)

        # Format recommendations
        self._add_format_recommendations(
            ats_result, recommendations, resume_text, job_description
        )

        # Keyword recommendations
        self._add_keyword_recommendations(
            breakdown.get('keyword_match_score', 0),
            recommendations,
            job_description
        )

        return recommendations

    def _add_skill_recommendations(
        self,
        missing_skills: List[str],
        recommendations: Dict,
        matching_skills: List[str]
    ):
        """Add skill-related recommendations."""
        missing_lower = {s.lower() for s in missing_skills}

        # Categorize missing skills by priority
        must_have_missing = missing_lower & self.skill_priorities['must_have']
        highly_valued_missing = missing_lower & self.skill_priorities['highly_valued']
        differentiators_missing = missing_lower & self.skill_priorities['differentiators']

        # Critical skills missing
        if must_have_missing:
            recommendations['critical'].append({
                'title': 'Missing Must-Have Skills',
                'description': (
                    f"You are missing {len(must_have_missing)} critical skills "
                    "that are explicitly required for this role."
                ),
                'action': f"Add these skills to your resume: {', '.join(sorted(must_have_missing))}",
                'impact': 'High',
                'skills': list(must_have_missing),
            })

        # Highly valued skills missing
        if highly_valued_missing:
            recommendations['high_priority'].append({
                'title': 'Missing Highly Valued Skills',
                'description': (
                    f"Consider adding these {len(highly_valued_missing)} skills "
                    "to strengthen your candidacy."
                ),
                'action': f"Highlight experience with: {', '.join(sorted(highly_valued_missing))}",
                'impact': 'Medium',
                'skills': list(highly_valued_missing),
            })

        # Differentiator skills missing
        if differentiators_missing:
            recommendations['medium_priority'].append({
                'title': 'Missing Differentiator Skills',
                'description': (
                    "These advanced skills can help you stand out from other candidates."
                ),
                'action': f"Consider learning or highlighting: {', '.join(sorted(differentiators_missing))}",
                'impact': 'Low',
                'skills': list(differentiators_missing),
            })

        # If few/no matching skills
        if len(matching_skills) < 3 and len(matching_skills) > 0:
            recommendations['high_priority'].append({
                'title': 'Low Skill Match Rate',
                'description': (
                    f"Only {len(matching_skills)} of your skills match the job requirements. "
                    "Your resume may not pass keyword filters."
                ),
                'action': 'Ensure your skills section includes all relevant technologies mentioned in the job description.',
                'impact': 'High',
            })

    def _add_component_recommendations(
        self,
        breakdown: Dict,
        recommendations: Dict,
        resume_text: str
    ):
        """Add recommendations based on score components."""
        # Low semantic similarity
        semantic_score = breakdown.get('semantic_similarity_score', 0)
        if semantic_score < 50:
            recommendations['high_priority'].append({
                'title': 'Low Semantic Match',
                'description': (
                    f"Your resume has only {semantic_score:.1f}% semantic similarity "
                    "with the job description. ATS systems may not recognize the relevance."
                ),
                'action': (
                    "Use more job-specific terminology and mirror the language used "
                    "in the job description."
                ),
                'impact': 'High',
            })
        elif semantic_score < 70:
            recommendations['medium_priority'].append({
                'title': 'Improve Semantic Relevance',
                'description': (
                    f"Your semantic similarity is {semantic_score:.1f}%. "
                    "There's room to better align your resume with the role."
                ),
                'action': (
                    "Review the job description and ensure your resume emphasizes "
                    "relevant experiences using similar wording."
                ),
                'impact': 'Medium',
            })

        # Low format score
        format_score = breakdown.get('format_score', 0)
        if format_score < 80:
            recommendations['high_priority'].append({
                'title': 'Resume Formatting Issues',
                'description': (
                    f"Your format score is {format_score:.1f}%. "
                    "ATS systems may have difficulty parsing your resume."
                ),
                'action': (
                    "Ensure your resume has clear section headers, proper bullet points, "
                    "and standard formatting. Avoid tables, images, or complex layouts."
                ),
                'impact': 'High',
            })

    def _add_format_recommendations(
        self,
        ats_result: Dict,
        recommendations: Dict,
        resume_text: str,
        job_description: str
    ):
        """Add resume format recommendations."""
        word_analysis = ats_result.get('word_analysis', {})
        resume_word_count = word_analysis.get('resume_word_count', 0)

        # Word count issues
        if resume_word_count < 200:
            recommendations['high_priority'].append({
                'title': 'Resume Too Short',
                'description': (
                    f"Your resume contains only {resume_word_count} words. "
                    "This may not provide enough information for ATS systems."
                ),
                'action': (
                    "Add more detail about your responsibilities, achievements, "
                    "and technical skills. Aim for 400-800 words."
                ),
                'impact': 'High',
            })
        elif resume_word_count > 1500:
            recommendations['tips'].append({
                'title': 'Resume May Be Too Long',
                'description': (
                    f"Your resume contains {resume_word_count} words. "
                    "Recruiters and ATS systems may only scan the first portions."
                ),
                'action': (
                    "Consider condensing to your most relevant experiences. "
                    "Keep your best matches at the top of each section."
                ),
                'impact': 'Low',
            })

        # Check for bullet points
        bullet_count = resume_text.count('•') + resume_text.count('-') + resume_text.count('*')
        if bullet_count < 5:
            recommendations['tips'].append({
                'title': 'Use Bullet Points',
                'description': "Your resume has few bullet points, making it harder to scan.",
                'action': "Use bullet points to list achievements and responsibilities. ATS systems favor structured content.",
                'impact': 'Low',
            })

    def _add_keyword_recommendations(
        self,
        keyword_score: float,
        recommendations: Dict,
        job_description: str
    ):
        """Add keyword optimization recommendations."""
        if keyword_score < 60:
            recommendations['critical'].append({
                'title': 'Keyword Optimization Needed',
                'description': (
                    f"Your keyword match score is only {keyword_score:.1f}%. "
                    "ATS systems filter resumes based on keyword matches."
                ),
                'action': (
                    "Carefully review the job description for required skills and "
                    "ensure each appears in your resume. Place key skills in both "
                    "your skills section and work descriptions."
                ),
                'impact': 'High',
            })
        elif keyword_score < 80:
            recommendations['medium_priority'].append({
                'title': 'Improve Keyword Placement',
                'description': (
                    f"Your keyword score is {keyword_score:.1f}%. "
                    "Strategic keyword placement can improve your visibility."
                ),
                'action': (
                    "Ensure keywords appear naturally in context, not just in a list. "
                    "Use them in your professional summary and work descriptions."
                ),
                'impact': 'Medium',
            })

    def get_learning_path(
        self,
        missing_skills: List[str]
    ) -> Dict[str, List[Dict]]:
        """
        Suggest learning paths for missing skills.

        Args:
            missing_skills: List of missing skills

        Returns:
            Categorized learning resources
        """
        learning_paths = {
            'quick_wins': [],
            'medium_effort': [],
            'long_term': [],
        }

        # Quick wins (1-2 weeks)
        quick_skills = {
            'docker': {'name': 'Docker', 'time': '1-2 weeks', 'resource': 'Docker Official Tutorial'},
            'git': {'name': 'Git', 'time': '1 week', 'resource': 'Git SCM'},
            'sql': {'name': 'SQL', 'time': '2 weeks', 'resource': 'SQLZoo / Mode SQL Tutorial'},
            'api': {'name': 'REST APIs', 'time': '1-2 weeks', 'resource': 'REST API Tutorial'},
            'aws': {'name': 'AWS Basics', 'time': '2-3 weeks', 'resource': 'AWS Cloud Practitioner'},
        }

        # Medium effort (1-2 months)
        medium_skills = {
            'kubernetes': {'name': 'Kubernetes', 'time': '4-6 weeks', 'resource': 'K8s Basics'},
            'react': {'name': 'React', 'time': '4-6 weeks', 'resource': 'React Documentation'},
            'python': {'name': 'Python', 'time': '2-3 months', 'resource': 'Python.org Tutorial'},
            'machine learning': {'name': 'Machine Learning', 'time': '2-3 months', 'resource': 'Andrew Ng ML Course'},
        }

        missing_lower = {s.lower() for s in missing_skills}

        for skill in missing_lower:
            if skill in quick_skills:
                learning_paths['quick_wins'].append(quick_skills[skill])
            elif skill in medium_skills:
                learning_paths['medium_effort'].append(medium_skills[skill])
            elif 'machine learning' in skill or 'ml' in skill:
                learning_paths['long_term'].append({
                    'name': skill.title(),
                    'time': '2-4 months',
                    'resource': 'Coursera / Fast.ai'
                })

        return learning_paths

    def generate_summary(
        self,
        ats_result: Dict,
        recommendations: Dict
    ) -> str:
        """Generate a human-readable summary of the analysis."""
        score = ats_result['overall_score']
        grade = ats_result.get('grade', 'N/A')
        skill_analysis = ats_result.get('skill_analysis', {})

        summary_parts = []

        # Overall assessment
        if score >= 80:
            summary_parts.append(
                f"Excellent match! Your resume scores {score}/100 (Grade: {grade}). "
                "You're well-positioned for this role."
            )
        elif score >= 70:
            summary_parts.append(
                f"Good match. Your resume scores {score}/100 (Grade: {grade}). "
                "With some improvements, you'll be a strong candidate."
            )
        elif score >= 60:
            summary_parts.append(
                f"Moderate match. Your resume scores {score}/100 (Grade: {grade}). "
                "Consider the recommendations below to improve your chances."
            )
        else:
            summary_parts.append(
                f"Low match. Your resume scores {score}/100 (Grade: {grade}). "
                "Significant improvements are needed to pass ATS screening."
            )

        # Skill match summary
        match_count = len(skill_analysis.get('matching_skills', []))
        missing_count = len(skill_analysis.get('missing_skills', []))
        summary_parts.append(
            f"You match {match_count} of the required skills and are missing {missing_count}."
        )

        # Priority items
        critical_count = len(recommendations.get('critical', []))
        if critical_count > 0:
            summary_parts.append(
                f"There are {critical_count} critical issues that need immediate attention."
            )

        return ' '.join(summary_parts)
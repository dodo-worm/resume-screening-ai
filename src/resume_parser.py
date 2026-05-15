"""
Resume Parser Module

Extracts structured information from resume text.
"""

import re
from typing import Dict, List, Optional


class ResumeParser:
    """Parse structured information from resume text."""

    def __init__(self):
        self.section_headers = {
            'experience': ['experience', 'work experience', 'work history', 'employment', 'professional experience'],
            'education': ['education', 'academic', 'qualifications', 'academic background'],
            'skills': ['skills', 'technical skills', 'technologies', 'competencies', 'expertise'],
            'projects': ['projects', 'personal projects', 'portfolio', 'project experience'],
            'certifications': ['certifications', 'certificates', 'licenses', 'credentials'],
            'summary': ['summary', 'objective', 'profile', 'about', 'professional summary'],
        }

        self.degree_patterns = [
            r'\b(Ph\.?D\.?|Doctor of Philosophy)\b',
            r'\b(M\.?S\.?|Master of Science)\b',
            r'\b(M\.?A\.?|Master of Arts)\b',
            r'\b(M\.?B\.?A\.?|Master of Business Administration)\b',
            r'\b(B\.?S\.?|Bachelor of Science)\b',
            r'\b(B\.?A\.?|Bachelor of Arts)\b',
            r'\b(B\.?E\.?|Bachelor of Engineering)\b',
            r'\b(B\.?Tech\.?|Bachelor of Technology)\b',
        ]

        self.field_patterns = [
            r'(Computer Science|Software Engineering|Information Technology|Electrical|Mechanical|Civil|Chemical|Business|Finance|Economics|Mathematics|Physics|Chemistry|Biology|Psychology)',
        ]

        self.cert_patterns = [
            r'(AWS|Azure|GCP|Google Cloud)',
            r'(PMP|CPA|CFA|ACCA)',
            r'(Cisco|CCNA|CCNP|CompTIA)',
            r'(Scrum Master|Agile|CSM|PMI)',
            r'(Oracle|SQL|Cassandra)',
        ]

    def extract_name(self, text: str) -> Optional[str]:
        """Extract candidate name from resume text."""
        lines = text.split('\n')

        for i, line in enumerate(lines[:10]):
            line = line.strip()
            if 2 < len(line) < 50:
                if not any(header in line.lower() for header in ['experience', 'education', 'skills', 'projects']):
                    if not re.search(r'\d{3,}', line):
                        if not re.search(r'@', line):
                            words = line.split()
                            if 1 < len(words) < 5:
                                if re.match(r'^[A-Za-z\s\.\-]+$', line):
                                    return line

        return None

    def extract_email(self, text: str) -> Optional[str]:
        """Extract email address from text."""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(email_pattern, text)
        return match.group(0) if match else None

    def extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text."""
        phone_patterns = [
            r'\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}',
            r'\+?[0-9]{1,3}[-.\s]?[0-9]{2,4}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}',
        ]
        for pattern in phone_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None

    def extract_education(self, text: str) -> List[Dict[str, str]]:
        """Extract education history from resume."""
        education = []
        education_section = self._extract_section(text, 'education')
        sections_to_search = [education_section, text] if education_section else [text]

        for section in sections_to_search:
            if not section:
                continue

            for degree_pattern in self.degree_patterns:
                matches = re.finditer(degree_pattern, section, re.IGNORECASE)
                for match in matches:
                    degree = match.group(0)
                    context_start = max(0, match.start() - 100)
                    context_end = min(len(section), match.end() + 100)
                    context = section[context_start:context_end]

                    edu_entry = {
                        'degree': degree,
                        'field': '',
                        'institution': '',
                        'year': '',
                    }

                    for field_pattern in self.field_patterns:
                        field_match = re.search(field_pattern, context, re.IGNORECASE)
                        if field_match:
                            edu_entry['field'] = field_match.group(1)
                            break

                    institution_patterns = [
                        r'((?:University|College|Institute|School)\s+(?:of\s+)?[A-Z][a-zA-Z\s]+)',
                        r'([A-Z][a-zA-Z\s]+(?:University|College|Institute))',
                    ]
                    for inst_pattern in institution_patterns:
                        inst_match = re.search(inst_pattern, context)
                        if inst_match:
                            edu_entry['institution'] = inst_match.group(1).strip()
                            break

                    year_match = re.search(r'(19|20)\d{2}', context)
                    if year_match:
                        edu_entry['year'] = year_match.group(0)

                    if edu_entry not in education:
                        education.append(edu_entry)

        return education

    def extract_experience(self, text: str) -> List[Dict[str, str]]:
        """Extract work experience from resume."""
        experience = []
        experience_section = self._extract_section(text, 'experience')

        if not experience_section:
            return experience

        entries = re.split(r'(?:\n\s*){2,}(?=[A-Z])', experience_section)

        for entry in entries:
            entry = entry.strip()
            if len(entry) < 20:
                continue

            exp_entry = {
                'title': '',
                'company': '',
                'duration': '',
                'description': entry,
            }

            lines = entry.split('\n')
            if lines:
                first_line = lines[0].strip()
                first_line = re.sub(r'\s*[-|–]\s*.*$', '', first_line)
                if len(first_line) < 100:
                    exp_entry['title'] = first_line

            duration_pattern = r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+)?(19|20)\d{2}\s*[-–]\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|Present|Current)[a-z]*\.?\s+)?(Present|Current|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+)?(19|20)\d{2}'
            duration_match = re.search(duration_pattern, entry, re.IGNORECASE)
            if duration_match:
                exp_entry['duration'] = duration_match.group(0)

            if exp_entry['title'] or exp_entry['description']:
                experience.append(exp_entry)

        return experience

    def extract_projects(self, text: str) -> List[Dict[str, str]]:
        """Extract projects from resume."""
        projects = []
        projects_section = self._extract_section(text, 'projects')

        if not projects_section:
            return projects

        entries = re.split(r'(?:\n\s*){2,}', projects_section)

        for entry in entries:
            entry = entry.strip()
            if len(entry) < 15:
                continue

            proj_entry = {
                'name': '',
                'description': entry,
                'technologies': [],
            }

            lines = entry.split('\n')
            if lines:
                proj_entry['name'] = lines[0].strip().rstrip(':')

            tech_patterns = [
                r'\b(Python|Java|JavaScript|TypeScript|C\+\+|C#|Ruby|Go|Rust|Swift|Kotlin|PHP|Scala|R|MATLAB)\b',
                r'\b(React|Angular|Vue|Django|Flask|Spring|Rails|Laravel|Node\.js|Express)\b',
                r'\b(AWS|Azure|GCP|Docker|Kubernetes|Terraform|Jenkins|CircleCI|GitHub)\b',
                r'\b(MySQL|PostgreSQL|MongoDB|Redis|Elasticsearch|Cassandra|DynamoDB)\b',
            ]

            technologies = []
            for pattern in tech_patterns:
                matches = re.findall(pattern, entry, re.IGNORECASE)
                technologies.extend(matches)

            proj_entry['technologies'] = list(set(technologies))
            projects.append(proj_entry)

        return projects

    def extract_certifications(self, text: str) -> List[Dict[str, str]]:
        """Extract certifications from resume."""
        certifications = []
        cert_section = self._extract_section(text, 'certifications')

        section_to_parse = cert_section if cert_section else text

        for cert_pattern in self.cert_patterns:
            matches = re.finditer(cert_pattern, section_to_parse, re.IGNORECASE)
            for match in matches:
                cert_text = match.group(0)
                context_start = max(0, match.start() - 50)
                context_end = min(len(section_to_parse), match.end() + 50)
                context = section_to_parse[context_start:context_end]

                cert_entry = {
                    'name': cert_text,
                    'issuer': '',
                    'year': '',
                }

                year_match = re.search(r'(19|20)\d{2}', context)
                if year_match:
                    cert_entry['year'] = year_match.group(0)

                certifications.append(cert_entry)

        return certifications

    def extract_summary(self, text: str) -> Optional[str]:
        """Extract professional summary from resume."""
        summary_section = self._extract_section(text, 'summary')
        return summary_section.strip() if summary_section else None

    def _extract_section(self, text: str, section_type: str) -> Optional[str]:
        """Extract a specific section from the resume text."""
        if section_type not in self.section_headers:
            return None

        headers = self.section_headers[section_type]

        for header in headers:
            patterns = [
                rf'^{header}[\s:]*\n',
                rf'^{header}[\s:]*$',
                rf'\n{header}[\s:]*\n',
                rf'\n{header}[\s:]*$',
            ]

            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
                if match:
                    start = match.end()
                    next_header = None
                    for other_type, other_headers in self.section_headers.items():
                        if other_type == section_type:
                            continue
                        for other_header in other_headers:
                            next_match = re.search(
                                rf'\n{other_header}[\s:]*',
                                text[start:],
                                re.IGNORECASE
                            )
                            if next_match and (next_header is None or next_match.start() < next_header[0]):
                                next_header = (start + next_match.start(), other_header)

                    end = next_header[0] if next_header else len(text)
                    section_text = text[start:end].strip()
                    if section_text:
                        return section_text

        return None

    def parse(self, text: str) -> Dict[str, any]:
        """Parse all information from resume text."""
        parsed = {
            'raw_text': text,
            'name': self.extract_name(text),
            'email': self.extract_email(text),
            'phone': self.extract_phone(text),
            'education': self.extract_education(text),
            'experience': self.extract_experience(text),
            'projects': self.extract_projects(text),
            'certifications': self.extract_certifications(text),
            'summary': self.extract_summary(text),
        }

        return parsed
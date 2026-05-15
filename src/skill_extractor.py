"""
Skill Extractor Module

Extracts technical skills from text using predefined skill dictionaries.
"""

import re
from typing import Dict, List, Set


class SkillExtractor:
    """Extract technical skills from text using pattern matching."""

    def __init__(self):
        self.skills = {
            'programming_languages': {
                'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'C',
                'Ruby', 'Go', 'Rust', 'Swift', 'Kotlin', 'PHP', 'Scala', 'R',
                'MATLAB', 'Perl', 'Haskell', 'Erlang', 'Elixir', 'Clojure',
                'F#', 'Dart', 'Objective-C', 'Assembly', 'Lua', 'Shell', 'Bash',
                'PowerShell', 'Groovy', 'Julia', 'Fortran', 'COBOL', 'Lisp',
                'SQL', 'HTML', 'CSS', 'SASS', 'LESS', 'XML', 'JSON', 'YAML', 'TOML', 'GraphQL',
            },
            'frameworks': {
                'React', 'React.js', 'Angular', 'Vue', 'Vue.js', 'Svelte',
                'Node.js', 'Express', 'Django', 'Flask', 'FastAPI', 'Spring',
                'Spring Boot', 'Rails', 'Ruby on Rails', 'Laravel', 'CakePHP',
                'ASP.NET', '.NET', 'Next.js', 'Nuxt', 'Gatsby', 'SvelteKit',
                'Remix', 'Express.js', 'Koa', 'Fastify', 'Play', 'Spark',
                'Hadoop', 'TensorFlow', 'PyTorch', 'Keras', 'JAX',
                'Flutter', 'React Native', 'Xamarin', 'Ionic', 'Electron',
            },
            'databases': {
                'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Elasticsearch',
                'Cassandra', 'DynamoDB', 'SQLite', 'Oracle', 'SQL Server',
                'MariaDB', 'Neo4j', 'CouchDB', 'Couchbase', 'Firebase',
                'Supabase', 'PlanetScale', 'Snowflake', 'BigQuery', 'Redshift',
                'TimescaleDB', 'InfluxDB', 'Memcached',
            },
            'cloud_platforms': {
                'AWS', 'Amazon Web Services', 'Azure', 'Microsoft Azure',
                'GCP', 'Google Cloud', 'Google Cloud Platform', 'Heroku',
                'DigitalOcean', 'Vultr', 'Linode', 'Cloudflare', 'Netlify',
                'Vercel', 'Render', 'Firebase', 'AWS Lambda', 'Azure Functions',
                'EC2', 'S3', 'EBS', 'RDS', 'ECS', 'EKS', 'Lambda', 'SQS', 'SNS',
            },
            'devops_tools': {
                'Docker', 'Kubernetes', 'K8s', 'Helm', 'Terraform', 'Ansible',
                'Jenkins', 'CircleCI', 'GitHub Actions', 'GitLab CI', 'Travis CI',
                'AWS CodePipeline', 'Azure DevOps', 'TeamCity', 'Bamboo',
                'Prometheus', 'Grafana', 'ELK', 'Elastic Stack', 'Splunk',
                'Datadog', 'New Relic', 'PagerDuty', 'Nagios',
                'Git', 'SVN', 'Bitbucket', 'GitHub', 'GitLab',
                'Nginx', 'Apache', 'HAProxy', 'Traefik',
            },
            'data_science_ml': {
                'Machine Learning', 'Deep Learning', 'NLP', 'Computer Vision',
                'Data Science', 'Data Analysis', 'Data Engineering',
                'Pandas', 'NumPy', 'SciPy', 'Scikit-learn', 'Sklearn',
                'TensorFlow', 'PyTorch', 'Keras', 'JAX', 'MLflow',
                'Kubeflow', 'MLOps', 'Apache Spark', 'Databricks',
                'Tableau', 'Power BI', 'Looker', 'Qlik', 'dbt',
                'ETL', 'ELT', 'Data Pipeline', 'Data Warehouse', 'Data Lake',
                'A/B Testing', 'Statistics', 'Hugging Face', 'LangChain', 'OpenAI', 'GPT', 'LLM',
            },
            'mobile_development': {
                'iOS', 'Android', 'React Native', 'Flutter', 'Xamarin',
                'Swift', 'Objective-C', 'Kotlin', 'Java', 'Dart',
                'Xcode', 'Android Studio', 'React Native CLI', 'Expo',
                'App Store', 'Google Play', 'Mobile Development',
                'Responsive Design', 'PWA', 'Progressive Web App',
            },
            'testing': {
                'Unit Testing', 'Integration Testing', 'E2E Testing',
                'Test Driven Development', 'TDD', 'BDD',
                'Selenium', 'Cypress', 'Playwright', 'Jest', 'Mocha', 'Chai',
                'PyTest', 'JUnit', 'TestNG', 'RSpec', 'Cucumber',
                'Robot Framework', 'Postman', 'SoapUI', 'JMeter',
            },
            'agile_methodologies': {
                'Agile', 'Scrum', 'Kanban', 'SAFe', 'LeSS', 'XP',
                'JIRA', 'Confluence', 'Linear', 'Asana', 'Monday.com',
                'Trello', 'Notion', 'Slack', 'Microsoft Teams',
            },
            'networking_security': {
                'TCP/IP', 'HTTP', 'HTTPS', 'DNS', 'DHCP', 'VPN',
                'Firewall', 'Security', 'Cybersecurity', 'Penetration Testing',
                'OWASP', 'SSL', 'TLS', 'SSH', 'REST', 'GraphQL', 'gRPC',
                'WebSocket', 'OAuth', 'JWT', 'SAML', 'LDAP',
                'Encryption', 'Authentication', 'Authorization',
                'Load Balancer', 'CDN', 'WAF', 'DDOS',
            },
        }

        self._build_patterns()

    def _build_patterns(self):
        """Build regex patterns for each skill category."""
        self.patterns = {}

        for category, skills in self.skills.items():
            sorted_skills = sorted(skills, key=len, reverse=True)
            pattern_str = r'\b(' + '|'.join(re.escape(s) for s in sorted_skills) + r')\b'
            self.patterns[category] = re.compile(pattern_str, re.IGNORECASE)

    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract skills from text."""
        extracted = {category: [] for category in self.skills.keys()}

        for category, pattern in self.patterns.items():
            matches = pattern.findall(text)
            seen = set()
            for match in matches:
                skill_normalized = match.strip()
                key = skill_normalized.lower()
                if key not in seen:
                    seen.add(key)
                    extracted[category].append(skill_normalized)

        return extracted

    def extract_all_skills(self, text: str) -> List[str]:
        """Extract all skills as a flat list."""
        extracted = self.extract_skills(text)
        all_skills = []

        for category_skills in extracted.values():
            all_skills.extend(category_skills)

        return list(set(all_skills))

    def get_skills_by_category(self, text: str, category: str) -> List[str]:
        """Get skills from a specific category."""
        extracted = self.extract_skills(text)
        return extracted.get(category, [])

    def compare_skills(self, resume_skills: List[str], job_skills: List[str]) -> Dict[str, any]:
        """Compare skills between resume and job description."""
        resume_set = {s.lower() for s in resume_skills}
        job_set = {s.lower() for s in job_skills}

        matching = resume_set & job_set
        missing = job_set - resume_set
        extra = resume_set - job_set

        match_rate = len(matching) / len(job_set) * 100 if job_set else 0

        return {
            'matching_skills': [s.title() for s in matching],
            'missing_skills': [s.title() for s in missing],
            'extra_skills': [s.title() for s in extra],
            'match_count': len(matching),
            'missing_count': len(missing),
            'match_rate': round(match_rate, 2),
        }

    def get_critical_skills(self, job_skills: List[str]) -> List[str]:
        """Identify critical skills from job description."""
        critical = []
        for skill in job_skills:
            if skill.lower() in ['python', 'java', 'javascript', 'sql', 'aws', 'docker', 'kubernetes']:
                critical.append(skill)
        return critical
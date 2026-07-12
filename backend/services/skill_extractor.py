import re

SKILLS = [
    # Programming
    'python','java','javascript','typescript','c++','c#','ruby','go','kotlin',
    'swift','r','scala','php','matlab','rust',
    # Web
    'html','css','react','angular','vue','nodejs','express','django','flask',
    'fastapi','spring','laravel','bootstrap','tailwind',
    # Database
    'mysql','postgresql','mongodb','sqlite','oracle','redis','firebase',
    'dynamodb','elasticsearch','cassandra',
    # Cloud / DevOps
    'aws','azure','gcp','docker','kubernetes','terraform','ansible',
    'jenkins','git','github','gitlab','linux','bash','ci/cd',
    # AI / ML
    'machine learning','deep learning','nlp','computer vision',
    'tensorflow','pytorch','keras','scikit-learn','pandas','numpy',
    'matplotlib','opencv','transformers','bert','langchain','faiss',
    'spacy','nltk','llm','rag','hugging face',
    # Data
    'data analysis','data science','data engineering','etl',
    'power bi','tableau','excel','hadoop','spark','kafka',
    # Tools
    'rest api','graphql','postman','jira','figma','selenium',
    'pytest','agile','scrum',
    # Soft
    'leadership','teamwork','communication','problem solving',
    'project management','critical thinking','time management',
]

class SkillExtractor:
    def __init__(self):
        self._skills = sorted(SKILLS, key=len, reverse=True)

    def extract(self, text):
        tl = text.lower()
        found = []
        for skill in self._skills:
            if re.search(r'\b' + re.escape(skill) + r'\b', tl):
                found.append(skill)
        return found

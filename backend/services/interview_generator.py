import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

GENERIC_QS = [
    "Tell me about yourself and your professional background.",
    "What are your greatest strengths and how do they apply to this role?",
    "Describe a challenging project you worked on and how you overcame obstacles.",
    "How do you prioritise tasks when working on multiple projects?",
    "Where do you see yourself in 5 years?",
    "Why are you interested in this position?",
    "Describe your experience working in a team environment.",
    "How do you handle constructive feedback?",
    "Tell me about a time you demonstrated leadership.",
    "What is your approach to learning new technologies?",
]

SKILL_QS = {
    'python':          "Explain the difference between a list and a tuple in Python.",
    'machine learning':"Walk me through building a machine learning model end-to-end.",
    'sql':             "How would you optimise a slow SQL query?",
    'react':           "Explain React's useEffect hook and when you would use it.",
    'docker':          "How does containerisation with Docker improve development workflows?",
    'aws':             "Describe your experience with AWS services in production.",
    'git':             "Explain your Git branching strategy for team projects.",
    'deep learning':   "What is the vanishing gradient problem and how do you solve it?",
    'nlp':             "How would you build a text classification model from scratch?",
    'rest api':        "What are REST API best practices you follow?",
    'data analysis':   "Walk me through how you approach a new data analysis problem.",
    'django':          "What is Django's ORM and how does it help with database queries?",
    'tensorflow':      "What is the difference between TensorFlow and PyTorch?",
}

class InterviewGenerator:
    def generate(self, resume_text, job_description='', count=10):
        try:
            qs = self._ai_generate(resume_text, job_description, count)
            if qs and len(qs) >= 3:
                return qs[:count]
        except Exception:
            pass
        return self._rule_based(resume_text, count)

    def _ai_generate(self, resume_text, jd, count):
        import sys, os
        sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
        from config import Config
        prompt = f"""Generate exactly {count} interview questions for a candidate based on this resume.
Make them specific, technical where relevant, and include behavioural questions.
Return ONLY a numbered list, nothing else.

RESUME:
{resume_text[:2000]}
"""
        if jd:
            prompt += f"\nJOB DESCRIPTION:\n{jd[:800]}"

        if Config.AI_PROVIDER == 'gemini' and Config.GEMINI_API_KEY:
            import google.generativeai as genai
            genai.configure(api_key=Config.GEMINI_API_KEY)
            resp = genai.GenerativeModel('gemini-1.5-flash').generate_content(prompt)
            return self._parse(resp.text)
        elif Config.AI_PROVIDER == 'openai' and Config.OPENAI_API_KEY:
            from openai import OpenAI
            resp = OpenAI(api_key=Config.OPENAI_API_KEY).chat.completions.create(
                model='gpt-3.5-turbo',
                messages=[{'role':'user','content':prompt}],
                max_tokens=800
            )
            return self._parse(resp.choices[0].message.content)
        return []

    def _rule_based(self, resume_text, count):
        qs = list(GENERIC_QS)
        tl = resume_text.lower()
        for skill, q in SKILL_QS.items():
            if skill in tl:
                qs.insert(2, q)
        return list(dict.fromkeys(qs))[:count]

    def _parse(self, text):
        lines = text.strip().split('\n')
        result = []
        for line in lines:
            clean = re.sub(r'^[\d]+[.)]\s*', '', line).strip()
            if clean and len(clean) > 10:
                result.append(clean)
        return result

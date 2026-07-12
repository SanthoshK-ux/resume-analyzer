import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

class JDMatcher:
    _model = None

    def __init__(self):
        try:
            from sentence_transformers import SentenceTransformer
            if JDMatcher._model is None:
                JDMatcher._model = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception:
            JDMatcher._model = None

    def similarity_score(self, resume_text, jd_text):
        if not resume_text or not jd_text:
            return 0.0
        try:
            if JDMatcher._model:
                from sentence_transformers import util
                e1 = JDMatcher._model.encode(resume_text[:512], convert_to_tensor=True)
                e2 = JDMatcher._model.encode(jd_text[:512],     convert_to_tensor=True)
                score = float(util.cos_sim(e1, e2))
            else:
                score = self._tfidf(resume_text, jd_text)
            return round(min(score * 100, 100), 2)
        except Exception:
            return round(self._tfidf(resume_text, jd_text) * 100, 2)

    def _tfidf(self, t1, t2):
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.metrics.pairwise import cosine_similarity
            m = TfidfVectorizer(stop_words='english').fit_transform([t1, t2])
            return float(cosine_similarity(m[0], m[1])[0][0])
        except Exception:
            return 0.0

    def get_recommendations(self, missing_skills):
        MAP = {
            'docker':          'Learn Docker — docs.docker.com',
            'kubernetes':      'Kubernetes Basics — kubernetes.io',
            'aws':             'AWS Free Tier + Cloud Practitioner',
            'machine learning':'ML Crash Course — Google Developers',
            'deep learning':   'Deep Learning Specialisation — Coursera',
            'react':           'React Tutorial — react.dev',
            'python':          'Python for Everybody — Coursera',
            'sql':             'SQL Tutorial — w3schools.com',
            'git':             'Git Handbook — docs.github.com',
            'tensorflow':      'TensorFlow Tutorials — tensorflow.org',
            'nlp':             'NLP with Python — NLTK Book (free online)',
            'azure':           'Azure Fundamentals — Microsoft Learn',
            'gcp':             'Google Cloud Skills Boost',
        }
        recs = []
        for skill in missing_skills[:8]:
            rec = MAP.get(skill.lower())
            if rec:
                recs.append(f"Learn {skill.title()}: {rec}")
            else:
                recs.append(f"Add {skill.title()} to your skill set — search for online tutorials.")
        return recs

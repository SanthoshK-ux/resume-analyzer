import re

class ATSScorer:
    SECTIONS = ['experience','education','skills','summary','objective',
                'projects','certifications','contact','profile','languages']
    ACTION_VERBS = ['developed','built','designed','implemented','managed','led',
                    'created','optimised','improved','delivered','achieved',
                    'automated','deployed','analysed','reduced','increased']

    def calculate(self, resume_text, job_description=''):
        """Return total ATS score (0–100)."""
        bd = self._compute_breakdown(resume_text, job_description)
        return min(round(sum(bd.values()), 2), 100.0)

    def breakdown(self, resume_text, job_description=''):
        """Return dict of per-category scores for radar chart."""
        bd = self._compute_breakdown(resume_text, job_description)
        # Normalise each category to 0–100 for radar chart display
        maxes = {
            'contact':        15,
            'sections':       20,
            'keywords':       25,
            'formatting':     20,
            'action_verbs':   10,
            'achievements':   10,
        }
        return {k: round(min((bd.get(k, 0) / maxes[k]) * 100, 100), 1) for k in maxes}

    def _compute_breakdown(self, resume_text, job_description=''):
        return {
            'contact':      self._contact(resume_text),
            'sections':     self._sections(resume_text),
            'keywords':     self._keywords(resume_text, job_description),
            'formatting':   self._formatting(resume_text),
            'action_verbs': self._action_verbs(resume_text),
            'achievements': self._quantifications(resume_text),
        }

    def _contact(self, t):
        pts = 0
        if re.search(r'[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}', t): pts += 5
        if re.search(r'\+?\d[\d\s\-().]{7,}', t):           pts += 5
        if re.search(r'linkedin\.com', t, re.I):             pts += 3
        if re.search(r'github\.com',   t, re.I):             pts += 2
        return min(pts, 15)

    def _sections(self, t):
        tl = t.lower()
        found = sum(1 for kw in self.SECTIONS if kw in tl)
        return min((found / 3) * 20, 20)

    def _keywords(self, t, jd):
        if not jd:
            generic = ['python','java','sql','api','machine learning','data',
                       'cloud','agile','git','docker']
            tl = t.lower()
            hits = sum(1 for kw in generic if kw in tl)
            return min((hits / len(generic)) * 15, 15)
        jd_words   = set(re.findall(r'\b[a-zA-Z]{3,}\b', jd.lower()))
        txt_words  = set(re.findall(r'\b[a-zA-Z]{3,}\b', t.lower()))
        if not jd_words: return 0
        return min((len(jd_words & txt_words) / len(jd_words)) * 25, 25)

    def _formatting(self, t):
        pts = 20.0
        lines = t.split('\n')
        long_lines = sum(1 for l in lines if len(l) > 200)
        pts -= min((long_lines / max(len(lines),1)) * 10, 10)
        words = len(t.split())
        if words < 200:    pts -= 8
        elif words < 400:  pts -= 4
        elif words > 2000: pts -= 3
        return max(pts, 0)

    def _action_verbs(self, t):
        tl = t.lower()
        hits = sum(1 for v in self.ACTION_VERBS if v in tl)
        return min((hits / 5) * 10, 10)

    def _quantifications(self, t):
        m = re.findall(r'\d+[\s]?(%|percent|x\b|times|hours?|days?|months?|users?|k\b)', t, re.I)
        return min(len(m) * 2, 10)

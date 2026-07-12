import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

class AIFeedback:
    def generate(self, resume_text, job_description='', ats_score=0):
        try:
            fb = self._ai(resume_text, job_description, ats_score)
            if fb:
                return fb
        except Exception:
            pass
        return self._rule_based(resume_text, ats_score)

    def _ai(self, resume_text, jd, ats_score):
        from config import Config
        prompt = f"""You are an expert resume coach. Analyse this resume (ATS Score: {ats_score}/100).
Provide feedback in exactly these 5 sections:
1. Overall Summary (2-3 sentences)
2. Strengths (3 bullet points)
3. Areas for Improvement (3 bullet points)
4. Formatting Suggestions (2 points)
5. Action Items (4 specific next steps)

RESUME:
{resume_text[:2500]}
"""
        if jd:
            prompt += f"\nJOB DESCRIPTION:\n{jd[:800]}"

        if Config.AI_PROVIDER == 'gemini' and Config.GEMINI_API_KEY:
            import google.generativeai as genai
            genai.configure(api_key=Config.GEMINI_API_KEY)
            resp = genai.GenerativeModel('gemini-1.5-flash').generate_content(prompt)
            return resp.text
        elif Config.AI_PROVIDER == 'openai' and Config.OPENAI_API_KEY:
            from openai import OpenAI
            resp = OpenAI(api_key=Config.OPENAI_API_KEY).chat.completions.create(
                model='gpt-3.5-turbo',
                messages=[{'role':'user','content':prompt}],
                max_tokens=1000
            )
            return resp.choices[0].message.content
        return None

    def _rule_based(self, resume_text, ats_score):
        tl = resume_text.lower()
        strengths, improvements, actions = [], [], []

        if '@' in resume_text:
            strengths.append("Contact information is clearly present.")
        if any(k in tl for k in ['python','java','javascript','sql']):
            strengths.append("Relevant technical skills are highlighted.")
        if any(k in tl for k in ['project','built','developed','implemented']):
            strengths.append("Hands-on project experience is mentioned.")
        if any(k in tl for k in ['linkedin','github']):
            strengths.append("Professional profile links included.")
        if not strengths:
            strengths.append("Resume has basic structure in place.")

        if ats_score < 60:
            improvements.append("ATS score is low — add more relevant keywords from job descriptions.")
        if not any(c.isdigit() for c in resume_text[:1000]):
            improvements.append("Add quantified achievements (e.g., 'Improved performance by 30%').")
        if 'summary' not in tl and 'objective' not in tl:
            improvements.append("Add a professional summary at the top of your resume.")
        if len(resume_text.split()) < 300:
            improvements.append("Resume is too brief — expand on experiences and responsibilities.")
        if not improvements:
            improvements.append("Minor keyword optimisation can push your score higher.")

        actions.append("Tailor your resume keywords to each specific job description.")
        actions.append("Use strong action verbs (Built, Led, Optimised, Delivered).")
        actions.append("Keep resume to 1-2 pages with consistent formatting.")
        actions.append("Proofread carefully for grammar and spelling errors.")

        return {
            "Overall Summary":        f"Your resume scored {ats_score}/100 on ATS criteria. With targeted improvements, it can stand out significantly to recruiters.",
            "Strengths":              strengths,
            "Areas for Improvement":  improvements,
            "Formatting Suggestions": [
                "Use a clean single-column layout for best ATS compatibility.",
                "Use standard fonts (Arial, Calibri) and avoid tables/images in PDF."
            ],
            "Action Items": actions
        }

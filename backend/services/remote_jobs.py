import html
import json
import re
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


REMOTE_OK_API = 'https://remoteok.com/api'
REMOTE_OK_HOSTS = {'remoteok.com', 'www.remoteok.com'}
GLOBAL_LOCATION_MARKERS = (
    'worldwide', 'anywhere', 'global', 'any country', 'all countries',
    'apac', 'asia',
)
MAX_RESPONSE_BYTES = 12 * 1024 * 1024


class RemoteJobFeedError(RuntimeError):
    pass


def _clean_text(value, max_length=4000):
    if not isinstance(value, str):
        return ''
    text = html.unescape(re.sub(r'<[^>]*>', ' ', value))
    return ' '.join(text.split())[:max_length]


def _safe_job_url(value):
    if not isinstance(value, str):
        return ''
    parsed = urlparse(value)
    if (
        parsed.scheme.lower() != 'https'
        or parsed.netloc.lower() not in REMOTE_OK_HOSTS
        or not parsed.path.startswith('/remote-jobs/')
    ):
        return ''
    return value


def _location_matches(job_location, preferred_location):
    candidate = _clean_text(job_location, 200).casefold()
    if not candidate:
        return True

    preferences = [
        item.strip().casefold()
        for item in re.split(r'[,;/]', preferred_location)
        if item.strip()
    ]
    if any(item in candidate for item in preferences):
        return True
    if any(marker in candidate for marker in GLOBAL_LOCATION_MARKERS):
        return True
    return candidate in {'remote', 'remote-only'}


def _posted_at(value):
    if not isinstance(value, str) or not value.strip():
        return '', 0
    try:
        published = datetime.fromisoformat(value.strip().replace('Z', '+00:00'))
    except ValueError:
        return '', 0
    if published.tzinfo is None:
        published = published.replace(tzinfo=timezone.utc)
    return published.isoformat(), published.timestamp()


def _normalize_job(job, skills, preferred_location):
    title = _clean_text(job.get('position') or job.get('title'), 200)
    company = _clean_text(job.get('company'), 160)
    location = _clean_text(job.get('location'), 200)
    job_id = str(job.get('id', ''))[:80]
    job_url = _safe_job_url(job.get('url'))
    if (
        not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', job_id)
        or not title
        or not company
        or not job_url
        or not _location_matches(location, preferred_location)
    ):
        return None

    raw_tags = job.get('tags')
    tags = [_clean_text(tag, 60) for tag in raw_tags[:12] if isinstance(tag, str)] if isinstance(raw_tags, list) else []
    description = _clean_text(job.get('description'), 30000)
    searchable_text = ' '.join([title, ' '.join(tags), description]).casefold()

    matched_skills = []
    for skill in skills:
        clean_skill = _clean_text(skill, 80)
        if clean_skill and re.search(
            rf'(?<!\w){re.escape(clean_skill.casefold())}(?!\w)',
            searchable_text,
        ):
            matched_skills.append(clean_skill)

    unique_skills = list(dict.fromkeys(matched_skills))
    score = round(100 * len(unique_skills) / len(skills), 1) if skills else 0
    posted_at, posted_epoch = _posted_at(job.get('date'))
    return {
        'id': job_id,
        'title': title,
        'company': company,
        'location': location or 'Remote — location not specified',
        'tags': tags,
        'matched_skills': unique_skills,
        'match_score': score,
        'posted_at': posted_at,
        'job_url': job_url,
        '_posted_epoch': posted_epoch,
    }


def _fetch_remoteok_jobs():
    request = Request(
        REMOTE_OK_API,
        headers={
            'Accept': 'application/json',
            'User-Agent': 'AI-Resume-Analyzer/1.0',
        },
    )
    try:
        with urlopen(request, timeout=12) as response:
            payload = response.read(MAX_RESPONSE_BYTES + 1)
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RemoteJobFeedError('The Remote OK job feed is unavailable.') from exc

    if len(payload) > MAX_RESPONSE_BYTES:
        raise RemoteJobFeedError('The Remote OK job feed response was too large.')
    try:
        jobs = json.loads(payload.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RemoteJobFeedError('The Remote OK job feed returned invalid data.') from exc
    if not isinstance(jobs, list):
        raise RemoteJobFeedError('The Remote OK job feed returned an unexpected response.')
    return jobs


def find_remote_jobs(skills, preferred_location):
    normalized_skills = list(dict.fromkeys(
        skill.strip() for skill in skills
        if isinstance(skill, str) and skill.strip()
    ))[:50]
    jobs = []
    seen_ids = set()
    for raw_job in _fetch_remoteok_jobs():
        if not isinstance(raw_job, dict) or not raw_job.get('id'):
            continue
        job = _normalize_job(raw_job, normalized_skills, preferred_location)
        if not job or job['id'] in seen_ids:
            continue
        seen_ids.add(job['id'])
        jobs.append(job)

    jobs.sort(key=lambda job: (job['match_score'], job['_posted_epoch']), reverse=True)
    for job in jobs:
        job.pop('_posted_epoch')
    return jobs[:20]

import re
import trafilatura
import yt_dlp


def detect_url_type(url: str) -> str:
    if re.search(r"youtube\.com|youtu\.be", url):
        return "youtube"
    if re.search(r"instagram\.com", url):
        return "instagram"
    if re.search(r"tiktok\.com", url):
        return "tiktok"
    if re.search(r"linkedin\.com", url):
        return "linkedin"
    return "article"


def scrape_article(url: str) -> str:
    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        raise ValueError("Nie udało się pobrać strony")
    text = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
    if not text:
        raise ValueError("Nie znaleziono treści na stronie")
    return text[:8000]


def scrape_youtube(url: str) -> str:
    ydl_opts = {
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": ["pl", "en"],
        "skip_download": True,
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        description = info.get("description", "")
        title = info.get("title", "")
        return f"Tytuł: {title}\n\nOpis:\n{description[:6000]}"


def scrape_instagram(url: str) -> str:
    import instaloader
    L = instaloader.Instaloader()
    shortcode = re.search(r"/p/([^/]+)", url)
    if not shortcode:
        raise ValueError("Nie rozpoznano shortcode Instagrama")
    post = instaloader.Post.from_shortcode(L.context, shortcode.group(1))
    return f"Caption:\n{post.caption or ''}\n\nHashtagi: {' '.join(post.caption_hashtags)}"


def scrape_tiktok(url: str) -> str:
    ydl_opts = {"skip_download": True, "quiet": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return f"Tytuł: {info.get('title', '')}\n\nOpis: {info.get('description', '')}"


def scrape_content(url: str) -> tuple[str, str]:
    """Zwraca (treść, typ_źródła)"""
    url_type = detect_url_type(url)
    scrapers = {
        "article": scrape_article,
        "youtube": scrape_youtube,
        "instagram": scrape_instagram,
        "tiktok": scrape_tiktok,
        "linkedin": scrape_article,
    }
    content = scrapers[url_type](url)
    return content, url_type

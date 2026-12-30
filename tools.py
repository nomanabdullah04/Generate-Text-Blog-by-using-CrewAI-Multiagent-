import os
import re
from urllib.parse import parse_qs, urlparse
import requests
from bs4 import BeautifulSoup
from crewai.tools import BaseTool
from pypdf import PdfReader
from youtube_transcript_api import YouTubeTranscriptApi


def _extract_youtube_video_id(source: str) -> str | None:
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", source.strip()):
        return source.strip()

    parsed = urlparse(source.strip())
    host = parsed.netloc.lower()

    if "youtu.be" in host:
        vid = parsed.path.lstrip("/").split("/")[0]
        return vid if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid) else None

    if "youtube.com" in host:
        if parsed.path == "/watch":
            vid = parse_qs(parsed.query).get("v", [None])[0]
            return vid if vid and re.fullmatch(r"[A-Za-z0-9_-]{11}", vid) else None
        for prefix in ("/shorts/", "/embed/", "/live/"):
            if parsed.path.startswith(prefix):
                vid = parsed.path.removeprefix(prefix).split("/")[0]
                return vid if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid) else None

    return None


class UniversalSourceTool(BaseTool):
    name: str = "Universal Content Reader"
    description: str = (
        "Reads content from multiple sources: a YouTube video URL/ID (transcript), "
        "a webpage URL (article text), or a local file path (.txt, .md, .pdf). "
        "Pass a source string such as a URL, video ID, or file path."
    )

    def _run(self, source: str, max_chars: int = 8000) -> str:
        source = source.strip()

        # 1. Local file (.txt, .md, .pdf)
        if os.path.exists(source) and os.path.isfile(source):
            ext = os.path.splitext(source)[1].lower()
            if ext == ".pdf":
                reader = PdfReader(source)
                text = "\n".join((page.extract_text() or "") for page in reader.pages)
            else:
                with open(source, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            return text[:max_chars] if text.strip() else f"No readable text found in {source}."

        # 2. YouTube video transcript
        video_id = _extract_youtube_video_id(source)
        if video_id:
            try:
                transcript_api = YouTubeTranscriptApi()
                fetched = transcript_api.fetch(video_id)
                text = " ".join(snippet.text for snippet in fetched)
            except Exception:
                # Fallback for older youtube-transcript-api versions
                items = YouTubeTranscriptApi.get_transcript(video_id)
                text = " ".join(item["text"] for item in items)
            return text[:max_chars] if text.strip() else f"Transcript empty for video {video_id}."

        # 3. Webpage / Article URL
        if source.startswith(("http://", "https://")):
            resp = requests.get(
                source,
                timeout=20,
                headers={"User-Agent": "Mozilla/5.0"},
            )
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()
            lines = [line.strip() for line in soup.get_text("\n").splitlines() if line.strip()]
            text = "\n".join(lines)
            return text[:max_chars] if text.strip() else f"No text extracted from {source}."

        return (
            "Unsupported source. Provide a local file path (.txt, .md, .pdf), "
            "a YouTube video URL/ID, or an http/https webpage URL."
        )


source_tool = UniversalSourceTool()
from __future__ import annotations

import csv
import html
import json
import math
import os
import re
import sys
import time
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
DATA_DIR = ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
OUTPUT_DIR = ROOT / "output"
LOG_DIR = ROOT / "logs"
MACRO_PATH = DATA_DIR / "macro.json"

ALLOWED_DOMAIN_SUFFIXES = (
    "cafef.vn",
    "vietstock.vn",
    "ssc.gov.vn",
    "hsx.vn",
    "hnx.vn",
)

CACHE_TTL_DAYS = {
    "l1": 30,
    "l2": 90,
    "l3": 1,
    "l4": 30,
    "l5": 30,
    "l6": 1,
    "l7": 1,
}


class PipelineStop(RuntimeError):
    """Raised for expected stop conditions that need user action."""


class DomainNotAllowed(PipelineStop):
    pass


class IPBlockDetected(PipelineStop):
    pass


def ensure_dirs() -> None:
    for path in (SRC_DIR, DATA_DIR, CACHE_DIR, OUTPUT_DIR, LOG_DIR):
        path.mkdir(parents=True, exist_ok=True)


def now_s() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def strip_accents(text: str) -> str:
    text = unicodedata.normalize("NFD", text or "")
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return text.replace("đ", "d").replace("Đ", "D")


def norm_text(text: str) -> str:
    return re.sub(r"\s+", " ", strip_accents(text).lower()).strip()


def clean_html(raw: str) -> str:
    raw = re.sub(r"<script\b.*?</script>", " ", raw, flags=re.I | re.S)
    raw = re.sub(r"<style\b.*?</style>", " ", raw, flags=re.I | re.S)
    raw = re.sub(r"<[^>]+>", " ", raw)
    return html.unescape(re.sub(r"\s+", " ", raw)).strip()


def slugify_vi(text: str) -> str:
    text = norm_text(text)
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def parse_number(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
            return None
        return float(value)
    text = html.unescape(str(value)).strip()
    if not text or text.upper() in {"N/A", "NA", "-", "--", "NULL"}:
        return None
    neg = text.startswith("(") and text.endswith(")")
    text = text.strip("()")
    text = text.replace("%", "").replace("\xa0", " ").replace(" ", "")
    text = re.sub(r"[^0-9,.\-]", "", text)
    if not text or text in {"-", ".", ","}:
        return None
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        parts = text.split(",")
        if len(parts[-1]) in {1, 2}:
            text = ".".join(parts)
        else:
            text = "".join(parts)
    elif text.count(".") > 1:
        text = text.replace(".", "")
    elif "." in text:
        left, right = text.rsplit(".", 1)
        if len(right) == 3 and len(left) >= 1:
            text = left + right
    try:
        out = float(text)
        return -out if neg else out
    except ValueError:
        return None


def safe_div(num: float | None, den: float | None) -> float | None:
    if num is None or den in (None, 0):
        return None
    return num / den


def clamp(value: float | None, low: float = 0.0, high: float = 10.0, default: float = 5.0) -> float:
    if value is None or math.isnan(value) or math.isinf(value):
        return default
    return max(low, min(high, value))


def score_between(value: float | None, bad: float, good: float, inverse: bool = False) -> float:
    if value is None:
        return 5.0
    if good == bad:
        return 5.0
    raw = (value - bad) / (good - bad)
    if inverse:
        raw = 1.0 - raw
    return clamp(raw * 10.0)


def cagr(values: list[float | None]) -> float | None:
    nums = [v for v in values if v not in (None, 0)]
    if len(nums) < 2:
        return None
    first, last = nums[0], nums[-1]
    if first <= 0 or last <= 0:
        return None
    years = max(1, len(nums) - 1)
    return (last / first) ** (1 / years) - 1


class RunLogger:
    def __init__(self) -> None:
        ensure_dirs()
        for stream_name in ("stdout", "stderr"):
            stream = getattr(sys, stream_name, None)
            if hasattr(stream, "reconfigure"):
                try:
                    stream.reconfigure(encoding="utf-8", errors="replace")
                except Exception:
                    pass
        self.output_log = OUTPUT_DIR / "run.log"
        self.mirror_log = LOG_DIR / "run.log"
        for path in (self.output_log, self.mirror_log):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")

    def log(self, message: str) -> None:
        line = f"[{now_s()}] {message}"
        try:
            print(line, flush=True)
        except UnicodeEncodeError:
            print(line.encode("ascii", errors="replace").decode("ascii"), flush=True)
        for path in (self.output_log, self.mirror_log):
            with path.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")

    def ticker(self, ticker: str, layer: str, status: str, detail: str = "") -> None:
        extra = f" | {detail}" if detail else ""
        self.log(f"{ticker} | {layer} | {status}{extra}")


class Cache:
    def __init__(self) -> None:
        ensure_dirs()

    def ticker_path(self, ticker: str, layer: str) -> Path:
        path = CACHE_DIR / ticker.upper()
        path.mkdir(parents=True, exist_ok=True)
        return path / f"{layer}.json"

    def market_path(self, name: str) -> Path:
        path = CACHE_DIR / "_market"
        path.mkdir(parents=True, exist_ok=True)
        return path / f"{name}.json"

    def load_ticker(self, ticker: str, layer: str, ttl_days: int | None = None) -> dict[str, Any] | None:
        path = self.ticker_path(ticker, layer)
        payload = self._load(path)
        if payload is None:
            return None
        if ttl_days is None:
            ttl_days = CACHE_TTL_DAYS.get(layer.lower())
        if not cache_is_fresh(path, payload, ttl_days):
            return None
        return payload

    def save_ticker(self, ticker: str, layer: str, payload: dict[str, Any]) -> None:
        self._save(self.ticker_path(ticker, layer), payload)

    def load_market(self, name: str) -> dict[str, Any] | None:
        return self._load(self.market_path(name))

    def save_market(self, name: str, payload: dict[str, Any]) -> None:
        self._save(self.market_path(name), payload)

    def _load(self, path: Path) -> dict[str, Any] | None:
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None

    def _save(self, path: Path, payload: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload.setdefault("_cache_saved_at", datetime.now().isoformat())
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)


def cache_timestamp(path: Path, payload: dict[str, Any]) -> datetime | None:
    for key in ("_cache_saved_at", "fetched_at"):
        raw = payload.get(key)
        if not raw:
            continue
        try:
            parsed = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
            if parsed.tzinfo is not None:
                parsed = parsed.astimezone().replace(tzinfo=None)
            return parsed
        except ValueError:
            continue
    if path.exists():
        return datetime.fromtimestamp(path.stat().st_mtime)
    return None


def cache_is_fresh(path: Path, payload: dict[str, Any], ttl_days: int | None) -> bool:
    if ttl_days is None:
        return True
    saved_at = cache_timestamp(path, payload)
    if saved_at is None:
        return False
    return datetime.now() - saved_at <= timedelta(days=ttl_days)


class RateLimiter:
    def __init__(self, interval_s: float = 2.0) -> None:
        self.interval_s = interval_s
        self.last: dict[str, float] = {}

    def wait(self, host: str) -> None:
        if not (host.endswith("cafef.vn") or host.endswith("vietstock.vn")):
            return
        now = time.monotonic()
        elapsed = now - self.last.get(host, 0.0)
        if elapsed < self.interval_s:
            time.sleep(self.interval_s - elapsed)
        self.last[host] = time.monotonic()


class Fetcher:
    def __init__(self, logger: RunLogger, *, timeout_s: int = 20, max_attempts: int = 3) -> None:
        self.logger = logger
        self.timeout_s = timeout_s
        self.max_attempts = min(max_attempts, 3)
        self.rate = RateLimiter()
        self.request_count = 0
        self.error_count = 0
        self.errors: list[dict[str, Any]] = []

    def assert_allowed(self, url: str) -> str:
        host = (urlparse(url).hostname or "").lower()
        allowed = any(host == d or host.endswith("." + d) for d in ALLOWED_DOMAIN_SUFFIXES)
        allowed = allowed or "vnstock" in host
        if not allowed:
            raise DomainNotAllowed(f"Domain not allowed by task whitelist: {host} ({url})")
        return host

    def get_text(self, url: str, *, referer: str | None = None) -> str:
        data = self.get_bytes(url, referer=referer)
        for enc in ("utf-8-sig", "utf-8", "cp1258", "latin-1"):
            try:
                return data.decode(enc)
            except UnicodeDecodeError:
                continue
        return data.decode("utf-8", errors="ignore")

    def get_json(self, url: str, *, referer: str | None = None) -> Any:
        text = self.get_text(url, referer=referer)
        return json.loads(text)

    def get_bytes(self, url: str, *, referer: str | None = None) -> bytes:
        host = self.assert_allowed(url)
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; vn-pipeline/1.0)",
            "Accept": "*/*",
        }
        if referer:
            headers["Referer"] = referer
        last_error: str | None = None
        for attempt in range(1, self.max_attempts + 1):
            self.rate.wait(host)
            self.request_count += 1
            try:
                req = Request(url, headers=headers)
                with urlopen(req, timeout=self.timeout_s) as res:
                    status = getattr(res, "status", 200)
                    data = res.read()
                self._detect_block(status, data[:4096], url)
                return data
            except HTTPError as exc:
                body = exc.read()[:4096] if hasattr(exc, "read") else b""
                self._detect_block(exc.code, body, url)
                last_error = f"HTTP {exc.code}"
            except (URLError, TimeoutError, OSError) as exc:
                last_error = str(exc)
            if attempt < self.max_attempts:
                time.sleep(min(5, attempt * 1.5))
        self.error_count += 1
        self.errors.append({"url": url, "error": last_error or "unknown"})
        raise RuntimeError(f"Fetch failed after {self.max_attempts} attempts: {url} | {last_error}")

    def _detect_block(self, status: int, sample: bytes, url: str) -> None:
        text = sample.decode("utf-8", errors="ignore").lower()
        if status in {403, 429} or any(token in text for token in ("captcha", "cloudflare", "access denied", "rate limit")):
            raise IPBlockDetected(f"Possible IP block detected at {url} (status {status})")


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: Iterable[dict[str, Any]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def json_for_html(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def elapsed(start: float) -> str:
    return f"{time.monotonic() - start:.1f}s"


def estimate_runtime(ticker_count: int = 1500, cached_ratio: float = 0.0) -> dict[str, Any]:
    missing = max(0, int(ticker_count * (1.0 - cached_ratio)))
    rate_limited_calls = 1 + missing * 5
    seconds = rate_limited_calls * 2.0
    pdf_calls = missing * 1
    return {
        "ticker_count": ticker_count,
        "assumed_cache_hit_ratio": cached_ratio,
        "rate_limited_calls": rate_limited_calls,
        "pdf_or_exchange_calls": pdf_calls,
        "runtime_seconds": seconds,
        "runtime_human": str(timedelta(seconds=int(seconds))),
    }

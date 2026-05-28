from __future__ import annotations

import io
import time
from typing import Any

from .provider import discover_audit_documents
from .utils import Cache, Fetcher, RunLogger, elapsed, norm_text


HARD_KEYWORDS = (
    "ý kiến ngoại trừ",
    "từ chối đưa ra ý kiến",
    "ý kiến trái với",
    "nghi ngờ khả năng hoạt động liên tục",
)

SOFT_KEYWORDS = ("nhấn mạnh vấn đề",)
L2_SCHEMA_VERSION = 2


def _normalize_keyword(keyword: str) -> str:
    return norm_text(keyword)


def _keyword_hits(text: str, keywords: tuple[str, ...]) -> list[str]:
    normalized_text = norm_text(text)
    return [keyword for keyword in keywords if _normalize_keyword(keyword) in normalized_text]


def _extract_text_pdfplumber(data: bytes, max_pages: int = 12) -> str:
    import pdfplumber  # type: ignore[import-not-found]

    parts: list[str] = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages[:max_pages]:
            page_text = page.extract_text() or ""
            if page_text.strip():
                parts.append(page_text)
    text = "\n".join(parts)
    if len(norm_text(text)) < 20:
        raise ValueError("pdfplumber returned no parseable text")
    return text


def _render_with_pymupdf(data: bytes, max_pages: int) -> list[Any]:
    import fitz  # type: ignore[import-not-found]
    from PIL import Image  # type: ignore[import-not-found]

    images: list[Any] = []
    with fitz.open(stream=data, filetype="pdf") as doc:
        for page in doc[:max_pages]:
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            images.append(Image.open(io.BytesIO(pix.tobytes("png"))))
    return images


def _render_with_pdf2image(data: bytes, max_pages: int) -> list[Any]:
    from pdf2image import convert_from_bytes  # type: ignore[import-not-found]

    return list(convert_from_bytes(data, dpi=200, first_page=1, last_page=max_pages))


def _extract_text_ocr(data: bytes, max_pages: int = 4) -> str:
    import pytesseract  # type: ignore[import-not-found]

    renderer_errors: list[str] = []
    images: list[Any] = []
    for renderer in (_render_with_pymupdf, _render_with_pdf2image):
        try:
            images = renderer(data, max_pages)
            if images:
                break
        except Exception as exc:
            renderer_errors.append(f"{renderer.__name__}:{exc}")
    if not images:
        raise ValueError("no OCR renderer available | " + " | ".join(renderer_errors))

    parts: list[str] = []
    for image in images:
        page_text = pytesseract.image_to_string(image, lang="vie+eng")
        if page_text.strip():
            parts.append(page_text)
    text = "\n".join(parts)
    if len(norm_text(text)) < 20:
        raise ValueError("pytesseract returned no parseable text")
    return text


def _scan_pdf_bytes(data: bytes) -> dict[str, Any]:
    errors: list[str] = []
    try:
        text = _extract_text_pdfplumber(data)
        method = "pdfplumber"
    except Exception as exc:
        errors.append(f"pdfplumber:{exc}")
        try:
            text = _extract_text_ocr(data)
            method = "pytesseract_ocr"
        except Exception as ocr_exc:
            errors.append(f"pytesseract_ocr:{ocr_exc}")
            return {
                "parseable": False,
                "method": None,
                "hard": False,
                "soft": False,
                "keywords": [],
                "errors": errors,
            }

    hard = _keyword_hits(text, HARD_KEYWORDS)
    soft = _keyword_hits(text, SOFT_KEYWORDS)
    return {
        "parseable": True,
        "method": method,
        "hard": bool(hard),
        "soft": bool(soft),
        "keywords": hard + soft,
        "errors": errors,
    }


def _soft_flag_once(payload: dict[str, Any], flag: str, penalty: int = 1) -> None:
    if flag not in payload["flags"]:
        payload["audit_penalty"] -= penalty
        payload["flags"].append(flag)


def run(records: list[dict[str, Any]], cache: Cache, fetcher: Fetcher, logger: RunLogger) -> None:
    start = time.monotonic()
    killed = 0
    soft_flag = 0
    not_found = 0
    for rec in records:
        ticker = rec["ticker"]
        cached = cache.load_ticker(ticker, "l2")
        if cached and cached.get("schema_version") == L2_SCHEMA_VERSION:
            payload = cached
        else:
            payload = {
                "schema_version": L2_SCHEMA_VERSION,
                "audit_penalty": 0,
                "documents": [],
                "flags": [],
                "not_found": False,
                "parse_results": [],
            }
            try:
                docs = discover_audit_documents(ticker, rec.get("layers", {}).get("L1", {}), fetcher)
                payload["documents"] = docs
                if not docs:
                    payload["not_found"] = True
                    _soft_flag_once(payload, "PDF_NOT_FOUND")
                else:
                    for doc in docs[:2]:
                        try:
                            data = fetcher.get_bytes(doc["url"])
                            scan = _scan_pdf_bytes(data)
                            payload["parse_results"].append(
                                {
                                    "title": doc.get("title", ""),
                                    "url": doc.get("url", ""),
                                    "parseable": scan["parseable"],
                                    "method": scan["method"],
                                    "keywords": scan["keywords"],
                                    "errors": scan["errors"],
                                }
                            )
                            if not scan["parseable"]:
                                _soft_flag_once(payload, "audit_not_parseable")
                                continue
                            if scan["hard"]:
                                payload["hard_kill"] = True
                                payload["flags"].extend(scan["keywords"])
                                break
                            if scan["soft"]:
                                payload["audit_penalty"] -= 2
                                payload["flags"].extend(scan["keywords"])
                        except Exception as exc:
                            _soft_flag_once(payload, f"PDF_FETCH_FAIL:{exc}")
            except Exception as exc:
                payload["not_found"] = True
                _soft_flag_once(payload, f"AUDIT_LOOKUP_FAIL:{exc}")
            cache.save_ticker(ticker, "l2", payload)

        rec.setdefault("layers", {})["L2"] = payload
        rec["audit_penalty"] = payload.get("audit_penalty", 0)
        if payload.get("hard_kill"):
            rec.update({"active": False, "reason_code": "L2_HARD", "layer_failed": "L2"})
            killed += 1
            logger.ticker(ticker, "L2", "killed", "L2_HARD")
        else:
            if payload.get("not_found"):
                not_found += 1
            if payload.get("audit_penalty", 0) < 0:
                soft_flag += 1
            logger.ticker(ticker, "L2", "pass", f"audit_penalty={payload.get('audit_penalty', 0)}")

    logger.log(f"✅ L2 done | killed:{killed} | soft_flag:{soft_flag} | not_found:{not_found} | time: {elapsed(start)}")

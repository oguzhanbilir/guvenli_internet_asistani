from __future__ import annotations

import asyncio
import logging
import sys
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl

# PyInstaller için modül yolu ayarlama
import sys
import os

# PyInstaller bundle içinde mi kontrol et
if hasattr(sys, '_MEIPASS'):
    # PyInstaller bundle içinde - modül yollarını ayarla
    bundle_dir = sys._MEIPASS
    # Backend klasörünü path'e ekle
    if bundle_dir not in sys.path:
        sys.path.insert(0, bundle_dir)
    # Ayrıca mevcut dizini de ekle
    current_dir = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else bundle_dir
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)

try:
    from analiz_motoru import analyze_url
except ImportError as e:
    # Daha detaylı hata mesajı
    import traceback
    print(f"Import hatası: {e}")
    print(f"sys.path: {sys.path}")
    print(f"sys._MEIPASS: {getattr(sys, '_MEIPASS', 'YOK')}")
    traceback.print_exc()
    raise

# Windows konsol encoding sorununu çöz
import io
if sys.platform == 'win32':
    # UTF-8 encoding ile stream handler oluştur
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.StreamHandler(sys.stderr)
    ]
)

LOGGER = logging.getLogger("guvenli_internet_asistani.api")

from rate_limit import enforce_rate_limit
from url_guard import UrlRejected, assert_public_http_url


class AnalyzeRequest(BaseModel):
    url: HttpUrl
    include_visual: Optional[bool] = False


class AnalyzeResponse(BaseModel):
    url: HttpUrl
    guven_puani: int
    karar: str
    analiz_dokumu: Dict[str, str]
    katman_skorlari: Dict[str, float]
    detaylı_sinyaller: Dict[str, Any]
    uyari: Optional[str] = None  # İçerik alınamadığında arayüzde "Analiz yapılamadı" gösterilir


def create_app() -> FastAPI:
    app = FastAPI(
        title="Güvenli İnternet Asistanı",
        description="Dinamik Oltalama Saldırılarına Karşı Çok Katmanlı Yapay Zekâ Savunması",
        version="0.1.0",
    )
    
    # GitHub Pages ve yerel PC'den (localhost / file) gelen isteklere izin ver
    allow_origins = [
        "https://oguzhanbilir.github.io",
        "http://localhost",
        "http://127.0.0.1",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "null",  # file:// açıldığında origin
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.post("/analyze", response_model=AnalyzeResponse)
    async def analyze(request: AnalyzeRequest, http_request: Request) -> AnalyzeResponse:
        from urllib.parse import urlparse
        client = http_request.client.host if http_request.client else "unknown"
        enforce_rate_limit(client)
        url_str = str(request.url)
        # Site ve uzantı aynı sonucu alsın: tek biçim (trailing slash, host küçük)
        parsed = urlparse(url_str)
        netloc = (parsed.netloc or "").lower()
        path = (parsed.path or "/").rstrip("/") or "/"
        path = path or "/"
        url_normalized = f"{parsed.scheme or 'https'}://{netloc}{path}"
        if parsed.query:
            url_normalized += "?" + parsed.query
        try:
            assert_public_http_url(url_normalized)
        except UrlRejected as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        visual = bool(request.include_visual) and os.environ.get("ENABLE_VISUAL", "").lower() in ("1", "true", "yes")
        LOGGER.info("URL analizi başlatıldı: %s", url_normalized)
        try:
            result = await asyncio.to_thread(analyze_url, url_normalized, visual)
            LOGGER.info("Analiz tamamlandı. Güven puanı: %s", result.get("guven_puani"))
        except UrlRejected as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except Exception:
            LOGGER.exception("Analiz hatası")
            raise HTTPException(status_code=502, detail="Analiz tamamlanamadı.")

        response_payload = {
            "url": request.url,
            "guven_puani": int(result.get("guven_puani", 0)),
            "karar": result.get("karar", "Bilinmiyor"),
            "analiz_dokumu": result.get("analiz_dokumu", {}),
            "katman_skorlari": result.get("katman_skorlari", {}),
            "detaylı_sinyaller": result.get("detaylı_sinyaller", {}),
            "uyari": result.get("uyari"),
        }
        return AnalyzeResponse(**response_payload)

    @app.get("/health")
    async def healthcheck() -> Dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()

try:
    from analiz_motoru import load_brand_data
    brand_data = load_brand_data()
    LOGGER.info(f"Brand data yüklendi: {len(brand_data)} marka")
except Exception as e:
    LOGGER.warning(f"Brand data yüklenemedi: {e}")

if __name__ == "__main__":
    import os
    import uvicorn
    import traceback
    import sys

    try:
        import socket
        
        # Render.com ve diğer cloud servisler için PORT environment variable'ını kullan
        base_port = int(os.environ.get("PORT", 8000))
        # Tablet/telefondan aynı WiFi'de erişim: HOST=0.0.0.0 veya ENABLE_LAN=1 ile çalıştır
        host = "0.0.0.0" if (
            os.environ.get("PORT") or
            os.environ.get("HOST") == "0.0.0.0" or
            os.environ.get("ENABLE_LAN", "").lower() in ("1", "true", "yes")
        ) else "127.0.0.1"

        # Port kullanılabilir mi kontrol et (sadece local'de; cloud'da atla)
        def is_port_available(port, bind_host="127.0.0.1"):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                try:
                    s.bind((bind_host, port))
                    return True
                except OSError:
                    return False

        port = base_port
        if host == "127.0.0.1":
            max_attempts = 10
            attempt = 0
            while not is_port_available(port) and attempt < max_attempts:
                attempt += 1
                port = base_port + attempt
                if port > 65535:
                    port = 8000 + attempt
            if not is_port_available(port):
                print("=" * 60)
                print("HATA: Uygun port bulunamadı!")
                print("=" * 60)
                sys.stdout.flush()
                input("Kapatmak için Enter tuşuna basın...")
                sys.exit(1)
            if port != base_port:
                print(f"UYARI: Port {base_port} kullanımda, alternatif: {port}")

        print("=" * 60)
        print("Güvenli İnternet Asistanı Backend Sunucusu")
        print("=" * 60)
        print(f"Sunucu başlatılıyor: http://{host}:{port}")
        if host == "0.0.0.0":
            try:
                import socket
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                lan_ip = s.getsockname()[0]
                s.close()
                print(f"Tablet/telefondan (aynı WiFi): http://{lan_ip}:{port}")
            except Exception:
                pass
        print("Durdurmak için CTRL+C tuşlarına basın")
        print("=" * 60)
        sys.stdout.flush()
        sys.stderr.flush()

        uvicorn.run(
            app,
            host=host,
            port=port,
            reload=False,
        )
    except KeyboardInterrupt:
        print("\n\nSunucu kapatılıyor...")
        sys.stdout.flush()
        input("Kapatmak için Enter tuşuna basın...")
    except Exception as e:
        print("\n" + "=" * 60)
        print("HATA: Sunucu başlatılamadı!")
        print("=" * 60)
        print(f"Hata türü: {type(e).__name__}")
        print(f"Hata mesajı: {str(e)}")
        print("\nDetaylı hata bilgisi:")
        traceback.print_exc()
        print("\n" + "=" * 60)
        sys.stdout.flush()
        sys.stderr.flush()
        print("Bu pencereyi kapatmak için Enter tuşuna basın...")
        try:
            input()
        except (EOFError, KeyboardInterrupt):
            import time
            time.sleep(5)



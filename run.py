"""
Script Khởi chạy Toàn bộ Hệ thống VietTrust-Ecom (Đồ án Tốt nghiệp Đại học)
Thực hiện:
1. Khởi tạo & huấn luyện mô hình Hybrid Spam/Seeding Detection + 6-Aspect ABSA
2. Khởi tạo Cơ sở dữ liệu SQLite (`data/viettrust_ecom.db`) và nạp dữ liệu thực nghiệm đa sàn
3. Tự động kiểm tra cổng mạng trống (tránh lỗi WinError 10048 khi chạy lại nhiều lần trong VS Code)
4. Tự động mở trình duyệt Web Dashboard và khởi chạy FastAPI Server
"""

import socket
import threading
import webbrowser
import uvicorn
from backend.database import db_manager
from backend.nlp.spam_seeding_detector import spam_detector


def find_available_port(preferred_port: int = 8000, max_tries: int = 15) -> int:
    """
    Kiểm tra xem cổng `preferred_port` (8000) có đang trống không.
    Nếu cổng 8000 đang bị chiếm bởi một tiến trình khác, tự động chuyển sang cổng kế tiếp (8001, 8002...)
    để không bao giờ gặp lỗi `[WinError 10048] Only one usage of each socket address is normally permitted`.
    """
    for port in range(preferred_port, preferred_port + max_tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return preferred_port


def main() -> None:
    print("=" * 80)
    print("🛡️  VIETTRUST-ECOM: HỆ THỐNG PHÁT HIỆN ĐÁNH GIÁ ẢO (SPAM/SEEDING),")
    print("   PHÂN TÍCH CẢM XÚC KHÍA CẠNH (ABSA) & XẾP HẠNG SẢN PHẨM UY TÍN TMĐT VIỆT NAM")
    print("=" * 80)

    overview = db_manager.get_dashboard_overview()
    kpis = overview["kpis"]
    metrics = spam_detector.evaluation_report["proposed_model_metrics"]

    port = find_available_port(8000)
    dashboard_url = f"http://localhost:{port}"
    docs_url = f"http://localhost:{port}/docs"

    print(f"[✓] Cơ sở dữ liệu SQLite sẵn sàng: {kpis['total_products']} sản phẩm, {kpis['total_reviews_analyzed']} bình luận.")
    print(f"[✓] Mô hình Hybrid Spam/Seeding (4-Fold CV): Accuracy = {metrics['accuracy']}%, Macro-F1 = {metrics['f1_macro']}%")
    print(f"[✓] Phát hiện {kpis['fake_or_spam_detected']} bình luận Seeding/Spam ({kpis['fake_detection_rate_pct']}%)")
    if port != 8000:
        print(f"[!] Cổng 8000 đang được sử dụng bởi tiến trình khác -> Tự động chuyển sang cổng {port}.")
    print("-" * 80)
    print(f"🌐 Giao diện Web Dashboard : {dashboard_url}")
    print(f"⚙️  Tài liệu Swagger API   : {docs_url}")
    print("=" * 80)

    # Tự động mở trình duyệt sau 1.2 giây khi server khởi chạy
    threading.Timer(1.2, lambda: webbrowser.open(dashboard_url)).start()

    uvicorn.run("backend.main:app", host="127.0.0.1", port=port, reload=False)


if __name__ == "__main__":
    main()

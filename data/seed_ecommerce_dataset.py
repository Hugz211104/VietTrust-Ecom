"""
Bộ Dữ liệu Thực nghiệm Đa sàn Thương mại Điện tử Việt Nam (Tiki, Shopee, Lazada)
Bao gồm 8 sản phẩm tiêu biểu thuộc nhiều kịch bản thực tế:
- Sản phẩm Chính hãng Uy tín cao (Đánh giá người mua thật chi tiết)
- Sản phẩm bị Thao túng Điểm sao bởi Chiến dịch Seeding / Buff đơn 5 sao hàng loạt
- Sản phẩm bị Nhiễu bởi Bình luận Rác Kiếm xu (Reward-seeking Spam)
- Sản phẩm có Đánh giá Đa chiều theo Khía cạnh (Tốt về chất lượng nhưng giao hàng chậm / móp hộp)
"""

from typing import List, Dict, Any


INITIAL_PRODUCTS_DATASET: List[Dict[str, Any]] = [
    # =========================================================================
    # SẢN PHẨM 1: Tiki - Tai nghe Anker Soundcore (Uy tín cao, đánh giá thật chi tiết)
    # =========================================================================
    {
        "product_id": "TIKI_273258825",
        "name": "Tai Nghe Bluetooth Chống Ồn Chủ Động Anker Soundcore Space One ANC Chính Hãng",
        "platform": "Tiki",
        "category": "Tai nghe & Âm thanh",
        "brand": "Soundcore by Anker",
        "shop_name": "Anker Official Flagship Store",
        "price_vnd": 1990000,
        "url": "https://tiki.vn/tai-nghe-bluetooth-anker-soundcore-space-one-p273258825.html",
        "crawl_source": "TIKI_VERIFIED_DATASET",
        "reviews": [
            {
                "review_id": "rev_p1_01",
                "author_name": "Đỗ Quang Huy",
                "rating": 5,
                "text": "Hàng chính hãng nguyên seal, kích hoạt bảo hành điện tử 18 tháng chuẩn. Khả năng chống ồn ANC rất ấn tượng, âm bass ấm và sâu, pin dùng cả tuần đi làm chưa hết.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-12 09:30",
            },
            {
                "review_id": "rev_p1_02",
                "author_name": "Lê Ngọc Ánh",
                "rating": 5,
                "text": "Giao hàng TikiNow siêu nhanh trong 2 tiếng. Đóng gói chống sốc dày dặn, hộp nguyên vẹn không một vết móp. Đeo êm tai, kết nối cùng lúc 2 thiết bị laptop và điện thoại rất mượt.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-14 14:15",
            },
            {
                "review_id": "rev_p1_03",
                "author_name": "Trần Văn Kiên",
                "rating": 4,
                "text": "Chất âm và chống ồn vượt tầm giá dưới 2 triệu, săn sale áp mã giảm giá rất hời. Tuy nhiên đeo liên tục hơn 3 tiếng ở phòng không điều hòa thì đệm tai hơi bí nhẹ.",
                "is_verified": True,
                "has_media": False,
                "created_at": "2026-11-16 20:10",
            },
            {
                "review_id": "rev_p1_04",
                "author_name": "Nguyễn Phương Thảo",
                "rating": 5,
                "text": "Nhân viên chăm sóc khách hàng của shop tư vấn cực kỳ nhiệt tình, hướng dẫn cài app Soundcore để chỉnh EQ chi tiết. Hàng chuẩn chính hãng đáng đồng tiền bát gạo.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-18 11:05",
            },
            {
                "review_id": "rev_p1_05",
                "author_name": "Hoàng Gia Bảo",
                "rating": 4,
                "text": "Tai nghe hoàn thiện chắc chắn, mic đàm thoại rõ ràng khi họp online. Điểm trừ nhỏ là đơn vị vận chuyển giao trễ mất 1 ngày so với dự kiến.",
                "is_verified": True,
                "has_media": False,
                "created_at": "2026-11-19 17:40",
            },
            {
                "review_id": "rev_p1_06",
                "author_name": "Vũ Minh Khôi",
                "rating": 5,
                "text": "Hình ảnh chỉ mang tính chất nhận xu, mới nhận hàng chưa test kỹ nhưng thấy hộp đẹp nguyên seal nên chấm 5 sao trước để lấy xu.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-20 08:50",
            },
        ],
    },

    # =========================================================================
    # SẢN PHẨM 2: Shopee - Tai nghe TWS Giá Rẻ Bị Bơm Thổi Seeding Nặng (Case Study Điển Hình!)
    # Hiển thị 4.67 sao gốc nhưng thực chất nhiều lỗi và 60% là Seeding/Spam
    # =========================================================================
    {
        "product_id": "SHOPEE_99481203",
        "name": "Tai Nghe Không Dây TWS Pro Max Bass Cực Đỉnh Bản Quốc Tế Bảo Hành 1 Đổi 1",
        "platform": "Shopee",
        "category": "Tai nghe & Âm thanh",
        "brand": "OEM No-Brand",
        "shop_name": "Tổng Kho Phụ Kiện Giá Sỉ 247",
        "price_vnd": 259000,
        "url": "https://shopee.vn/Tai-Nghe-TWS-Pro-Max-i.882193.99481203",
        "crawl_source": "SHOPEE_DATASET",
        "reviews": [
            {
                "review_id": "rev_p2_01",
                "author_name": "seeding_acc_101",
                "rating": 5,
                "text": "Sản phẩm tuyệt vời ông mặt trời 10 điểm không có nhưng! Siêu phẩm của năm đây rồi, mọi người nên mua ngay kẻo lỡ nhé, shop uy tín nhất Việt Nam!!!",
                "is_verified": False,
                "has_media": False,
                "created_at": "2026-11-15 22:01",
            },
            {
                "review_id": "rev_p2_02",
                "author_name": "seeding_acc_102",
                "rating": 5,
                "text": "Sản phẩm tuyệt vời ông mặt trời 10 điểm không có nhưng! Siêu phẩm của năm đây rồi, mọi người mua ngay kẻo lỡ nhé, shop uy tín số 1 luôn!!!",
                "is_verified": False,
                "has_media": False,
                "created_at": "2026-11-15 22:03",
            },
            {
                "review_id": "rev_p2_03",
                "author_name": "seeding_acc_103",
                "rating": 5,
                "text": "Đỉnh của chóp luôn mọi người ơi!! Hàng hoàn hảo không tì vết, đã mua 10 cái cho cả họ dùng ai cũng khen nức nở, xứng đáng 100 sao nhé mọi người ơi!!!",
                "is_verified": False,
                "has_media": False,
                "created_at": "2026-11-15 22:04",
            },
            {
                "review_id": "rev_p2_04",
                "author_name": "seeding_acc_104",
                "rating": 5,
                "text": "Rất đáng mua nhé mọi người ơi, cam kết chính hãng 100%, giá siêu rẻ chất lượng siêu đỉnh 10 điểm không có nhưng, nhất định phải mua nha!!",
                "is_verified": False,
                "has_media": False,
                "created_at": "2026-11-15 22:06",
            },
            {
                "review_id": "rev_p2_05",
                "author_name": "Trương Quốc Bảo",
                "rating": 5,
                "text": "Trăm năm trong cõi người ta, chữ tài chữ mệnh khéo là ghét nhau. Bình luận chỉ mang tính chất kiếm xu Shopee thôi ạ.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-16 10:12",
            },
            {
                "review_id": "rev_p2_06",
                "author_name": "Phạm Thanh Tùng",
                "rating": 2,
                "text": "Hàng nhái vỏ nhựa rất ọp ẹp, nghe nhạc bị rè và tụt pin cực nhanh chỉ được 25 phút là sập nguồn. Nhắn tin yêu cầu bảo hành thì shop không trả lời.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-17 18:30",
            },
            {
                "review_id": "rev_p2_07",
                "author_name": "Lý Minh Tâm",
                "rating": 1,
                "text": "Hàng giả kém chất lượng, khác xa mô tả trên ảnh. Đóng gói sơ sài không có chống sốc làm hộp móp nát, tai bên trái bị lỗi không kết nối bluetooth được.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-18 15:20",
            },
            {
                "review_id": "rev_p2_08",
                "author_name": "Đặng Thu Thủy",
                "rating": 5,
                "text": "Hình ảnh và video chỉ mang tính chất nhận xu đủ 50 ký tự, chưa khui hộp dùng thử nữa nhưng cứ cho shop 5 sao lấy 200 xu.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-19 12:00",
            },
        ],
    },

    # =========================================================================
    # SẢN PHẨM 3: Tiki - Sạc Dự Phòng Baseus 20.000mAh 22.5W (Giá tốt p/p cao cho sinh viên)
    # =========================================================================
    {
        "product_id": "TIKI_184920115",
        "name": "Pin Sạc Dự Phòng Baseus Bipow Digital Display 20000mAh 22.5W Sạc Nhanh PD/QC 3.0",
        "platform": "Tiki",
        "category": "Phụ kiện Sạc & Pin",
        "brand": "Baseus",
        "shop_name": "Baseus Official Store VN",
        "price_vnd": 429000,
        "url": "https://tiki.vn/pin-sac-du-phong-baseus-bipow-20000mah-p184920115.html",
        "crawl_source": "TIKI_VERIFIED_DATASET",
        "reviews": [
            {
                "review_id": "rev_p3_01",
                "author_name": "Bùi Anh Đức",
                "rating": 5,
                "text": "Mức giá 429k quá rẻ và đáng tiền cho cục pin 20000mAh chính hãng có màn hình LED báo phần trăm pin. Sạc nhanh cho iPhone 15 và Samsung đều lên cổng PD chuẩn.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-10 13:20",
            },
            {
                "review_id": "rev_p3_02",
                "author_name": "Ngô Thanh Vân",
                "rating": 5,
                "text": "Cào tem check code trên trang chủ Baseus ra đúng hàng chính hãng. Đóng gói cẩn thận, giao hàng nhanh đúng hẹn, cầm đầm tay và chắc chắn.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-13 16:45",
            },
            {
                "review_id": "rev_p3_03",
                "author_name": "Đinh Hoàng Long",
                "rating": 4,
                "text": "Dung lượng thực tế sạc được khoảng 3 lần rưỡi cho máy 4500mAh, rất ổn trong tầm giá sinh viên. Có điều cục pin hơi dày và nặng khi bỏ túi quần.",
                "is_verified": True,
                "has_media": False,
                "created_at": "2026-11-15 19:00",
            },
            {
                "review_id": "rev_p3_04",
                "author_name": "Mai Xuân Trường",
                "rating": 5,
                "text": "Săn flash sale áp thêm voucher giảm giá còn chưa tới 400k, quá hời. Shop hỗ trợ xuất hóa đơn VAT và kích hoạt bảo hành 12 tháng rất chuyên nghiệp.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-18 10:15",
            },
            {
                "review_id": "rev_p3_05",
                "author_name": "Hồ Thị Kim Ngân",
                "rating": 5,
                "text": "Viết đại cho đủ 50 ký tự để nhận xu thôi chứ hàng Baseus thì dùng ổn rồi nha mọi người, hình ảnh chỉ mang tính chất nhận xu.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-20 09:05",
            },
        ],
    },

    # =========================================================================
    # SẢN PHẨM 4: Lazada - Sạc Dự Phòng Không Tên Tuổi Bị Buff Seeding & Báo Ảo Dung Lượng
    # =========================================================================
    {
        "product_id": "LAZADA_55192044",
        "name": "Sạc Dự Phòng Siêu Cấp 100.000mAh Sạc Nhanh 120W Mặt Gương Cao Cấp Giá Sốc",
        "platform": "Lazada",
        "category": "Phụ kiện Sạc & Pin",
        "brand": "Generic OEM",
        "shop_name": "Phụ Kiện Số Giá Gốc Tận Xưởng",
        "price_vnd": 149000,
        "url": "https://www.lazada.vn/products/sac-du-phong-100000mah-i55192044.html",
        "crawl_source": "LAZADA_DATASET",
        "reviews": [
            {
                "review_id": "rev_p4_01",
                "author_name": "clone_marketing_01",
                "rating": 5,
                "text": "Siêu đẹp siêu xịn siêu rẻ! Đã giới thiệu cho 50 người bạn cùng mua, shop uy tín số 1 luôn ạ, 10 điểm không có nhưng!",
                "is_verified": False,
                "has_media": False,
                "created_at": "2026-11-14 23:10",
            },
            {
                "review_id": "rev_p4_02",
                "author_name": "clone_marketing_02",
                "rating": 5,
                "text": "Siêu đẹp siêu xịn siêu rẻ! Đã giới thiệu cho 50 người bạn cùng mua, shop uy tín số 1 luôn ạ, mọi người nên mua ngay kẻo lỡ!",
                "is_verified": False,
                "has_media": False,
                "created_at": "2026-11-14 23:12",
            },
            {
                "review_id": "rev_p4_03",
                "author_name": "clone_marketing_03",
                "rating": 5,
                "text": "Tuyệt vời tuyệt vời tuyệt vời! Sản phẩm hoàn hảo không tì vết, giá siêu rẻ chất lượng siêu đỉnh 10 điểm không có nhưng!",
                "is_verified": False,
                "has_media": False,
                "created_at": "2026-11-14 23:15",
            },
            {
                "review_id": "rev_p4_04",
                "author_name": "Nguyễn Quốc Khánh",
                "rating": 1,
                "text": "Hàng lừa đảo dung lượng ảo! Ghi 100.000mAh nhưng bên trong độn cát, sạc được 40% pin cho điện thoại là sập nguồn và nóng ran rất nguy hiểm.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-16 14:22",
            },
            {
                "review_id": "rev_p4_05",
                "author_name": "Võ Thành Đạt",
                "rating": 1,
                "text": "Chất lượng cực kỳ tệ, vỏ nhựa tái chế trầy xước như hàng cũ đã qua sử dụng. Nhắn tin đòi đổi trả thì shop chặn tin nhắn vô trách nhiệm.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-18 21:40",
            },
        ],
    },

    # =========================================================================
    # SẢN PHẨM 5: Shopee Mall - Chuột Không Dây Logitech MX Anywhere 3S (Chính hãng, Giao nhanh, Đóng gói đẹp)
    # =========================================================================
    {
        "product_id": "SHOPEE_77823410",
        "name": "Chuột Không Dây Bluetooth Logitech MX Anywhere 3S Silent Click Cảm Biến 8000DPI Chính Hãng",
        "platform": "Shopee",
        "category": "Thiết bị Ngoại vi & Laptop",
        "brand": "Logitech",
        "shop_name": "Logitech Official Shop",
        "price_vnd": 1690000,
        "url": "https://shopee.vn/Chuot-Logitech-MX-Anywhere-3S-i.52679373.77823410",
        "crawl_source": "SHOPEE_VERIFIED_DATASET",
        "reviews": [
            {
                "review_id": "rev_p5_01",
                "author_name": "Lâm Chí Khanh",
                "rating": 5,
                "text": "Chuột chính hãng Logitech nguyên seal tem Digiworld. Nút bấm silent cực êm không phát ra tiếng động, con lăn MagSpeed cuộn trang code và Excel siêu mượt.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-11 10:20",
            },
            {
                "review_id": "rev_p5_02",
                "author_name": "Phan Minh Đức",
                "rating": 5,
                "text": "Đóng gói chỉn chu trong hộp carton cứng kèm túi khí chống sốc rất đẹp, mua làm quà tặng đồng nghiệp rất lịch sự. Giao hàng hỏa tốc nhận ngay trong buổi sáng.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-14 15:00",
            },
            {
                "review_id": "rev_p5_03",
                "author_name": "Đoàn Thanh Hương",
                "rating": 4,
                "text": "Chất lượng hoàn thiện xuất sắc, di được trên cả mặt bàn kính không cần lót chuột, pin sạc 1 lần dùng gần 2 tháng. Chỉ có điều giá hơi đắt nếu không săn được voucher sale.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-17 08:45",
            },
            {
                "review_id": "rev_p5_04",
                "author_name": "Trịnh Công Sơn",
                "rating": 5,
                "text": "Shop tư vấn nhiệt tình, hỗ trợ kiểm tra số serial bảo hành chính hãng 12 tháng. Chuyển đổi nhanh giữa 3 máy Mac và Windows không hề bị trễ hay giật lag.",
                "is_verified": True,
                "has_media": False,
                "created_at": "2026-11-19 19:30",
            },
        ],
    },

    # =========================================================================
    # SẢN PHẨM 6: Tiki - Bàn Phím Cơ Không Dây Aula F75 (Chất lượng & Giá cực tốt nhưng Giao hàng/Hộp hơi móp)
    # =========================================================================
    {
        "product_id": "TIKI_275119042",
        "name": "Bàn Phím Cơ Không Dây 3 Mode Aula F75 Gasket Mount Hotswap Mạch Xuôi RGB",
        "platform": "Tiki",
        "category": "Thiết bị Ngoại vi & Laptop",
        "brand": "AULA",
        "shop_name": "GearVN Official Store",
        "price_vnd": 890000,
        "url": "https://tiki.vn/ban-phim-co-khong-day-aula-f75-p275119042.html",
        "crawl_source": "TIKI_VERIFIED_DATASET",
        "reviews": [
            {
                "review_id": "rev_p6_01",
                "author_name": "Hoàng Tuấn Kiệt",
                "rating": 5,
                "text": "Vua bàn phím cơ trong tầm giá dưới 1 triệu! Âm gõ creamy cực đã tai, stab được lube sẵn rất đều, kết nối wireless 2.4G ổn định không có độ trễ.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-13 11:10",
            },
            {
                "review_id": "rev_p6_02",
                "author_name": "Nguyễn Hải Đăng",
                "rating": 4,
                "text": "Chất lượng bàn phím tuyệt vời, gõ êm và đầm tay, giá quá hời. Tuy nhiên bên vận chuyển giao hàng hơi chậm mất 5 ngày và vỏ hộp bên ngoài bị móp một góc.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-15 16:25",
            },
            {
                "review_id": "rev_p6_03",
                "author_name": "Lương Thế Thành",
                "rating": 5,
                "text": "Hàng chính hãng có tem bảo hành 12 tháng, phụ kiện đi kèm đầy đủ keypuller và switch dự phòng. Nhân viên chăm sóc khách hàng gửi phần mềm chỉnh LED rất nhanh.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-18 20:40",
            },
            {
                "review_id": "rev_p6_04",
                "author_name": "acc_doi_thu_01",
                "rating": 1,
                "text": "Shop làm ăn tệ hại, hàng rác rưởi không nên mua nhé mọi người ơi, sang chỗ khác mà mua!!!",
                "is_verified": False,
                "has_media": False,
                "created_at": "2026-11-19 02:15",
            },
        ],
    },

    # =========================================================================
    # SẢN PHẨM 7: Shopee - Kem Chống Nắng La Roche-Posay (Phân biệt Hàng Auth vs Nỗi lo Hàng Fake)
    # =========================================================================
    {
        "product_id": "SHOPEE_66102938",
        "name": "Kem Chống Nắng Kiểm Soát Dầu La Roche-Posay Anthelios UVMune 400 Oil Control SPF50+ 50ml",
        "platform": "Shopee",
        "category": "Mỹ phẩm & Chăm sóc cá nhân",
        "brand": "La Roche-Posay",
        "shop_name": "La Roche-Posay Chính Hãng Mall",
        "price_vnd": 415000,
        "url": "https://shopee.vn/Kem-Chong-Nang-La-Roche-Posay-Anthelios-i.37251700.66102938",
        "crawl_source": "SHOPEE_VERIFIED_DATASET",
        "reviews": [
            {
                "review_id": "rev_p7_01",
                "author_name": "Trần Bảo Ngọc",
                "rating": 5,
                "text": "Mua ở gian hàng chính hãng có tem phụ tiếng Việt của công ty nhập khẩu nên hoàn toàn yên tâm không sợ hàng giả. Chất kem thấm nhanh, kiềm dầu tốt cả ngày không bị bóng nhờn.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-12 14:50",
            },
            {
                "review_id": "rev_p7_02",
                "author_name": "Nguyễn Diệu Linh",
                "rating": 5,
                "text": "Đóng gói hộp giấy cứng cáp rất đẹp, có tặng kèm 2 tuýp sữa rửa mặt mini dùng thử. Giao hàng nhanh, áp voucher săn sale giá rất hợp lý.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-15 09:20",
            },
            {
                "review_id": "rev_p7_03",
                "author_name": "Phạm Khánh Vy",
                "rating": 5,
                "text": "Công thức nấu thịt kho tàu ngon: 500g thịt ba chỉ, 4 quả trứng vịt, 2 muỗng canh nước mắm. Bình luận chỉ mang tính chất nhận xu thôi chứ kem chống nắng dùng rất thích ạ.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-18 13:10",
            },
            {
                "review_id": "rev_p7_04",
                "author_name": "Lê Thùy Trang",
                "rating": 4,
                "text": "Hàng chuẩn chính hãng check được mã lô sản xuất, bảo vệ da tốt khi đi nắng nhưng mùi cồn đặc trưng hơi nồng lúc mới thoa lên mặt.",
                "is_verified": True,
                "has_media": False,
                "created_at": "2026-11-20 17:05",
            },
        ],
    },

    # =========================================================================
    # SẢN PHẨM 8: Lazada - Nồi Chiên Không Dầu Philips HD9252/90 Chính Hãng
    # =========================================================================
    {
        "product_id": "LAZADA_88392017",
        "name": "Nồi Chiên Không Dầu Điện Tử Philips HD9252/90 Công Nghệ Rapid Air 4.1 Lít Chính Hãng",
        "platform": "Lazada",
        "category": "Gia dụng Thông minh",
        "brand": "Philips",
        "shop_name": "Philips Home Appliances Flagship",
        "price_vnd": 1850000,
        "url": "https://www.lazada.vn/products/noi-chien-khong-dau-philips-hd9252-i88392017.html",
        "crawl_source": "LAZADA_VERIFIED_DATASET",
        "reviews": [
            {
                "review_id": "rev_p8_01",
                "author_name": "Vũ Thị Thu Hương",
                "rating": 5,
                "text": "Nồi chính hãng Philips bảo hành toàn quốc 2 năm. Công nghệ Rapid Air nướng thịt và khoai tây vàng giòn đều mà không cần lật nhiều, máy chạy êm không bị ồn.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-11 18:15",
            },
            {
                "review_id": "rev_p8_02",
                "author_name": "Đặng Văn Hùng",
                "rating": 5,
                "text": "Đóng gói 2 lớp thùng carton cực kỳ chắc chắn, shipper giao hàng tận bếp rất nhiệt tình. Lớp chống dính của lòng nồi xịn, rửa nhẹ là sạch dầu mỡ.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-16 11:40",
            },
            {
                "review_id": "rev_p8_03",
                "author_name": "Ngô Bích Phương",
                "rating": 4,
                "text": "Chất lượng nồi rất bền và điều khiển cảm ứng nhạy, giá săn sale ngày đôi khá tốt. Tuy nhiên dung tích 4.1 lít chỉ vừa cho gia đình 2-3 người, nướng gà nguyên con to sẽ hơi chật.",
                "is_verified": True,
                "has_media": False,
                "created_at": "2026-11-19 20:00",
            },
        ],
    },

    # =========================================================================
    # SẢN PHẨM 9: Shopee Mall - Máy Ảnh Sony Alpha A7 Mark III Body Chính Hãng (Sản phẩm giá trị cao)
    # =========================================================================
    {
        "product_id": "SHOPEE_84120955",
        "name": "Máy Ảnh Sony Alpha A7 Mark III (Body Only) Full-Frame Mirrorless Chính Hãng",
        "platform": "Shopee",
        "category": "Máy ảnh & Ống kính (Camera & Lens)",
        "brand": "Sony",
        "shop_name": "Sony Official Flagship Store (Shopee Mall)",
        "price_vnd": 35990000,
        "url": "https://shopee.vn/May-anh-Sony-Alpha-A7-Mark-III-Body-Only-Chinh-Hang-i.84120.955102",
        "crawl_source": "SHOPEE_VERIFIED_DATASET",
        "reviews": [
            {
                "review_id": "rev_p9_01",
                "author_name": "Hoàng Bách (Studio)",
                "rating": 5,
                "text": "Máy ảnh chính hãng Sony Việt Nam nguyên seal hộp, kiểm tra shutter count chuẩn 0 shot và kích hoạt bảo hành điện tử đủ 24 tháng. Cảm biến full-frame khử nhiễu ISO cao cực tốt, dải dynamic range rộng và màu ảnh rất đẹp.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-14 09:45",
            },
            {
                "review_id": "rev_p9_02",
                "author_name": "Vũ Tuấn Anh",
                "rating": 5,
                "text": "Khả năng lấy nét tự động Eye AF bám mắt cực nhanh và chính xác cả khi chụp thiếu sáng lẫn quay video 4K. Chống rung 5 trục IBIS trên thân máy hoạt động hiệu quả, pin FZ100 chụp cả ngày sự kiện hơn 650 tấm vẫn còn 25%.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-16 15:20",
            },
            {
                "review_id": "rev_p9_03",
                "author_name": "Lâm Bảo Châu",
                "rating": 5,
                "text": "Đơn hàng giá trị cao nên shop đóng gói cực kỳ cẩn thận trong thùng carton 3 lớp bọc xốp nổ dày và niêm phong tem chống bóc. Nhân viên chăm sóc khách hàng hỗ trợ xuất hóa đơn VAT nhanh và tặng kèm thẻ nhớ SD 64GB.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-18 11:30",
            },
            {
                "review_id": "rev_p9_04",
                "author_name": "Đinh Trọng Nghĩa",
                "rating": 4,
                "text": "Body cầm đầm tay, báng cầm sâu chắc chắn, chất lượng hình ảnh hoàn toàn xứng đáng với mức giá 36 triệu. Tuy nhiên bên vận chuyển giao hàng hơi lâu mất 3 ngày làm mình chờ khá sốt ruột.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-19 18:10",
            },
        ],
    },

    # =========================================================================
    # SẢN PHẨM 10: Tiki - Ống Kính Lens Sigma 24-70mm F2.8 DG DN Art For Sony E-Mount
    # =========================================================================
    {
        "product_id": "TIKI_294810234",
        "name": "Ống Kính Lens Sigma 24-70mm F2.8 DG DN Art For Sony E-Mount Chính Hãng",
        "platform": "Tiki",
        "category": "Máy ảnh & Ống kính (Camera & Lens)",
        "brand": "Sigma",
        "shop_name": "Sigma Official Authorized Store",
        "price_vnd": 23490000,
        "url": "https://tiki.vn/ong-kinh-lens-sigma-24-70mm-f2-8-dg-dn-art-for-sony-e-p294810234.html",
        "crawl_source": "TIKI_VERIFIED_DATASET",
        "reviews": [
            {
                "review_id": "rev_p10_01",
                "author_name": "Trần Hoàng Minh (Photographer)",
                "rating": 5,
                "text": "Ống kính chính hãng nguyên seal hộp, trùng số serial giữa thân lens và phiếu bảo hành 24 tháng. Thấu kính trong vắt không một hạt bụi, độ nét căng ngay tại khẩu lớn F2.8, bokeh lên tròn mịn và không bị viền tím.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-15 10:25",
            },
            {
                "review_id": "rev_p10_02",
                "author_name": "Nguyễn Quốc Tuấn",
                "rating": 5,
                "text": "Motor lấy nét chạy cực êm và bắt nét Eye AF rất nhanh khi gắn trên body Sony A7 III chụp chân dung lẫn sự kiện. Shop đóng gói chống sốc 4 lớp kèm túi khí rất kỹ càng, giao hàng nhanh có đồng kiểm.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-17 14:40",
            },
            {
                "review_id": "rev_p10_03",
                "author_name": "Lê Anh Khoa",
                "rating": 5,
                "text": "Ngàm kim loại gia công chắc chắn, vòng zoom mượt tay, mức giá bằng một nửa so với lens GM hãng mà chất lượng đạt 95% nên quá đáng đồng tiền. Nhân viên tư vấn nhiệt tình, tặng kèm filter bảo vệ.",
                "is_verified": True,
                "has_media": True,
                "created_at": "2026-11-19 19:15",
            },
            {
                "review_id": "rev_p10_04",
                "author_name": "Phạm Đức Huy",
                "rating": 4,
                "text": "Chất lượng quang học tuyệt vời, ảnh ra chi tiết sắc nét từ tâm ra rìa ở cả tiêu cự 24mm và 70mm. Có điều trọng lượng ống kính 835g cầm chụp liên tục cả ngày hơi nặng cổ tay.",
                "is_verified": True,
                "has_media": False,
                "created_at": "2026-11-21 11:10",
            },
        ],
    },
]

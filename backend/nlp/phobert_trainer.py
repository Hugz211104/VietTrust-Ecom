"""
Kiến trúc Huấn luyện Sâu Đa tác vụ dựa trên PhoBERT (Multi-Task PhoBERT + Behavioral Fusion)
Dành cho huấn luyện trên GPU / Google Colab trong Báo cáo Thực nghiệm Đồ án Tốt nghiệp.

Mô hình kết hợp:
- Backbone ngôn ngữ tiếng Việt: `vinai/phobert-base-v2` (768 chiều)
- Vector 22 Đặc trưng Hành vi & Ngôn ngữ học (22 chiều -> MLP Projection 64 chiều)
- Nhánh đầu ra 1 (Spam/Seeding Detection Head): Phân loại 4 nhãn (AUTHENTIC, SEEDING, SPAM_REWARD, UNVERIFIED_ATTACK)
- Nhánh đầu ra 2 (6-Aspect ABSA Head): Phân loại đồng thời 6 khía cạnh x 4 trạng thái cảm xúc
"""

from typing import Dict, Any, List, Optional

try:
    import torch
    import torch.nn as nn
    from transformers import AutoModel, AutoTokenizer
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


if TORCH_AVAILABLE:
    class PhoBERTHybridSpamAndABSA(nn.Module):
        """
        Kiến trúc mạng nơ-ron đa tác vụ kết hợp PhoBERT-base-v2 và 22 đặc trưng hành vi.
        Công thức biểu diễn hợp nhất (Late Multimodal/Feature Fusion):
            z = [ Dropout(h_[CLS]) || ReLU(W_b * x_behav + b_b) ] in R^(768 + 64)
        """

        def __init__(
            self,
            pretrained_model_name: str = "vinai/phobert-base-v2",
            num_behavioral_features: int = 22,
            num_spam_classes: int = 4,
            num_aspects: int = 6,
            num_sentiment_polarities: int = 4,
            dropout_rate: float = 0.25,
        ) -> None:
            super().__init__()
            self.phobert = AutoModel.from_pretrained(pretrained_model_name)
            hidden_size = self.phobert.config.hidden_size  # 768 cho phobert-base-v2

            # Nhánh ánh xạ 22 đặc trưng hành vi & ngôn ngữ
            self.behavioral_encoder = nn.Sequential(
                nn.Linear(num_behavioral_features, 64),
                nn.BatchNorm1d(64),
                nn.ReLU(),
                nn.Dropout(dropout_rate),
            )

            fused_dim = hidden_size + 64

            # Nhánh 1: Phát hiện Đánh giá ảo (4 lớp: AUTHENTIC, SEEDING, SPAM_REWARD, UNVERIFIED_ATTACK)
            self.spam_classifier = nn.Sequential(
                nn.Linear(fused_dim, 256),
                nn.ReLU(),
                nn.Dropout(dropout_rate),
                nn.Linear(256, num_spam_classes),
            )

            # Nhánh 2: Phân tích cảm xúc 6 khía cạnh (QUALITY, PRICE, PACKAGING, SHIPPING, SERVICE, AUTHENTICITY)
            # Mỗi khía cạnh dự đoán 4 trạng thái: NOT_MENTIONED (0), NEGATIVE (1), NEUTRAL (2), POSITIVE (3)
            self.num_aspects = num_aspects
            self.num_polarities = num_sentiment_polarities
            self.absa_heads = nn.ModuleList([
                nn.Sequential(
                    nn.Linear(hidden_size, 128),
                    nn.ReLU(),
                    nn.Dropout(dropout_rate),
                    nn.Linear(128, num_sentiment_polarities),
                )
                for _ in range(num_aspects)
            ])

        def forward(
            self,
            input_ids: "torch.Tensor",
            attention_mask: "torch.Tensor",
            behavioral_features: "torch.Tensor",
        ) -> Dict[str, "torch.Tensor"]:
            outputs = self.phobert(input_ids=input_ids, attention_mask=attention_mask)
            cls_embedding = outputs.last_hidden_state[:, 0, :]  # [batch_size, 768]

            behav_repr = self.behavioral_encoder(behavioral_features)  # [batch_size, 64]
            fused_repr = torch.cat([cls_embedding, behav_repr], dim=-1)  # [batch_size, 832]

            spam_logits = self.spam_classifier(fused_repr)  # [batch_size, 4]
            aspect_logits = torch.stack(
                [head(cls_embedding) for head in self.absa_heads], dim=1
            )  # [batch_size, 6, 4]

            return {
                "spam_logits": spam_logits,
                "aspect_logits": aspect_logits,
                "fused_embedding": fused_repr,
            }


def get_phobert_architecture_summary() -> Dict[str, Any]:
    """Trả về thông số kiến trúc Deep Learning PhoBERT phục vụ hiển thị trên Dashboard & Báo cáo."""
    return {
        "backbone": "vinai/phobert-base-v2 (RoBERTa-based Vietnamese Pre-trained Language Model)",
        "hidden_dim": 768,
        "behavioral_features_dim": 22,
        "behavioral_projection_dim": 64,
        "fused_representation_dim": 832,
        "multi_task_heads": {
            "head_1_spam_seeding": "Linear(832 -> 256 -> 4) với hàm mất mát Focal Cross-Entropy Loss",
            "head_2_absa_6_aspects": "6 x Linear(768 -> 128 -> 4) cho 6 khía cạnh TMĐT Việt Nam",
        },
        "total_loss_function": "L_total = 0.55 * L_spam + 0.45 * sum_{a=1..6} L_aspect(a)",
        "torch_installed_locally": TORCH_AVAILABLE,
    }

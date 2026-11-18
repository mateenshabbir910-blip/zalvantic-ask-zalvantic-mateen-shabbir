import torch
from sentence_transformers import SentenceTransformer

MODEL_NAME = "intfloat/multilingual-e5-small"

device = "mps" if torch.backends.mps.is_available() else "cpu"

print(f"Loading model: {MODEL_NAME}")
print(f"Using device: {device}")

model = SentenceTransformer(MODEL_NAME, device=device)

texts = [
    "query: What services does Zalvantic provide?",
    "query: Zalvantic konsi services provide karta hai?",
    "passage: Zalvantic provides AI automation, Python backend development, strategy consulting and custom software solutions."
]

embeddings = model.encode(
    texts,
    normalize_embeddings=True,
    batch_size=2,
    show_progress_bar=True
)

print("\nModel test results")
print("Embedding shape:", embeddings.shape)
print("Embedding dimension:", embeddings.shape[1])
print("Vector normalized:", round(float(torch.tensor(embeddings[0]).norm()), 4))

similarity = embeddings[0] @ embeddings[2]
print("English query similarity:", round(float(similarity), 4))

similarity_roman = embeddings[1] @ embeddings[2]
print("Roman Urdu query similarity:", round(float(similarity_roman), 4))

assert embeddings.shape == (3, 384)
assert abs(float(torch.tensor(embeddings[0]).norm()) - 1.0) < 0.01

print("\nE5 MODEL TEST: PASSED")

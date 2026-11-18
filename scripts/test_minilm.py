import torch
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

device = "mps" if torch.backends.mps.is_available() else "cpu"

print(f"Loading model: {MODEL_NAME}")
print(f"Using device: {device}")

model = SentenceTransformer(MODEL_NAME, device=device)

texts = [
    "What services does Zalvantic provide?",
    "Zalvantic konsi services provide karta hai?",
    "Zalvantic provides AI automation, Python backend development, strategy consulting and custom software solutions."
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

english_similarity = embeddings[0] @ embeddings[2]
roman_similarity = embeddings[1] @ embeddings[2]

print("English query similarity:", round(float(english_similarity), 4))
print("Roman Urdu query similarity:", round(float(roman_similarity), 4))

assert embeddings.shape[0] == 3
assert embeddings.shape[1] > 0
assert abs(float(torch.tensor(embeddings[0]).norm()) - 1.0) < 0.01

print("\nMINILM MODEL TEST: PASSED")

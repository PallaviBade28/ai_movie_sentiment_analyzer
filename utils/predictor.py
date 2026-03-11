from pathlib import Path

from transformers import AutoTokenizer, RobertaForSequenceClassification
import torch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_CANDIDATES = [
    PROJECT_ROOT / "model" / "sentiment_model",
    PROJECT_ROOT / "model",
]


def _resolve_model_path() -> Path:
    for candidate in MODEL_CANDIDATES:
        if (candidate / "config.json").exists():
            return candidate
    checked_paths = ", ".join(str(path) for path in MODEL_CANDIDATES)
    raise FileNotFoundError(
        f"Could not find a Hugging Face model directory with config.json. Checked: {checked_paths}"
    )


MODEL_PATH = None
tokenizer = None
model = None
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def _load_model_once() -> None:
    global MODEL_PATH, tokenizer, model
    if tokenizer is not None and model is not None:
        return

    MODEL_PATH = _resolve_model_path()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = RobertaForSequenceClassification.from_pretrained(MODEL_PATH)
    model.to(device)
    model.eval()

def predict_sentiment(text):
    _load_model_once()


    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=512
    )

    inputs = {key: value.to(device) for key, value in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)

    probs = torch.nn.functional.softmax(outputs.logits, dim=-1)

    sentiment = torch.argmax(probs).item()

    confidence = probs[0][sentiment].item()

    label = "Positive" if sentiment == 1 else "Negative"

    return {
        "sentiment": label,
        "confidence": float(confidence)
    }
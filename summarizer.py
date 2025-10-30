from transformers import pipeline
import torch

device = 0 if torch.cuda.is_available() else -1  # ✅ -1 คือ CPU

summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=device)

def summarize_text(text):
    result = summarizer(text, max_length=120, min_length=40, do_sample=False)
    return result[0]['summary_text']

from huggingface_hub import hf_hub_download

# Automatically downloads the file and returns its local path
model_path = hf_hub_download(repo_id="iam-tsr/yolov8n-helmet-detection", filename="best.pt")
print(f"Model downloaded to: {model_path}")

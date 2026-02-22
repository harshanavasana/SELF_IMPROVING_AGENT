import os
from datasets import load_dataset

def download_and_save_wikitext():
    print("🌐 Downloading WikiText-103 from Salesforce (this may take a minute)...")
    
    # Load the 'train' split of the dataset
    ds = load_dataset("Salesforce/wikitext", "wikitext-103-raw-v1", split="train")

    # Ensure the data directory exists
    os.makedirs("data", exist_ok=True)
    file_path = "data/document_corpus.txt"

    print(f"📄 Processing and saving to {file_path}...")

    # Write the content to the text file
    with open(file_path, "w", encoding="utf-8") as f:
        for entry in ds:
            # Only write lines that aren't empty headers
            text = entry["text"].strip()
            if text:
                f.write(text + "\n")

    file_size = os.path.getsize(file_path) / (1024 * 1024)
    print(f"✅ Success! Generated {file_path}")
    print(f"📊 Final File Size: {file_size:.2f} MB")

if __name__ == "__main__":
    download_and_save_wikitext()
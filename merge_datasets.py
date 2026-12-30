
import json
import re

# Load existing student chatbot dataset
with open("intents.json", "r", encoding="utf-8") as file:
    existing_data = json.load(file)

# Load Kaggle dataset
with open("datasets/kaggle_intents.json", "r", encoding="utf-8") as file:
    kaggle_data = json.load(file)

# Only merge matching student-related intents
allowed_intents = {
    "greeting",
    "goodbye",
    "admission",
    "facilities",
    "fees",
    "scholarship"
}

def normalize(text):
    return re.sub(r"\s+", " ", text.strip().lower())

# Create lookup for existing intents
existing_lookup = {
    item["tag"].lower(): item
    for item in existing_data["intents"]
}

added_patterns = 0

for kaggle_intent in kaggle_data["intents"]:

    tag = kaggle_intent["tag"].lower()

    # Skip unrelated intents
    if tag not in allowed_intents:
        continue

    # Find matching existing intent
    if tag not in existing_lookup:
        continue

    existing_intent = existing_lookup[tag]

    # Track existing patterns
    known_patterns = {
        normalize(pattern)
        for pattern in existing_intent["patterns"]
    }

    # Add only new question patterns
    for pattern in kaggle_intent.get("patterns", []):

        if not isinstance(pattern, str) or not pattern.strip():
            continue

        cleaned_pattern = pattern.strip()
        normalized = normalize(cleaned_pattern)

        if normalized not in known_patterns:
            existing_intent["patterns"].append(cleaned_pattern)
            known_patterns.add(normalized)
            added_patterns += 1

# Save as a separate preview file
with open("intents_merged_preview.json", "w", encoding="utf-8") as file:
    json.dump(existing_data, file, indent=4, ensure_ascii=False)

total_patterns = sum(
    len(intent["patterns"])
    for intent in existing_data["intents"]
)

print("\nDATASET MERGING COMPLETED")
print("------------------------")
print("Original intents:", len(existing_lookup))
print("New patterns added:", added_patterns)
print("Total patterns after merging:", total_patterns)
print("Output file: intents_merged_preview.json")

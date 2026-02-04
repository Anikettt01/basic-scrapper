import json

# Load the scraped data
with open('interview_questions.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total questions scraped: {len(data)}")
print(f"\nFirst 3 questions:\n")

for i, q in enumerate(data[:3], 1):
    print(f"{i}. Company: {q['company']}")
    print(f"   Question: {q['question']}")
    print(f"   Source: {q['source']}")
    print(f"   Link: {q['link']}")
    print()
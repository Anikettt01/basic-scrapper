import json
import csv

with open('interview_questions.json', 'r') as f:
    data = json.load(f)

with open('questions.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['company', 'question', 'source', 'link'])
    writer.writeheader()
    for row in data:
        writer.writerow({
            'company': row['company'],
            'question': row['question'],
            'source': row['source'],
            'link': row['link']
        })

print("✅ Exported to questions.csv")
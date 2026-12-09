---
name: source-grading
description: Scores how far a source can be trusted from its type, age, data and independence. Use it to rank sources.
---

# Source grading

Give the script a JSON object on stdin:

    echo '{"type": "peer-reviewed", "year": 2023, "has_data": true, "independent": true}' | python3 scripts/grade.py

Types: peer-reviewed, government, news, blog, social. It prints the score (0 to 100), a grade from A to D and the reasons. Use the grade to order sources; do not show the score to the reader as if it were a measurement.

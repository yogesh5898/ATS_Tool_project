
from src.ranking import rank_candidates
import pandas as pd

def test_ranking():
    data = [
        {"candidate": "Alice", "total_score": 85, "skill_match": 80, "experience_match": 90, "domain_match": 80, "education_match": 100, "skills_matched": [], "skills_missing": [], "reason": ""},
        {"candidate": "Bob", "total_score": 92, "skill_match": 95, "experience_match": 90, "domain_match": 90, "education_match": 90, "skills_matched": [], "skills_missing": [], "reason": ""},
        {"candidate": "Charlie", "total_score": 70, "skill_match": 60, "experience_match": 70, "domain_match": 80, "education_match": 80, "skills_matched": [], "skills_missing": [], "reason": ""}
    ]
    
    df = rank_candidates(data)
    print("Ranking Test Output:")
    print(df[['candidate', 'total_score']])
    
    # Assert Bob is first
    if df.iloc[0]['candidate'] == 'Bob':
        print("SUCCESS: Bob is ranked first.")
    else:
        print("FAILURE: Ranking did not sort correctly.")

if __name__ == "__main__":
    test_ranking()

import pandas as pd

def rank_candidates(candidates_data):
    """
    Ranks candidates based on scores.
    Args:
        candidates_data: List of dictionaries with candidate details.
    Returns:
        pd.DataFrame: Sorted DataFrame.
    """
    if not candidates_data:
        return pd.DataFrame()
    
    df = pd.DataFrame(candidates_data)
    
    # Ensure columns exist
    expected_cols = ["candidate", "total_score", "skill_match", "experience_match", "domain_match", "education_match", "skills_matched", "skills_missing", "reason"]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = None 
            
    # Sort by total_score descending
    df = df.sort_values(by="total_score", ascending=False).reset_index(drop=True)
    
    return df

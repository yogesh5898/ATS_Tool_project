import streamlit as st
from src.parser import parse_resume
from src.llm_engine import get_llm_score
from src.ranking import rank_candidates
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="AI Resume Screen & Rank", layout="wide", page_icon="📄")

st.title("AI-Based Resume Screening & Ranking Tool 🚀")
st.markdown("Upload resumes and a job description to get a ranked list of candidates with detailed scoring.")

# Sidebar
st.sidebar.header("Configuration")
api_key = st.sidebar.text_input("Enter OpenAI API Key", type="password")
if api_key:
    os.environ["OPENAI_API_KEY"] = api_key

# Layout
col1, col2 = st.columns(2)

with col1:
    st.header("1. Upload Resumes")
    uploaded_files = st.file_uploader("Upload PDF/DOCX/TXT", accept_multiple_files=True, type=["pdf", "docx", "txt"])

with col2:
    st.header("2. Job Description")
    jd_input = st.text_area("Paste Job Description here", height=300)

if st.button("Analyze Resumes", type="primary"):
    if not uploaded_files:
        st.warning("Please upload at least one resume.")
    elif not jd_input:
        st.warning("Please provide a job description.")
    else:
        with st.spinner("Analyzing resumes... This may take a moment."):
            results = []
            progress_bar = st.progress(0)
            
            for i, file in enumerate(uploaded_files):
                text = parse_resume(file)
                if text:
                    score_data = get_llm_score(text, jd_input)
                    # Add filename for reference if candidate extraction fails
                    if score_data.get("candidate") == "Unknown" or not score_data.get("candidate"):
                        score_data["candidate"] = file.name
                    results.append(score_data)
                
                progress_bar.progress((i + 1) / len(uploaded_files))
            
            if results:
                ranked_df = rank_candidates(results)
                
                st.success("Analysis Complete!")
                
                # Top Level Metrics
                best_candidate = ranked_df.iloc[0] if not ranked_df.empty else None
                if best_candidate is not None:
                    st.metric(label="Top Candidate", value=best_candidate['candidate'], delta=f"{best_candidate['total_score']}% Match")
                
                # Visualization Row
                viz_col1, viz_col2 = st.columns(2)
                
                with viz_col1:
                    st.subheader("Candidate Rankings")
                    fig_bar = px.bar(ranked_df, x='candidate', y='total_score', 
                                     color='total_score', title="Total Score by Candidate",
                                     labels={'total_score': 'Match Score', 'candidate': 'Candidate'},
                                     range_y=[0, 100])
                    st.plotly_chart(fig_bar, use_container_width=True)
                    
                with viz_col2:
                    st.subheader("Skills & Domain Fit")
                    # Radar Chart preparation
                    categories = ['skill_match', 'experience_match', 'domain_match', 'education_match']
                    
                    fig_radar = go.Figure()
                    
                    # Add trace for top 3 candidates max to avoid clutter
                    for idx, row in ranked_df.head(3).iterrows():
                        fig_radar.add_trace(go.Scatterpolar(
                            r=[row[cat] for cat in categories],
                            theta=[cat.replace('_', ' ').title() for cat in categories],
                            fill='toself',
                            name=row['candidate']
                        ))
                    
                    fig_radar.update_layout(
                        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                        showlegend=True,
                        title="Top Candidates - Detailed Score Breakdown"
                    )
                    st.plotly_chart(fig_radar, use_container_width=True)

                # Detailed Table
                st.subheader("Detailed Analysis Results")
                
                # Determine columns to display
                display_cols = ['candidate', 'total_score', 'skill_match', 'experience_match', 
                                'domain_match', 'education_match', 'reason', 'skills_matched', 'skills_missing']
                
                st.dataframe(ranked_df[display_cols], use_container_width=True)
                
                # Export Button
                csv = ranked_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Results as CSV",
                    data=csv,
                    file_name='resume_ranking_results.csv',
                    mime='text/csv',
                )
            else:
                st.error("No valid resumes found or processing failed.")


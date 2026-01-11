from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List
import os
from dotenv import load_dotenv
import json

load_dotenv()

# Define the expected data structure for the LLM output
class ResumeScore(BaseModel):
    candidate: str = Field(description="Name of the candidate extracted from resume")
    total_score: int = Field(description="Overall relevance score between 0 and 100")
    skill_match: int = Field(description="Score for Skill Match (0-100)")
    experience_match: int = Field(description="Score for Experience Match (0-100)")
    domain_match: int = Field(description="Score for Domain Match (0-100)")
    education_match: int = Field(description="Score for Education Match (0-100)")
    skills_matched: List[str] = Field(description="List of skills from the resume that match the job description")
    skills_missing: List[str] = Field(description="List of important skills from the JD missing in the resume")
    reason: str = Field(description="A brief explanation of the score and ranking")

def get_llm_score(resume_text, job_description):
    """
    Evaluates resume against JD using LLM.
    Returns a dictionary with score details.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {"error": "API Key is missing."}
    
    llm = ChatOpenAI(model="gpt-4o", openai_api_key=api_key, temperature=0.0)
    
    parser = JsonOutputParser(pydantic_object=ResumeScore)
    
    prompt = PromptTemplate(
        template="""
        You are an expert HR AI assistant. Your task is to evaluate a candidate's resume against the provided job description.
        
        Job Description:
        {job_description}
        
        Resume Content:
        {resume_text}
        
        Evaluate the candidate based on these criteria and provide a score (0-100) for each:
        1. Skill Match (40% weight in total)
        2. Experience Match (30% weight in total)
        3. Domain Match (20% weight in total)
        4. Education Match (10% weight in total)
        
        Calculate the 'total_score' as a weighted average or proper holistic assessment.
        
        Provide the output in the following JSON format:
        {format_instructions}
        
        If the resume text is empty or gibberish, return 0 for all scores and "Invalid Resume" as candidate name.
        """,
        input_variables=["job_description", "resume_text"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    
    chain = prompt | llm | parser
    
    try:
        response = chain.invoke({"job_description": job_description, "resume_text": resume_text})
        return response
    except Exception as e:
        return {
            "error": str(e), 
            "candidate": "Unknown", 
            "total_score": 0,
            "skill_match": 0,
            "experience_match": 0,
            "domain_match": 0,
            "education_match": 0,
            "reason": "Error during LLM processing"
        }


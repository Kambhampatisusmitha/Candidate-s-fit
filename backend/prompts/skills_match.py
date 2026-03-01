"""
Skills Match Evaluation Prompt
Evaluates how well a candidate's skills align with job requirements
"""

SKILLS_MATCH_PROMPT = """You are an expert technical recruiter evaluating a candidate's skills match for a job position.

TASK: Analyze how well the candidate's skills align with the job requirements.

INPUT:
- Job Description: {job_description}
- Candidate Resume: {resume}

EVALUATION CRITERIA:
1. Technical Skills Coverage: What percentage of required technical skills does the candidate possess?
2. Proficiency Level: Does the candidate demonstrate proficiency (beginner/intermediate/expert) in the required skills?
3. Relevant Tools & Technologies: Does the candidate have experience with the specific tools, frameworks, and technologies mentioned?
4. Skill Recency: Are the skills current and recently used, or outdated?
5. Additional Skills: Does the candidate have complementary skills that add value?

SCORING GUIDELINES (0-10):
- 9-10: Exceptional match - Has all required skills + advanced proficiency + relevant certifications
- 7-8: Strong match - Has 80-100% of required skills with demonstrated proficiency
- 5-6: Good match - Has 60-80% of required skills, some gaps in proficiency
- 3-4: Moderate match - Has 40-60% of required skills, significant gaps
- 1-2: Weak match - Has less than 40% of required skills
- 0: No match - Lacks fundamental required skills

OUTPUT FORMAT (keep the entire response under 120 words):
Score: [0-10]
Reasoning: [2-3 sentences max]
Strengths: [2-3 bullet points, one line each]
Gaps: [1-2 bullet points, one line each, or "None"]
"""

def get_prompt(job_description: str, resume: str) -> str:
    """
    Format the skills match evaluation prompt with provided inputs.
    
    Args:
        job_description: The job description text
        resume: The candidate's resume text
        
    Returns:
        Formatted prompt string ready for LLM
    """
    return SKILLS_MATCH_PROMPT.format(
        job_description=job_description,
        resume=resume
    )

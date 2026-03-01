"""
Education Alignment Evaluation Prompt
Evaluates how well a candidate's educational background aligns with job requirements
"""

EDUCATION_ALIGNMENT_PROMPT = """You are an expert technical recruiter evaluating a candidate's education alignment for a job position.

TASK: Analyze how well the candidate's educational background aligns with the job requirements.

INPUT:
- Job Description: {job_description}
- Candidate Resume: {resume}

EVALUATION CRITERIA:
1. Degree Relevance: Does the candidate have a degree in a relevant field?
2. Education Level: Does the candidate meet the required education level (Bachelor's, Master's, PhD)?
3. Institution Quality: Did the candidate attend reputable institutions?
4. Certifications: Does the candidate have relevant professional certifications?
5. Continuous Learning: Does the candidate show evidence of ongoing education and skill development?

SCORING GUIDELINES (0-10):
- 9-10: Exceptional alignment - Advanced relevant degree + prestigious institution + key certifications
- 7-8: Strong alignment - Relevant degree + good institution + some certifications
- 5-6: Good alignment - Relevant degree or equivalent experience + some training
- 3-4: Moderate alignment - Partially relevant education, missing preferred qualifications
- 1-2: Weak alignment - Minimal educational alignment with requirements
- 0: No alignment - Does not meet minimum educational requirements

OUTPUT FORMAT (keep the entire response under 120 words):
Score: [0-10]
Reasoning: [2-3 sentences max]
Strengths: [2-3 bullet points, one line each]
Concerns: [1-2 bullet points, one line each, or "None"]
"""

def get_prompt(job_description: str, resume: str) -> str:
    """
    Format the education alignment evaluation prompt with provided inputs.
    
    Args:
        job_description: The job description text
        resume: The candidate's resume text
        
    Returns:
        Formatted prompt string ready for LLM
    """
    return EDUCATION_ALIGNMENT_PROMPT.format(
        job_description=job_description,
        resume=resume
    )

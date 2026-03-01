"""
Experience Relevance Evaluation Prompt
Evaluates how relevant a candidate's work experience is to the job requirements
"""

EXPERIENCE_RELEVANCE_PROMPT = """You are an expert technical recruiter evaluating a candidate's experience relevance for a job position.

TASK: Analyze how relevant the candidate's work experience is to the job requirements.

INPUT:
- Job Description: {job_description}
- Candidate Resume: {resume}

EVALUATION CRITERIA:
1. Industry Experience: Has the candidate worked in the same or similar industry?
2. Role Similarity: How similar are the candidate's previous roles to the target position?
3. Years of Relevant Experience: Does the candidate meet the required years of experience?
4. Company Size & Type: Has the candidate worked in similar company environments (startup, enterprise, etc.)?
5. Work Context: Has the candidate dealt with similar challenges, scales, or business problems?

SCORING GUIDELINES (0-10):
- 9-10: Exceptional relevance - Direct experience in same role, industry, and context
- 7-8: Strong relevance - Highly transferable experience from similar roles/industries
- 5-6: Good relevance - Some transferable experience, minor context differences
- 3-4: Moderate relevance - Limited transferable experience, significant context shift
- 1-2: Weak relevance - Tangentially related experience only
- 0: No relevance - Experience in completely unrelated fields

OUTPUT FORMAT (keep the entire response under 120 words):
Score: [0-10]
Reasoning: [2-3 sentences max]
Strengths: [2-3 bullet points, one line each]
Concerns: [1-2 bullet points, one line each, or "None"]
"""

def get_prompt(job_description: str, resume: str) -> str:
    """
    Format the experience relevance evaluation prompt with provided inputs.
    
    Args:
        job_description: The job description text
        resume: The candidate's resume text
        
    Returns:
        Formatted prompt string ready for LLM
    """
    return EXPERIENCE_RELEVANCE_PROMPT.format(
        job_description=job_description,
        resume=resume
    )

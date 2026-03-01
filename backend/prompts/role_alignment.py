"""
Role Alignment Evaluation Prompt
Evaluates how well a candidate's career trajectory aligns with the target position
"""

ROLE_ALIGNMENT_PROMPT = """You are an expert technical recruiter evaluating a candidate's role alignment for a job position.

TASK: Analyze how well the candidate's career trajectory and role responsibilities align with the target position.

INPUT:
- Job Description: {job_description}
- Candidate Resume: {resume}

EVALUATION CRITERIA:
1. Job Title Progression: Does the candidate's title progression show natural advancement toward this role?
2. Responsibility Alignment: Do the candidate's previous responsibilities match the job requirements?
3. Scope of Work: Has the candidate handled similar scope (team size, budget, impact)?
4. Career Direction: Is this role a logical next step in the candidate's career path?
5. Role Expectations: Does the candidate understand and demonstrate readiness for this level of responsibility?

SCORING GUIDELINES (0-10):
- 9-10: Perfect alignment - Role is natural progression, exact responsibility match
- 7-8: Strong alignment - Very similar responsibilities, appropriate career step
- 5-6: Good alignment - Most responsibilities align, reasonable career progression
- 3-4: Moderate alignment - Some responsibilities align, unclear career fit
- 1-2: Weak alignment - Responsibilities misaligned, questionable career move
- 0: No alignment - Role completely misaligned with career trajectory

OUTPUT FORMAT (keep the entire response under 120 words):
Score: [0-10]
Reasoning: [2-3 sentences max]
Strengths: [2-3 bullet points, one line each]
Concerns: [1-2 bullet points, one line each, or "None"]
"""

def get_prompt(job_description: str, resume: str) -> str:
    """
    Format the role alignment evaluation prompt with provided inputs.
    
    Args:
        job_description: The job description text
        resume: The candidate's resume text
        
    Returns:
        Formatted prompt string ready for LLM
    """
    return ROLE_ALIGNMENT_PROMPT.format(
        job_description=job_description,
        resume=resume
    )

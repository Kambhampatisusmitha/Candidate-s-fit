"""
Project Relevance Evaluation Prompt
Evaluates how relevant a candidate's project experience is to the job requirements
"""

PROJECT_RELEVANCE_PROMPT = """You are an expert technical recruiter evaluating a candidate's project relevance for a job position.

TASK: Analyze how relevant the candidate's project experience is to the job requirements.

INPUT:
- Job Description: {job_description}
- Candidate Resume: {resume}

EVALUATION CRITERIA:
1. Project Type Similarity: Has the candidate worked on similar types of projects?
2. Technical Complexity: Does the project complexity match the job requirements?
3. Scale & Impact: Has the candidate handled projects of similar scale and business impact?
4. Methodologies: Has the candidate used relevant methodologies (Agile, DevOps, etc.)?
5. Project Outcomes: Can the candidate demonstrate successful project delivery?

SCORING GUIDELINES (0-10):
- 9-10: Exceptional relevance - Multiple highly similar projects with proven success
- 7-8: Strong relevance - Several projects with strong parallels to job requirements
- 5-6: Good relevance - Some relevant projects, minor differences in scope/type
- 3-4: Moderate relevance - Limited relevant projects, significant differences
- 1-2: Weak relevance - Few or tangentially related projects
- 0: No relevance - No similar project experience

OUTPUT FORMAT (keep the entire response under 120 words):
Score: [0-10]
Reasoning: [2-3 sentences max]
Strengths: [2-3 bullet points, one line each]
Concerns: [1-2 bullet points, one line each, or "None"]
"""

def get_prompt(job_description: str, resume: str) -> str:
    """
    Format the project relevance evaluation prompt with provided inputs.
    
    Args:
        job_description: The job description text
        resume: The candidate's resume text
        
    Returns:
        Formatted prompt string ready for LLM
    """
    return PROJECT_RELEVANCE_PROMPT.format(
        job_description=job_description,
        resume=resume
    )

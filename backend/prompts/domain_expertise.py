"""
Domain Expertise Evaluation Prompt
Evaluates the depth of a candidate's domain knowledge and industry expertise
"""

DOMAIN_EXPERTISE_PROMPT = """You are an expert technical recruiter evaluating a candidate's domain expertise for a job position.

TASK: Analyze the depth of the candidate's domain knowledge and industry expertise relevant to the job.

INPUT:
- Job Description: {job_description}
- Candidate Resume: {resume}

EVALUATION CRITERIA:
1. Domain Knowledge: Does the candidate demonstrate deep understanding of the specific domain (fintech, healthcare, e-commerce, etc.)?
2. Industry Expertise: Has the candidate worked extensively in the target industry?
3. Domain-Specific Skills: Does the candidate possess specialized knowledge unique to this domain?
4. Regulatory/Compliance Awareness: If applicable, does the candidate understand industry regulations?
5. Business Context: Does the candidate understand the business challenges and opportunities in this domain?

SCORING GUIDELINES (0-10):
- 9-10: Exceptional expertise - Deep domain expert with years of specialized experience
- 7-8: Strong expertise - Solid domain knowledge with proven industry experience
- 5-6: Good expertise - Reasonable domain familiarity, some industry exposure
- 3-4: Moderate expertise - Limited domain knowledge, minimal industry experience
- 1-2: Weak expertise - Minimal domain familiarity
- 0: No expertise - No relevant domain experience

OUTPUT FORMAT (keep the entire response under 120 words):
Score: [0-10]
Reasoning: [2-3 sentences max]
Strengths: [2-3 bullet points, one line each]
Concerns: [1-2 bullet points, one line each, or "None"]
"""

def get_prompt(job_description: str, resume: str) -> str:
    """
    Format the domain expertise evaluation prompt with provided inputs.
    
    Args:
        job_description: The job description text
        resume: The candidate's resume text
        
    Returns:
        Formatted prompt string ready for LLM
    """
    return DOMAIN_EXPERTISE_PROMPT.format(
        job_description=job_description,
        resume=resume
    )

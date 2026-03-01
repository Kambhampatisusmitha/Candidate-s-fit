"""
Prompt Manager - Central module for managing all evaluation prompts
"""

from . import skills_match
from . import experience_relevance
from . import role_alignment
from . import project_relevance
from . import domain_expertise
from . import education_alignment
from . import technical_depth
from . import leadership_seniority
from . import achievements
from . import risk_factors

# Dictionary mapping evaluation categories to their prompt modules
PROMPT_MODULES = {
    'skills_match': skills_match,
    'experience_relevance': experience_relevance,
    'role_alignment': role_alignment,
    'project_relevance': project_relevance,
    'domain_expertise': domain_expertise,
    'education_alignment': education_alignment,
    'technical_depth': technical_depth,
    'leadership_seniority': leadership_seniority,
    'achievements': achievements,
    'risk_factors': risk_factors,
}

# List of all evaluation categories
EVALUATION_CATEGORIES = list(PROMPT_MODULES.keys())


def get_prompt(category: str, job_description: str, resume: str) -> str:
    """
    Get a formatted prompt for a specific evaluation category.
    
    Args:
        category: The evaluation category (e.g., 'skills_match', 'experience_relevance')
        job_description: The job description text
        resume: The candidate's resume text
        
    Returns:
        Formatted prompt string ready for LLM
        
    Raises:
        ValueError: If the category is not recognized
    """
    if category not in PROMPT_MODULES:
        raise ValueError(
            f"Unknown evaluation category: {category}. "
            f"Valid categories: {', '.join(EVALUATION_CATEGORIES)}"
        )
    
    return PROMPT_MODULES[category].get_prompt(job_description, resume)


def get_all_prompts(job_description: str, resume: str) -> dict:
    """
    Get all formatted prompts for all evaluation categories.
    
    Args:
        job_description: The job description text
        resume: The candidate's resume text
        
    Returns:
        Dictionary mapping category names to formatted prompts
    """
    return {
        category: module.get_prompt(job_description, resume)
        for category, module in PROMPT_MODULES.items()
    }

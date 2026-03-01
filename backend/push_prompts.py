"""
Push all evaluation prompts to Langfuse as managed prompt templates.
"""

import os
import re
import sys
from dotenv import load_dotenv
from langfuse import Langfuse

load_dotenv()

langfuse = Langfuse(
    secret_key=os.environ["LANGFUSE_SECRET_KEY"],
    public_key=os.environ["LANGFUSE_PUBLIC_KEY"],
    host=os.environ["LANGFUSE_BASE_URL"],
)

# Map each category to its raw prompt constant
from prompts import skills_match, experience_relevance, role_alignment, project_relevance
from prompts import domain_expertise, education_alignment, technical_depth
from prompts import leadership_seniority, achievements, risk_factors

PROMPTS = {
    "skills_match":           skills_match.SKILLS_MATCH_PROMPT,
    "experience_relevance":   experience_relevance.EXPERIENCE_RELEVANCE_PROMPT,
    "role_alignment":         role_alignment.ROLE_ALIGNMENT_PROMPT,
    "project_relevance":      project_relevance.PROJECT_RELEVANCE_PROMPT,
    "domain_expertise":       domain_expertise.DOMAIN_EXPERTISE_PROMPT,
    "education_alignment":    education_alignment.EDUCATION_ALIGNMENT_PROMPT,
    "technical_depth":        technical_depth.TECHNICAL_DEPTH_PROMPT,
    "leadership_seniority":   leadership_seniority.LEADERSHIP_SENIORITY_PROMPT,
    "achievements":           achievements.ACHIEVEMENTS_PROMPT,
    "risk_factors":           risk_factors.RISK_FACTORS_PROMPT,
}


def to_langfuse_template(prompt: str) -> str:
    """Convert Python {variable} placeholders to Langfuse {{variable}} syntax."""
    return re.sub(r"\{(\w+)\}", r"{{\1}}", prompt)


def push_prompts():
    success, failed = [], []

    for name, raw_prompt in PROMPTS.items():
        template = to_langfuse_template(raw_prompt)
        try:
            langfuse.create_prompt(
                name=name,
                prompt=template,
                labels=["production"],
                config={"variables": ["job_description", "resume"]},
            )
            print(f"  ✓ {name}")
            success.append(name)
        except Exception as e:
            print(f"  ✗ {name}: {e}", file=sys.stderr)
            failed.append(name)

    print(f"\n{len(success)}/{len(PROMPTS)} prompts pushed successfully.")
    if failed:
        print(f"Failed: {', '.join(failed)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    print("Pushing prompts to Langfuse...")
    push_prompts()

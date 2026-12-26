from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud, schemas

router = APIRouter(
    prefix="/api/portfolio",
    tags=["Public Portfolio"]
)

# STATIC PROFILE CONFIGURATION
PROFILE_DATA = {
    "page_title" : "Almaaz Riyaz | Python Developer & SQL Developer",
    
    "brand_first" : "Almaaz",
    "brand_second" : "Riyaz",

    "nav_cta_text" : "View Work",

    "hero_line_1" : "Building Intelligent",
    "hero_line_2" : "Data-Driven",
    "hero_accent" : "Solutions.",

    "hero_subtitle" : "I'm Almaaz Riyaz - A Python and SQL Developer passionate about building intelligent applications, working with databases, exploring AI/ML technologies, and developing modern web solutions.",

    "hero_tags" : [
        "Python Developer",
        "SQL & Database",
        "AI/ML Developer"
    ],

    "avatar_first" : "A",
    "avatar_second" : "R",

    "about_eyebrow" : "About Me",

    "about_title" : "Who I",
    "about_title_accent" : "Am",

    "about_cards" : [
        {
            "label" : "Role",
            "value" : "Python & SQL Developer"
        },
        {
            "label" : "Education",
            "value" : "BCA Student"
        },
        {
            "label" : "Focus",
            "value" : "Python, AI/ML & Full-stack Development"
        }
    ],

    "about_paragraphs": [
    "Hi, I'm Almaaz Riyaz, a Python Developer and BCA student passionate about building intelligent applications, developing efficient software solutions, and working with data.",
    "My primary technical interests include Python programming, SQL, database management, and Artificial Intelligence & Machine Learning.",
    "I also explore frontend and backend development to build functional, efficient, and user-friendly applications.",
    "I believe in continuous learning, writing clean and maintainable code, and continuously improving my problem-solving abilities.",
    "I'm open to internships, technical collaborations, and opportunities to work on innovative projects."
    ],

    "linkedin_url" : "https://www.linkedin.com/in/almaaz-riyaz-z91",
    "github_url" : "https://github.com/almaazriyaz91",
    
    "skills_eyebrow" : "Capabilities",
    "skills_title" : "My",
    "skills_title_accent" : "skills",

    "projects_eyebrow" : "Selected Work",
    "projects_title" : "Featured",
    "projects_title_accent" : "Projects",
    "project_more_text" : "More projects landing soon",
    "footer_note" : "Designed and developed by Almaaz Riyaz."
}

# GET COMPLETE PORTFOLIO DATA 
@router.get(
    "/",
    response_model=schemas.PortfolioResponse
)
def get_portfolio(
    db: Session = Depends(get_db),
):
    skills = crud.get_all_skills(db)
    projects = crud.get_all_projects(db)

    return {
        "profile" : PROFILE_DATA,
        "skills" : skills,
        "projects" : projects
    }
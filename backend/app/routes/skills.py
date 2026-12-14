from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud, schemas
from app.dependencies import get_current_admin

# ROUTER CONFIGURATION
router = APIRouter(
    prefix="/api/skills",
    tags=["Skills Management"]
)

# GET ALL SKILLS
@router.get(
    "/",
    response_model=list[schemas.SkillResponse]
)
def get_skills(
    db: Session = Depends(get_db)
):
    return crud.get_all_skills(db)


# ADD NEW SKILL 
@router.post(
    "/",
    response_model=schemas.SkillResponse,
    status_code=status.HTTP_201_CREATED
)
def create_skill(
    skill: schemas.SkillCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    return crud.create_skill(db, skill)


# REORDER SKILLS
@router.patch("/reorder")
def reorder_skills(
    reorder_data = schemas.SkillReorder,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    success = crud.reorder_skills(
        db,
        reorder_data.skill_ids
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid duplicate IDs and or skill IDs."
        )

    return {
        "message" : "Skills reordered successfully."
    }


# UPDATE SKILL 
@router.put(
    "/{skill_id}",
    response_model=schemas.SkillResponse
)
def update_skill(
    skill_id: int,
    skill_data: schemas.SkillUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    updated_skill = crud.update_skill(
        db, 
        skill_id,
        skill_data
    )

    if updated_skill is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found."
        )

    return updated_skill


# DELETE SKILL
@router.delete(
    "/{skill_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_skill(
    skill_id: int,
    db: Session = Depends(get_db),
    currrent_admin = Depends(get_current_admin)
):
    success = crud.delete_skill(
        db,
        skill_id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found."
        )

    return None
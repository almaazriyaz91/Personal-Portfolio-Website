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
    prefix="/api/projects",
    tags=["Projects Management"]
)

# GET ALL PROJECTS
@router.get(
    "/",
    response_model=list[schemas.ProjectResponse]
)
def get_projects(
    db: Session = Depends(get_db)
):
    return crud.get_all_projects(db)


# ADD NEW PROJECT
@router.post(
    "/",
    response_model=schemas.ProjectResponse,
    status_code=status.HTTP_201_CREATED
)
def create_project(
    project: schemas.ProjectCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    return crud.create_project(
        db,
        project
    )


# REORDER PROJECTS
@router.patch("/reorder")
def reorder_project(
    reorder_data: schemas.ProjectReorder,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    success = crud.reorder_projects(
        db,
        reorder_data.project_ids
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid project IDs or duplicate IDs."
        )

    return {
        "message" : "Projects reordered successfully."
    }


# UPDATE PROJECT
@router.put(
    "/{project_id}",
    response_model=schemas.ProjectResponse
)
def update_project(
    project_id: int,
    project_data: schemas.ProjectUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    updated_project = crud.update_project(
        db,
        project_id,
        project_data
    )

    if updated_project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found."
        )

    return updated_project


# DELETE PROJECT
@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    success = crud.delete_project(
        db,
        project_id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found."
        )

    return None
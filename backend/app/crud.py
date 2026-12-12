from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app import models, schemas


# SKILLS CRUD OPERATIONS
def create_skill(db: Session, skill: schemas.SkillCreate):
    try:
        next_position = (
            db.query(
                func.coalesce(
                    func.max(models.Skill.position),
                    -1
                )
            ).scalar() + 1
        )

        skill_data = skill.model_dump(
            exclude={"position"}
        )

        db_skill = models.Skill(
            **skill_data,
            position=next_position
        )

        db.add(db_skill)
        db.commit()
        db.refresh(db_skill)

        return db_skill

    except Exception:
        db.rollback()
        raise

def get_all_skills(db: Session):
    statement = (
        select(models.Skill)
        .order_by(
            models.Skill.position.asc(),
            models.Skill.id.asc()
        )
    )

    return list(db.scalars(statement).all())

def get_skill_by_id(db: Session, skill_id: int):
    return db.get(models.Skill, skill_id)

def update_skill(
        db: Session,
        skill_id: int,
        skill_data: schemas.SkillUpdate
):
    db_skill = get_skill_by_id(db, skill_id)

    if not db_skill:
        return None

    update_data = skill_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(db_skill, field, value)

    try:
        db.commit()
        db.refresh(db_skill)

        return db_skill

    except Exception:
        db.rollback()
        raise

def delete_skill(db: Session, skill_id: int):
    db_skill = get_skill_by_id(db, skill_id)

    if not db_skill:
        return False

    try:
        db.delete(db_skill)
        db.flush()

        # Normalize Remaining Positions
        remaining_skills = get_all_skills(db)

        for index, skill in enumerate(remaining_skills):
            skill.position = index

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise

def reorder_skills(
        db: Session,
        skill_ids: list[int]
):
    skills = get_all_skills(db)
    existing_ids = {skill.id for skill in skills}
    requested_ids = set(skill_ids)

    # Reject Duplicates Or Missinf/Unknown IDs 
    if(
        len(skill_ids) != len(requested_ids)
        or requested_ids != existing_ids
    ):
        return False

    skills_by_id = {
        skill.id: skill
        for skill in skills
    }

    try:
        for position, skill_id in enumerate(skill_ids):
            skills_by_id[skill_id].position = position

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


# PROJECT CRUD OPERATIONS
def create_project(
        db: Session,
        project: schemas.ProjectCreate
):
    try:
        next_position = (
            db.query(
                func.coalesce(
                    func.max(models.Project.position),
                    -1
                )
            ).scalar() + 1
        )

        project_data = project.model_dump(
            exclude={"position"}
        )

        db_project = models.Project(
            **project_data,
            position=next_position
        )

        db.add(db_project)
        db.commit()
        db.refresh(db_project)

        return db_project

    except Exception:
        db.rollback()
        raise

def get_all_projects(db: Session):
    statement = (
        select(models.Project)
        .order_by(
            models.Project.position.asc(),
            models.Project.id.asc()
        )
    )

    return list(db.scalars(statement).all())

def get_project_by_id(db: Session, project_id: int):
    return db.get(models.Project, project_id)

def update_project(
        db: Session,
        project_id: int,
        project_data: schemas.ProjectUpdate
):
    db_project = get_project_by_id(db, project_id)

    if not db_project:
        return None

    update_data = project_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(db_project, field, value)

    try:
        db.commit()
        db.refresh(db_project)

        return db_project

    except Exception:
        db.rollback()
        raise

def delete_project(db: Session, project_id: int):
    db_project = get_project_by_id(db, project_id)

    if not db_project:
        return False

    try:
        db.delete(db_project)
        db.flush()

        # Normalize Remaining Positions
        remaining_projects = get_all_projects(db)

        for index, project in enumerate(remaining_projects):
            project.position = index

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise

def reorder_projects(
        db: Session,
        project_ids: list[int]
):
    projects = get_all_projects(db)
    existing_ids = {project.id for project in projects}
    requested_ids = set(project_ids)

    # Reject Duplicates Or Missing/Unknown IDs
    if (
        len(project_ids) != len(requested_ids)
        or requested_ids != existing_ids
    ):
        return False

    projects_by_ids = {
        project.id: project
        for project in projects
    }

    try:
        for position, project_id in enumerate(project_ids):
            projects_by_ids[project_id].position = position

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


# ADMIN DATABASE OPERATIONS
def get_admin_by_username(
        db: Session,
        username: str
):
    statement = select(models.AdminUser).where(
        models.AdminUser.username == username
    )

    return db.scalar(statement)
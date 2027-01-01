from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base
from app import crud, schemas

# ==============================
# TEMPORARY TEST DATABASE
# ==============================
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False
)

def test_crud():
    print("\nStarting CRUD Tests...")

    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()

    try:
        # SKILLS TESTS 
        skill1 = crud.create_skill(
            db,
            schemas.SkillCreate(
                name="Python",
                icon_class="fa-brands fa-python",
                icon_color="#3776AB",
            )
        )

        skill2 = crud.create_skill(
            db,
            schemas.SkillCreate(
                name="SQL",
                icon_class="fa-solid fa-database",
                icon_color="#4479A1",
            )
        )
        print("Create Skill: PASSED")


        assert len(crud.get_all_skills(db)) == 2
        print("Get All Skills: PASSED")

        assert crud.get_skill_by_id(
            db, skill1.id
        ).name == "Python"
        print("Get Skill By ID: PASSED")

        updated_skill = crud.update_skill(
            db, 
            skill1.id,
            schemas.SkillUpdate(
                name="Advanced Python"
            )
        )

        assert updated_skill.name == "Advanced Python"
        print("Update Skill: PASSED")

        assert crud.reorder_skills(
            db,
            [skill2.id, skill1.id]
        )

        reordered_skills = crud.get_all_skills(db)
        assert reordered_skills[0].id == skill2.id
        print("Reorder Skill: PASSED")

        assert not crud.reorder_skills(
            db,
            [skill1.id, skill1.id]
        )
        print("Invalid Skill Reorder: PASSED")

        assert crud.delete_skill(
            db, skill1.id
        )
        print("Delete Skill: PASSED")

        assert crud.get_skill_by_id(db, skill1.id) is None
        print("Verify Skill Deletion: PASSED")

        # PROJECTS TESTS
        project1 = crud.create_project(
            db,
            schemas.ProjectCreate(
                title="Portfolio Website",
                description="Personal portfolio website.",
                live_url="https://example.com",
                badge="Web Development",
                glyph="01",
                active_dots=2
            )
        )

        project2 = crud.create_project(
            db,
            schemas.ProjectCreate(
                title="AI Assistant",
                description="Python based AI assistant.",
                live_url="https://example.org",
                badge="Python",
                glyph="02",
                active_dots=3
            )
        )
        print("Create Project: PASSED")

        assert len(crud.get_all_projects(db)) == 2
        print("Get All Projects: PASSED")

        assert crud.get_project_by_id(
            db, project1.id
        ).title == "Portfolio Website"
        print("Get Project By ID: PASSED")

        updated_project = crud.update_project(
            db,
            project1.id,
            schemas.ProjectUpdate(
                title="Updated Portfolio"
            )
        )

        assert updated_project.title == "Updated Portfolio"
        print("Update Project: PASSED")

        assert crud.reorder_projects(
            db,
            [project2.id, project1.id]
        )

        reordered_projects = crud.get_all_projects(db)

        assert reordered_projects[0].id == project2.id
        print("Reorder Project: PASSED")

        assert not crud.reorder_projects(
            db,
            [project1.id, project1.id]
        )
        print("Invalid Project Reorder: PASSED")

        assert crud.delete_project(db, project1.id)
        print("Delete Project: PASSED")

        assert crud.get_project_by_id(db, project1.id) is None
        print("Verify Project Deletion: PASSED")

        # INVALID ID TESTS 
        assert crud.update_skill(
            db,
            9999,
            schemas.SkillUpdate(name="Unknown")
        ) is None

        assert crud.delete_skill(db, 9999) is False

        assert crud.update_project(
            db,
            9999,
            schemas.ProjectUpdate(title="Unknown")
        ) is None

        assert crud.delete_project(db, 9999) is False

        print("Invalid ID Handling: PASSED")

        print("\nALL CRUD TESTS PASSED!")

    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)


if __name__ == "__main__":
    test_crud()
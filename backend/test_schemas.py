from app.schemas import (
    SkillCreate,
    SkillUpdate,
    SkillResponse,
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    SkillReorder,
    ProjectReorder
)

def test_schemas():
    print("\nStarting Schema Tests...")

    # ========================
    # SKILL CREATE TEST 
    # ========================
    skill = SkillCreate(
        name="Python",
        icon_class="fa-brands fa-python",
        icon_color="#3776AB",
        position=0
    )

    assert skill.name == "Python"
    print("SkillCreate: PASSED")

    # ========================
    # SKILL UPDATE TEST 
    # ========================
    skill_update = SkillUpdate(
        name="Advanced Python"
    )

    assert skill_update.name == "Advanced Python"
    print("SkillUpdate: PASSED")

    # ========================
    # SKILL RESPONSE TEST
    # ========================
    skill_response = SkillResponse(
        id=1,
        name="Python",
        icon_class="fa-brands fa-python",
        icon_color="#3776AB",
        position=0
    )

    assert skill_response.id == 1
    print("SkillResponse: PASSED")

    # ========================
    # PROJECT CREATE TEST
    # ========================
    project = ProjectCreate(
        title="My Portfolio",
        description="Personal Portfolio Website.",
        live_url = "https://example.com",
        badge="Web Development",
        glyph="{}",
        active_dots=3,
        position=0
    )

    assert project.title == "My Portfolio"
    print("ProjectCreate: PASSED")

    # ========================
    # PROJECT UPDATE TEST
    # ========================
    project_update = ProjectUpdate(
        title="Updated Portfolio"
    )

    assert project_update.title == "Updated Portfolio"
    print("ProjectUpdate: PASSED")

    # ========================
    # PROJECT RESPONSE TEST 
    # ========================
    project_response = ProjectResponse(
        id=1,
        title="My Portfolio",
        description="Personal Portfolio Website.",
        live_url="https://example.com",
        badge="Web Development",
        glyph="{}",
        active_dots=3,
        position=0
    )

    assert project_response.id == 1
    print("ProjectResponse: PASSED")

    # ========================
    # REORDER TEST 
    # ========================
    skill_order = SkillReorder(
        skill_ids=[3, 1, 2]
    )

    assert skill_order.skill_ids == [3, 1, 2]
    print("SkillReorder: PASSED")

    project_order = ProjectReorder(
        project_ids=[2, 3, 1]
    )

    assert project_order.project_ids == [2, 3, 1]
    print("ProjectReorder: PASSED")


    print("\nALL SCHEMA TESTS PASSED!")

if __name__ == "__main__":
    test_schemas()
"use strict";

// CONFIGURATION
const API_BASE_URL = window.API_BASE_URL;
const TOKEN_KEY = "admin_token";
const token = sessionStorage.getItem(TOKEN_KEY);

// AUTHENTICATION

if (!token) {
    window.location.replace("./login.html");
}

const authHeaders = {
    "Authorization": `Bearer ${token}`
};

async function apiRequest(endpoint, options = {}) {
    const headers = {
        ...authHeaders,
        ...(options.headers || {})
    };

    if (options.body !== undefined) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(
        `${API_BASE_URL}${endpoint}`,
        {
            ...options,
            headers
        }
    );

    if (response.status === 401) {
        sessionStorage.removeItem(TOKEN_KEY);
        window.location.replace("./login.html");
        throw new Error("Session expired. Please login again.");
    }

    if (!response.ok) {
        let errorMessage = "Something went wrong.";

        try {
            const errorData = await response.json();

            if (typeof errorData.detail === "string") {
                errorMessage = errorData.detail;

            } else if (Array.isArray(errorData.detail)) {
                errorMessage = errorData.detail
                    .map(error => error.msg)
                    .join(", ");

            }

        } catch {
            // Keep default error message.
        }
        throw new Error(errorMessage);
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}

// DOM ELEMENTS
const elements = {
    adminUsername: document.getElementById("adminUsername"),
    welcomeUsername: document.getElementById("welcomeUsername"),
    pageTitle: document.getElementById("pageTitle"),
    totalSkills: document.getElementById("totalSkills"),
    totalProjects: document.getElementById("totalProjects"),
    skillsList: document.getElementById("skillsList"),
    projectsList: document.getElementById("projectsList"),
    skillCount: document.getElementById("skillCount"),
    projectCount: document.getElementById("projectCount"),
    notification: document.getElementById("notification"),
    skillForm: document.getElementById("skillForm"),
    projectForm: document.getElementById("projectForm"),
    skillFormPanel: document.getElementById("skillFormPanel"),
    projectFormPanel: document.getElementById("projectFormPanel")
};

// APPLICATION STATE
let skills = [];
let projects = [];
let editingSkillId = null;
let editingProjectId = null;

// NOTIFICATIONS
let notificationTimer;

function notify(message, type = "success") {
    const notification = elements.notification;
    notification.textContent = message;
    notification.className = `notification ${type}`;
    notification.hidden = false;

    clearTimeout(notificationTimer);

    notificationTimer = setTimeout(() => {
        notification.hidden = true;

    }, 3500);
}
// ADMIN PROFILE
async function loadAdminProfile() {
    try {
        const admin = await apiRequest("/api/admin/me");
        elements.adminUsername.textContent = admin.username;
        elements.welcomeUsername.textContent = admin.username;

    } catch (error) {
        if (sessionStorage.getItem(TOKEN_KEY)) {
            notify(error.message, "error");
        }
    }
}
// NAVIGATION
const navigationButtons = document.querySelectorAll(
    "[data-section]"
);

const sections = {
    overview: document.getElementById("overviewSection"),
    skills: document.getElementById("skillsSection"),
    projects: document.getElementById("projectsSection")
};

const sectionTitles = {
    overview: "Dashboard Overview",
    skills: "Skills Management",
    projects: "Projects Management"
};

function showSection(sectionName) {
    Object.entries(sections).forEach(([name, section]) => {
        section.classList.toggle(
            "active",
            name === sectionName
        );
    });

    navigationButtons.forEach(button => {
        button.classList.toggle(
            "active",
            button.dataset.section === sectionName
        );
    });

    elements.pageTitle.textContent = sectionTitles[sectionName];
}

navigationButtons.forEach(button => {
    button.addEventListener("click", () => {
        showSection(button.dataset.section);
    });
});

// DASHBOARD STATISTICS
function updateStatistics() {
    elements.totalSkills.textContent = skills.length;
    elements.totalProjects.textContent = projects.length;
    elements.skillCount.textContent =
        `${skills.length} Skills`;
    elements.projectCount.textContent =
        `${projects.length} Projects`;
}

// LOAD ALL DATA
async function loadDashboardData() {
    try {
        const [skillsData, projectsData] = await Promise.all([
            apiRequest("/api/skills/"),
            apiRequest("/api/projects/")
        ]);

        skills = skillsData;
        projects = projectsData;

        renderSkills();
        renderProjects();
        updateStatistics();

    } catch (error) {
        notify(error.message, "error");
    }
}

// DOM HELPERS
function createElement(tag, className, text) {
    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== undefined) {
        element.textContent = text;
    }

    return element;
}


function createActionButton(icon, label, className, callback) {
    const button = createElement(
        "button",
        `icon-button ${className || ""}`
    );

    button.type = "button";
    button.title = label;
    button.setAttribute("aria-label", label);

    const iconElement = createElement("i", icon);

    button.appendChild(iconElement);
    button.addEventListener("click", callback);

    return button;
}

// SKILLS RENDERING
function renderSkills() {
    const container = elements.skillsList;
    container.replaceChildren();

    if (skills.length === 0) {
        container.appendChild(
            createElement(
                "p",
                "empty-message",
                "No skills available. Add your first skill!"
            )
        );
        updateStatistics();
        return;
    }

    skills.forEach((skill, index) => {
        const item = createElement(
            "div",
            "management-item"
        );

        // INFORMATION
        const information = createElement(
            "div",
            "item-information"
        );

        const iconBox = createElement(
            "div",
            "item-icon"
        );

        const icon = createElement(
            "i",
            skill.icon_class
        );

        icon.style.color = skill.icon_color || "#ffffff";
        iconBox.appendChild(icon);

        const details = createElement(
            "div",
            "item-details"
        );

        details.appendChild(
            createElement(
                "h4",
                "",
                skill.name
            )
        );

        details.appendChild(
            createElement(
                "p",
                "",
                skill.icon_class
            )
        );

        information.append(iconBox, details);

        // ACTIONS
        const actions = createElement(
            "div",
            "item-actions"
        );

        actions.appendChild(
            createActionButton(
                "fa-solid fa-arrow-up",
                "Move Up",
                "",
                () => reorderSkill(index, -1)
            )
        );

        actions.appendChild(
            createActionButton(
                "fa-solid fa-arrow-down",
                "Move Down",
                "",
                () => reorderSkill(index, 1)
            )
        );

        actions.appendChild(
            createActionButton(
                "fa-solid fa-pen",
                "Edit Skill",
                "",
                () => editSkill(skill)
            )
        );

        actions.appendChild(
            createActionButton(
                "fa-solid fa-trash",
                "Delete Skill",
                "delete",
                () => deleteSkill(skill)
            )
        );

        if (index === 0) {
            actions.children[0].disabled = true;
        }

        if (index === skills.length - 1) {
            actions.children[1].disabled = true;
        }

        item.append(information, actions);
        container.appendChild(item);
    });

    updateStatistics();
}

// SKILL FORM
document.getElementById("addSkillButton").addEventListener(
    "click",
    () => {
        resetSkillForm();
        elements.skillFormPanel.hidden = false;
        elements.skillFormPanel.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }
);

function resetSkillForm() {
    editingSkillId = null;
    elements.skillForm.reset();
    document.getElementById("skillFormTitle").textContent =
        "Add New Skill";
    document.getElementById("saveSkillButton").textContent =
        "Save Skill";
}

function editSkill(skill) {
    editingSkillId = skill.id;
    document.getElementById("skillName").value =
        skill.name;
    document.getElementById("skillIcon").value =
        skill.icon_class;
    document.getElementById("skillColor").value =
        skill.icon_color || "";
    document.getElementById("skillFormTitle").textContent =
        "Edit Skill";
    document.getElementById("saveSkillButton").textContent =
        "Update Skill";
    elements.skillFormPanel.hidden = false;
    elements.skillFormPanel.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

document.getElementById("cancelSkillButton").addEventListener(
    "click",
    () => {
        resetSkillForm();
        elements.skillFormPanel.hidden = true;
    }
);

// CREATE / UPDATE SKILL
elements.skillForm.addEventListener(
    "submit",
    async function (event) {
        event.preventDefault();

        const skillData = {
            name: document.getElementById("skillName").value.trim(),
            icon_class: document.getElementById("skillIcon").value.trim(),
            icon_color:
                document.getElementById("skillColor").value.trim() || null
        };

        const button = document.getElementById("saveSkillButton");
        button.disabled = true;

        try {
            if (editingSkillId !== null) {
                await apiRequest(
                    `/api/skills/${editingSkillId}`,
                    {
                        method: "PUT",

                        body: JSON.stringify(skillData)
                    }
                );
                notify("Skill updated successfully.");
            } else {
                await apiRequest(
                    "/api/skills/",
                    {
                        method: "POST",
                        body: JSON.stringify(skillData)
                    }
                );
                notify("New skill added successfully.");
            }

            resetSkillForm();

            elements.skillFormPanel.hidden = true;
            await loadDashboardData();

        } catch (error) {
            notify(error.message, "error");

        } finally {
            button.disabled = false;
        }
    }
);

// DELETE SKILL
async function deleteSkill(skill) {
    const confirmed = confirm(
        `Are you sure you want to delete "${skill.name}"?`
    );

    if (!confirmed) return;

    try {
        await apiRequest(
            `/api/skills/${skill.id}`,
            {
                method: "DELETE"
            }
        );

        notify("Skill deleted successfully.");
        await loadDashboardData();

    } catch (error) {
        notify(error.message, "error");
    }
}

// REORDER SKILLS
async function reorderSkill(index, direction) {
    const newIndex = index + direction;

    if (
        newIndex < 0 ||
        newIndex >= skills.length
    ) return;

    const reordered = [...skills];
    const temp = reordered[index];

    reordered[index] = reordered[newIndex];
    reordered[newIndex] = temp;

    const skillIds = reordered.map(skill => skill.id);

    try {
        await apiRequest(
            "/api/skills/reorder",
            {
                method: "PATCH",
                body: JSON.stringify({
                    skill_ids: skillIds
                })
            }
        );

        skills = reordered;
        renderSkills();
        notify("Skills reordered successfully.");

    } catch (error) {
        notify(error.message, "error");
    }
}

// PROJECTS RENDERING
function renderProjects() {
    const container = elements.projectsList;
    container.replaceChildren();

    if (projects.length === 0) {
        container.appendChild(
            createElement(
                "p",
                "empty-message",
                "No projects available. Add your first project!"
            )
        );

        updateStatistics();
        return;
    }

    projects.forEach((project, index) => {
        const item = createElement(
            "div",
            "management-item"
        );

        // INFORMATION
        const information = createElement(
            "div",
            "item-information"
        );

        const iconBox = createElement(
            "div",
            "item-icon"
        );
        iconBox.appendChild(
            createElement(
                "i",
                "fa-solid fa-folder"
            )
        );

        const details = createElement(
            "div",
            "item-details"
        );

        details.appendChild(
            createElement(
                "h4",
                "",
                project.title
            )
        );

        details.appendChild(
            createElement(
                "p",
                "",
                project.description
            )
        );

        details.appendChild(
            createElement(
                "p",
                "",
                project.live_url || "No live URL"
            )
        );

        information.append(iconBox, details);

        // ACTIONS
        const actions = createElement(
            "div",
            "item-actions"
        );

        actions.appendChild(
            createActionButton(
                "fa-solid fa-arrow-up",
                "Move Up",
                "",
                () => reorderProject(index, -1)
            )
        );

        actions.appendChild(
            createActionButton(
                "fa-solid fa-arrow-down",
                "Move Down",
                "",
                () => reorderProject(index, 1)
            )
        );

        actions.appendChild(
            createActionButton(
                "fa-solid fa-pen",
                "Edit Project",
                "",
                () => editProject(project)
            )
        );

        actions.appendChild(
            createActionButton(
                "fa-solid fa-trash",
                "Delete Project",
                "delete",
                () => deleteProject(project)
            )
        );

        if (index === 0) {
            actions.children[0].disabled = true;
        }

        if (index === projects.length - 1) {
            actions.children[1].disabled = true;
        }

        item.append(information, actions);
        container.appendChild(item);
    });

    updateStatistics();
}

// PROJECT FORM
document.getElementById("addProjectButton").addEventListener(
    "click",
    () => {
        resetProjectForm();
        elements.projectFormPanel.hidden = false;
        elements.projectFormPanel.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }
);

function resetProjectForm() {
    editingProjectId = null;
    elements.projectForm.reset();
    document.getElementById("projectDots").value = 1;
    document.getElementById("projectFormTitle").textContent =
        "Add New Project";
    document.getElementById("saveProjectButton").textContent =
        "Save Project";
}

function editProject(project) {
    editingProjectId = project.id;
    document.getElementById("projectTitle").value =
        project.title;
    document.getElementById("projectDescription").value =
        project.description;
    document.getElementById("projectUrl").value =
        project.live_url || "";
    document.getElementById("projectBadge").value =
        project.badge;
    document.getElementById("projectGlyph").value =
        project.glyph;
    document.getElementById("projectDots").value =
        project.active_dots;
    document.getElementById("projectFormTitle").textContent =
        "Edit Project";
    document.getElementById("saveProjectButton").textContent =
        "Update Project";
    elements.projectFormPanel.hidden = false;
    elements.projectFormPanel.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

document.getElementById("cancelProjectButton").addEventListener(
    "click",
    () => {
        resetProjectForm();
        elements.projectFormPanel.hidden = true;
    }
);

// CREATE / UPDATE PROJECT
elements.projectForm.addEventListener(
    "submit",
    async function (event) {
        event.preventDefault();

        const projectData = {
            title:
                document.getElementById("projectTitle").value.trim(),

            description:
                document.getElementById("projectDescription").value.trim(),

            live_url:
                document.getElementById("projectUrl").value.trim() || null,

            badge:
                document.getElementById("projectBadge").value.trim() || "Project",

            glyph:
                document.getElementById("projectGlyph").value.trim() || "01",

            active_dots:
                Number(document.getElementById("projectDots").value)
        };

        const button = document.getElementById("saveProjectButton");
        button.disabled = true;

        try {
            if (editingProjectId !== null) {
                await apiRequest(
                    `/api/projects/${editingProjectId}`,
                    {
                        method: "PUT",
                        body: JSON.stringify(projectData)
                    }
                );
                notify("Project updated successfully.");

            } else {
                await apiRequest(
                    "/api/projects/",
                    {
                        method: "POST",
                        body: JSON.stringify(projectData)
                    }
                );
                notify("New project added successfully.");
            }

            resetProjectForm();
            elements.projectFormPanel.hidden = true;
            await loadDashboardData();

        } catch (error) {
            notify(error.message, "error");
        } finally {
            button.disabled = false;
        }
    }
);

// DELETE PROJECT
async function deleteProject(project) {
    const confirmed = confirm(
        `Are you sure you want to delete "${project.title}"?`
    );

    if (!confirmed) return;

    try {
        await apiRequest(
            `/api/projects/${project.id}`,
            {
                method: "DELETE"
            }
        );
        notify("Project deleted successfully.");
        await loadDashboardData();

    } catch (error) {
        notify(error.message, "error");
    }
}

// REORDER PROJECTS
async function reorderProject(index, direction) {
    const newIndex = index + direction;

    if (
        newIndex < 0 ||
        newIndex >= projects.length
    ) return;

    const reordered = [...projects];
    const temp = reordered[index];

    reordered[index] = reordered[newIndex];
    reordered[newIndex] = temp;

    const projectIds = reordered.map(project => project.id);

    try {
        await apiRequest(
            "/api/projects/reorder",
            {
                method: "PATCH",

                body: JSON.stringify({
                    project_ids: projectIds
                })
            }
        );

        projects = reordered;
        renderProjects();
        notify("Projects reordered successfully.");

    } catch (error) {
        notify(error.message, "error");
    }
}
// LOGOUT
document.getElementById("logoutButton").addEventListener(
    "click",
    function () {
        const confirmed = confirm(
            "Are you sure you want to logout?"
        );

        if (!confirmed) return;
        sessionStorage.removeItem(TOKEN_KEY);
        window.location.replace("./login.html");
    }
);

// INITIALIZATION
async function initializeDashboard() {
    if (!token) return;
    await loadAdminProfile();
    await loadDashboardData();
}
initializeDashboard();
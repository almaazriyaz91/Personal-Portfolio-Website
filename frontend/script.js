// BACKEND API CONFIGURATION CHECK
if (!window.API_BASE_URL) {
    console.error("Backend API URL is not configured.");
}

// CURRENT YEAR
var yearElement = document.getElementById('year');
if (yearElement) {
    yearElement.textContent = new Date().getFullYear();
}

// LOADER
(function () {
    var mark = document.getElementById('loaderMark');
    var bar = document.getElementById('loaderBar');
    var pct = document.getElementById('loaderPct');
    var loader = document.getElementById('loader');

    if (!mark || !bar || !pct || !loader) {
        return;
    }

    var name = "ALMAAZ RIYAZ";
    name.split('').forEach(function (ch, i) {
        var span = document.createElement('span');
        span.textContent = ch === ' ' ? '\u00A0' : ch;
        span.style.animationDelay = (i * 0.035) + 's';

        if (i >= 7) {
            span.classList.add('accent');
        }
        mark.appendChild(span);
    });

    var progress = 0;
    var interval = setInterval(function () {
        progress += Math.random() * 18;
        if (progress >= 100) {
            progress = 100;
        }
        bar.style.setProperty('--p', progress + '%');
        pct.textContent = Math.round(progress) + '%';
        if (progress >= 100) {
            clearInterval(interval);
            setTimeout(function () {
                loader.classList.add('done');
                document.body.style.overflow = '';
            }, 350);
        }
    }, 140);

    window.addEventListener('load', function () {
        progress = Math.max(progress, 92);
    });
})();

// NAVIGATION SCROLL STATE + MOBILE MENU
var nav = document.getElementById('siteNav');
if (nav) {
    window.addEventListener('scroll', function () {
        nav.classList.toggle('scrolled', window.scrollY > 20);
    });
}

var menuToggle = document.getElementById('menuToggle');
var mobilePanel = document.getElementById('mobilePanel');

if (menuToggle && mobilePanel) {
    menuToggle.addEventListener('click', function () {
        var open = mobilePanel.classList.toggle('open');
        menuToggle.setAttribute('aria-expanded', open);
    });

    mobilePanel.querySelectorAll('a').forEach(function (a) {
        a.addEventListener('click', function () {
            mobilePanel.classList.remove('open');
            menuToggle.setAttribute('aria-expanded', 'false');
        });
    });
}

// INTERACTIVE EFFECTS
// REVEAL, 3D TILT, GLOW, STAGGER
var isFinePointer = window.matchMedia('(pointer: fine)').matches;
var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var revealObserver = null;

if ('IntersectionObserver' in window) {
    revealObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {

            if (entry.isIntersecting) {
                entry.target.classList.add('in');
                revealObserver.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.15
    });
}

function observeReveals() {
    document.querySelectorAll('.reveal').forEach(function (el) {
        if (el.classList.contains('in')) {
            return;
        }
        if (revealObserver) {
            revealObserver.observe(el);
        } else {
            el.classList.add('in');
        }
    });
}

function initTiltAndGlow() {
    if (!isFinePointer || reduceMotion) {
        return;
    }

    var visual = document.getElementById('heroVisual');
    var card = document.getElementById('avatarCard');

    // Hero 3D Tilt
    if (visual && card && !visual.dataset.boundTilt) {
        visual.dataset.boundTilt = '1';
        visual.addEventListener('mousemove', function (e) {
            var rect = visual.getBoundingClientRect();
            var x = (e.clientX - rect.left) / rect.width - 0.5;
            var y = (e.clientY - rect.top) / rect.height - 0.5;
            card.style.transform =
                'rotateY(' + (x * 22) + 'deg) rotateX(' + (-y * 22) + 'deg)';
        });

        visual.addEventListener('mouseleave', function () {
            card.style.transform = 'rotateY(0deg) rotateX(0deg)';
        });
    }

    // Project Card Tilt
    document.querySelectorAll('[data-tilt]').forEach(function (cardEl) {
        if (cardEl.dataset.boundTilt) {
            return;
        }

        cardEl.dataset.boundTilt = '1';
        cardEl.addEventListener('mousemove', function (e) {
            var rect = cardEl.getBoundingClientRect();
            var x = (e.clientX - rect.left) / rect.width - 0.5;
            var y = (e.clientY - rect.top) / rect.height - 0.5;
            cardEl.style.transform =
                'rotateY(' + (x * 8) + 'deg) rotateX(' + (-y * 8) + 'deg) translateY(-6px)';
        });

        cardEl.addEventListener('mouseleave', function () {
            cardEl.style.transform =
                'rotateY(0deg) rotateX(0deg) translateY(0)';
        });
    });

    // Skills Glow
    document.querySelectorAll('.skill-card').forEach(function (el) {
        if (el.dataset.boundGlow) {
            return;
        }
        el.dataset.boundGlow = '1';
        el.addEventListener('mousemove', function (e) {
            var rect = el.getBoundingClientRect();
            el.style.setProperty('--mx', (e.clientX - rect.left) + 'px');
            el.style.setProperty('--my', (e.clientY - rect.top) + 'px');
        });
    });
}

// STAGGER ANIMATION
function applyStagger() {
    document.querySelectorAll('.skills-grid, .projects-grid').forEach(function (group) {
        Array.from(group.children).forEach(function (child, i) {
            child.style.setProperty('--i', i);
        });
    });
}

// Initial animations
observeReveals();
initTiltAndGlow();
applyStagger();

// BACKEND HYDRATION
(function hydrateFromBackend() {
    // BRAND HELPER
    function setBrand(el, first, second, dotClass) {
        if (!el) {
            return;
        }
        el.textContent = '';
        el.appendChild(document.createTextNode(first || ''));
        var sep = document.createElement('span');
        if (dotClass) {
            sep.className = dotClass;
        }
        sep.textContent = '.';
        el.appendChild(sep);
        el.appendChild(document.createTextNode(second || ''));
    }

    // SECTION HEADING HELPER
    function setSectionHeading(el, mainText, accentText) {
        if (!el) {
            return;
        }
        el.textContent = '';
        el.appendChild(
            document.createTextNode((mainText || '') + ' ')
        );
        var em = document.createElement('em');
        em.textContent = accentText || '';
        el.appendChild(em);
    }

    // SAFE EXTERNAL URL VALIDATION
    function getSafeExternalUrl(value) {
        if (!value || typeof value !== 'string') {
            return null;
        }

        try {
            var url = new URL(value.trim());

            if (
                url.protocol !== 'https:' &&
                url.protocol !== 'http:'
            ) {
                return null;
            }

            return url.href;
        } catch (error) {
            return null;
        }
    }

    // PORTFOLIO STATUS MESSAGE
    function setPortfolioStatus(message, type) {
        var container = document.querySelector('#projects .container');

        if (!container) {
            return;
        }

        var status = document.getElementById('portfolioDataStatus');

        if (!status) {
            status = document.createElement('div');
            status.id = 'portfolioDataStatus';
            status.className = 'portfolio-data-status';
            status.setAttribute('role', 'status');
            status.setAttribute('aria-live', 'polite');

            var projectsGrid = container.querySelector('.projects-grid');
            
            if (projectsGrid) {
                container.insertBefore(status, projectsGrid);
            } else {
                container.appendChild(status);
            }
        }
        status.className = 'portfolio-data-status ' + type;
        status.textContent = message;
        status.hidden = !message;
    }

    // RENDER PORTFOLIO DATA
    function renderPortfolio(data) {
        if (!data || !data.profile) {
            return;
        }

        var p = data.profile;

        // PAGE TITLE
        if (p.page_title) {
            document.title = p.page_title;
        }

        // BRAND
        setBrand(
            document.querySelector('.logo'),
            p.brand_first,
            p.brand_second,
            'dot'
        );

        setBrand(
            document.querySelector('.footer-brand'),
            p.brand_first,
            p.brand_second,
            ''
        );

        // NAVIGATION CTA
        var navCta = document.querySelector('.nav-cta');
        if (navCta && p.nav_cta_text) {
            navCta.textContent = p.nav_cta_text;
        }

        // HERO TITLE
        var heroTitle = document.querySelector('.hero-title');
        if (heroTitle) {
            var lines = heroTitle.querySelectorAll('.line');
            if (lines[0]) {
                lines[0].textContent = p.hero_line_1 || '';
            }
            if (lines[1]) {
                lines[1].textContent = '';
                lines[1].appendChild(
                    document.createTextNode((p.hero_line_2 || '') + ' ')
                );
                var accentEm = document.createElement('em');
                accentEm.className = 'accent';
                accentEm.textContent = p.hero_accent || '';
                lines[1].appendChild(accentEm);
            }
        }

        // HERO SUBTITLE
        var heroSub = document.querySelector('.hero-sub');
        if (heroSub) {
            heroSub.textContent = p.hero_subtitle || '';
        }

        // HERO TAGS
        var heroTags = document.querySelector('.hero-tags');
        if (heroTags && Array.isArray(p.hero_tags)) {
            heroTags.textContent = '';
            p.hero_tags.forEach(function (tagText) {
                var span = document.createElement('span');
                span.className = 'tag';
                span.textContent = tagText;
                heroTags.appendChild(span);
            });
        }

        // AVATAR MONOGRAM
        var avatarMono = document.querySelector('.avatar-mono');
        if (avatarMono) {
            avatarMono.textContent = '';
            avatarMono.appendChild(
                document.createTextNode(p.avatar_first || '')
            );
            var avSpan = document.createElement('span');
            avSpan.textContent = p.avatar_second || '';
            avatarMono.appendChild(avSpan);
        }

        // ABOUT SECTION
        var aboutEyebrow = document.querySelector('#about .eyebrow');
        if (aboutEyebrow) {
            aboutEyebrow.textContent = p.about_eyebrow || '';
        }

        setSectionHeading(
            document.querySelector('#about .section-title'),
            p.about_title,
            p.about_title_accent
        );

        // ABOUT SIDE CARDS
        var aboutSideCardsWrap = document.querySelector('#about .about-side > div');
        if (aboutSideCardsWrap && Array.isArray(p.about_cards)) {
            aboutSideCardsWrap.textContent = '';
            p.about_cards.forEach(function (card) {
                var cardDiv = document.createElement('div');
                cardDiv.className = 'about-card';
                var lbl = document.createElement('div');
                lbl.className = 'label';
                lbl.textContent = card.label || '';
                var val = document.createElement('div');
                val.className = 'value';
                val.textContent = card.value || '';
                cardDiv.appendChild(lbl);
                cardDiv.appendChild(val);
                aboutSideCardsWrap.appendChild(cardDiv);
            });
        }

        // ABOUT PARAGRAPHS
        var aboutTextWrap = document.querySelector('#about .about-text');
        if (aboutTextWrap && Array.isArray(p.about_paragraphs)) {
            var aboutBtns = aboutTextWrap.querySelector('.about-buttons');
            Array.from(aboutTextWrap.querySelectorAll('p')).forEach(function (oldP) {
                oldP.remove();
            });

            p.about_paragraphs.forEach(function (text) {
                var para = document.createElement('p');
                para.textContent = text;
                if (aboutBtns) {
                    aboutTextWrap.insertBefore(para, aboutBtns);
                } else {
                    aboutTextWrap.appendChild(para);
                }
            });
        }

        // SOCIAL PROFILE LINKS
        function updateSocialLinks(selector, value) {
            var safeUrl = getSafeExternalUrl(value);
            document.querySelectorAll(selector).forEach(function (link) {
                if (safeUrl) {
                    link.href = safeUrl;
                    link.target = '_blank';
                    link.rel = 'noopener noreferrer';
                    link.hidden = false;
                } else {
                    link.removeAttribute('href');
                    link.hidden = true;
                }
            });
        }

        updateSocialLinks(
            "a.linkedin, .footer-social a[aria-label='LinkedIn']",
            p.linkedin_url
        );

        updateSocialLinks(
            "a.github, .footer-social a[aria-label='GitHub']",
            p.github_url
        );

        // SKILLS SECTION
        var skillsEyebrow = document.querySelector('#skills .eyebrow');

        if (skillsEyebrow) {
            skillsEyebrow.textContent = p.skills_eyebrow || '';
        }

        setSectionHeading(
            document.querySelector('#skills .section-title'),
            p.skills_title,
            p.skills_title_accent
        );

        var skillsGrid = document.querySelector('.skills-grid');
        if (skillsGrid && Array.isArray(data.skills)) {
            skillsGrid.textContent = '';
            if (data.skills.length === 0) {
                var emptySkills = document.createElement('p');
                emptySkills.className = 'portfolio-empty-state';
                emptySkills.textContent = 'Skills will be updated soon.';
                skillsGrid.appendChild(emptySkills);
            } else {
                data.skills.forEach(function (skill) {
                    var card = document.createElement('div');
                    card.className = 'skill-card reveal';
                    var icon = document.createElement('i');
                    icon.className = skill.icon_class || 'fa-solid fa-code';
                    if (skill.icon_color) {
                        icon.style.color = skill.icon_color;
                    }
                    var nameSpan = document.createElement('span');
                    nameSpan.className = 'skill-name';
                    nameSpan.textContent = skill.name || '';
                    card.appendChild(icon);
                    card.appendChild(nameSpan);
                    skillsGrid.appendChild(card);
                });
            }
        }

        // PROJECTS SECTION
        var projectsEyebrow = document.querySelector('#projects .eyebrow');
        if (projectsEyebrow) {
            projectsEyebrow.textContent = p.projects_eyebrow || '';
        }

        setSectionHeading(
            document.querySelector('#projects .section-title'),
            p.projects_title,
            p.projects_title_accent
        );

        var projectsGrid = document.querySelector('.projects-grid');
        if (projectsGrid && Array.isArray(data.projects)) {
            projectsGrid.textContent = '';

            // EMPTY PROJECTS STATE
            if (data.projects.length === 0) {
                var emptyProjects = document.createElement('p');
                emptyProjects.className = 'portfolio-empty-state';
                emptyProjects.textContent =
                    'New projects will be added soon.';
                projectsGrid.appendChild(emptyProjects);
            }

            // RENDER PROJECT CARDS
            else {
                data.projects.forEach(function (proj) {
                    var article = document.createElement('article');
                    article.className = 'project-card reveal';
                    article.setAttribute('data-tilt', '');

                    // Project Media
                    var media = document.createElement('div');
                    media.className = 'project-media';
                    var badge = document.createElement('span');
                    badge.className = 'badge';
                    badge.textContent = proj.badge || '';
                    var glyph = document.createElement('span');
                    glyph.className = 'glyph';
                    glyph.textContent = proj.glyph || '';
                    media.appendChild(badge);
                    media.appendChild(glyph);

                    // Project Body
                    var body = document.createElement('div');
                    body.className = 'project-body';

                    // Project Title
                    var title = document.createElement('h3');
                    title.className = 'project-title';
                    title.textContent = proj.title || 'Untitled Project';

                    // Project Description
                    var desc = document.createElement('p');
                    desc.className = 'project-desc';
                    desc.textContent = proj.description || '';

                    // Project Footer
                    var footer = document.createElement('div');
                    footer.className = 'project-footer';

                    // Safe Project URL
                    var safeUrl = getSafeExternalUrl(proj.live_url);
                    if (safeUrl) {
                        var link = document.createElement('a');
                        link.className = 'project-link';
                        link.href = safeUrl;
                        link.target = '_blank';
                        link.rel = 'noopener noreferrer';
                        link.appendChild(
                            document.createTextNode('Visit Website ')
                        );
                        var extIcon = document.createElement('i');
                        extIcon.className =
                            'fa-solid fa-arrow-up-right-from-square';
                        link.appendChild(extIcon);
                        footer.appendChild(link);
                    } else {
                        var unavailable = document.createElement('span');
                        unavailable.className =
                            'project-link project-link-disabled';
                        unavailable.textContent = 'Link unavailable';
                        footer.appendChild(unavailable);
                    }

                    // Project Tags
                    var tags = document.createElement('div');
                    tags.className = 'project-tags';
                    for (var i = 0; i < 3; i++) {
                        var dot = document.createElement('span');
                        if (i < (proj.active_dots || 0)) {
                            dot.className = 'active';
                        }
                        tags.appendChild(dot);
                    }

                    // Append Elements
                    footer.appendChild(tags);
                    body.appendChild(title);
                    body.appendChild(desc);
                    body.appendChild(footer);
                    article.appendChild(media);
                    article.appendChild(body);
                    projectsGrid.appendChild(article);
                });

                // MORE PROJECTS MESSAGE
                var moreDiv = document.createElement('div');
                moreDiv.className = 'project-more reveal';
                var moreIcon = document.createElement('i');
                moreIcon.className = 'fa-solid fa-layer-group';
                var moreSpan = document.createElement('span');
                moreSpan.textContent =
                    p.project_more_text || 'More projects landing soon';
                moreDiv.appendChild(moreIcon);
                moreDiv.appendChild(moreSpan);
                projectsGrid.appendChild(moreDiv);
            }
        }

        // FOOTER
        var footerNote = document.querySelector('.footer-note');
        if (footerNote && p.footer_note) {
            footerNote.textContent = p.footer_note;
        }

        // REINITIALIZE DYNAMIC ELEMENT EFFECTS
        applyStagger();
        initTiltAndGlow();
        observeReveals();
    }

    // FETCH PORTFOLIO DATA FROM BACKEND
    if (!window.API_BASE_URL) {
        console.error('Backend API URL is not configured.');
        setPortfolioStatus(
            'Live portfolio updates are currently unavailable. Showing saved content.',
            'error'
        );
        return;
    }

    var controller = new AbortController();
    var timeoutId = setTimeout(function () {
        controller.abort();
    }, 12000);

    setPortfolioStatus(
        'Checking for the latest portfolio updates...',
        'loading'
    );

    fetch(
        window.API_BASE_URL.replace(/\/+$/, '') + '/api/portfolio/',
        {
            method: 'GET',
            headers: {
                'Accept': 'application/json'
            },
            signal: controller.signal
        }
    )

    .then(function (response) {
        if (!response.ok) {
            throw new Error(
                'Portfolio API returned status ' + response.status
            );
        }
        return response.json();
    })

    .then(function (data) {
        if (
            !data ||
            !data.profile ||
            typeof data.profile !== 'object' ||
            Array.isArray(data.profile) ||
            !Array.isArray(data.skills) ||
            !Array.isArray(data.projects)
        ) {
            throw new Error('Invalid portfolio API response.');
        }

        console.log('Portfolio API Data:', data);
        renderPortfolio(data);
        setPortfolioStatus('', 'success');

        console.log(
            'Portfolio successfully updated from backend.'
        );
    })

    .catch(function (error) {
        console.error('Portfolio API Error:', error);

        var message = error.name === 'AbortError'
            ? 'The server is taking too long to respond. Showing saved portfolio content.'
            : 'Unable to connect to the backend. Showing saved portfolio content.';
        setPortfolioStatus(message, 'error');
    })

    .finally(function () {
        clearTimeout(timeoutId);
    });
})();
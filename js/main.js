/* =====================================================
   CLEO BEVERAGES
   WEBSITE JAVASCRIPT
===================================================== */


// Lets CSS know scripts are running (used by scroll reveal,
// so content is never hidden if JavaScript fails to load).
document.documentElement.classList.add("js");


const prefersReducedMotion =
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;


/* =====================================================
   NAVBAR SCROLL EFFECT
===================================================== */

const navbar = document.querySelector(".navbar");

function updateNavbar() {

    if (!navbar) return;

    const scrolled = window.scrollY > 40;

    navbar.classList.toggle("scrolled", scrolled);

    navbar.style.boxShadow = scrolled
        ? "0 10px 30px rgba(7,27,99,.08)"
        : "none";

}


/* =====================================================
   MOBILE MENU
===================================================== */

const menuToggle = document.querySelector(".menu-toggle");
const navbarNav = document.querySelector(".navbar-nav");

if (menuToggle && navbarNav) {

    menuToggle.addEventListener("click", () => {

        const isOpen = navbarNav.classList.toggle("open");

        menuToggle.setAttribute("aria-expanded", isOpen);

    });

    // Close the menu when a link is chosen
    navbarNav.querySelectorAll("a").forEach(link => {

        link.addEventListener("click", () => {

            navbarNav.classList.remove("open");

            menuToggle.setAttribute("aria-expanded", "false");

        });

    });

}


/* =====================================================
   SMOOTH ANCHOR SCROLL
===================================================== */

document.querySelectorAll('a[href^="#"]').forEach(anchor => {

    anchor.addEventListener("click", function (event) {

        const targetId = this.getAttribute("href");

        if (targetId.length < 2) return;

        const target = document.querySelector(targetId);

        if (!target) return;

        event.preventDefault();

        target.scrollIntoView({
            behavior: prefersReducedMotion ? "auto" : "smooth",
            block: "start"
        });

    });

});


/* =====================================================
   ACTIVE NAVIGATION
===================================================== */

const sections = document.querySelectorAll("section[id]");
const navLinks = document.querySelectorAll(".navbar-nav a");

function updateActiveNavigation() {

    let currentSection = "";

    sections.forEach(section => {

        const sectionTop = section.offsetTop - 180;

        if (window.scrollY >= sectionTop) {

            currentSection = section.getAttribute("id");

        }

    });

    navLinks.forEach(link => {

        link.classList.toggle(
            "active",
            link.getAttribute("href") === `#${currentSection}`
        );

    });

}


/* =====================================================
   SCROLL LISTENER (throttled to one update per frame)
===================================================== */

let ticking = false;

window.addEventListener("scroll", () => {

    if (ticking) return;

    ticking = true;

    requestAnimationFrame(() => {

        updateNavbar();

        updateActiveNavigation();

        ticking = false;

    });

}, { passive: true });

window.addEventListener("load", () => {

    updateNavbar();

    updateActiveNavigation();

});


/* =====================================================
   SCROLL REVEAL
   Cards and headings fade up as they come into view.
===================================================== */

const revealGroups = [
    ".section-header",
    ".about-content",
    ".stats",
    ".product-intro",
    ".size-grid",
    ".steps",
    ".why-grid",
    ".pillar-grid",
    ".b2b-grid",
    ".private-card",
    ".facility-grid",
    ".dealership-content",
    ".contact-grid"
];

const revealTargets = [];

revealGroups.forEach(selector => {

    document.querySelectorAll(selector).forEach(group => {

        const isGrid =
            group.matches(".stats, .size-grid, .steps, .why-grid, .pillar-grid, .b2b-grid, .facility-grid, .contact-grid, .product-intro");

        // In grids, reveal each card with a small stagger
        const items = isGrid
            ? Array.from(group.children).filter(el => !el.matches(".steps-line"))
            : [group];

        items.forEach((item, index) => {

            item.classList.add("reveal");

            item.style.setProperty("--delay", `${(index % 6) * 0.08}s`);

            revealTargets.push(item);

        });

    });

});

if ("IntersectionObserver" in window && !prefersReducedMotion) {

    const observer = new IntersectionObserver(entries => {

        entries.forEach(entry => {

            if (!entry.isIntersecting) return;

            entry.target.classList.add("visible");

            observer.unobserve(entry.target);

        });

    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });

    revealTargets.forEach(el => observer.observe(el));

} else {

    revealTargets.forEach(el => el.classList.add("visible"));

}


/* =====================================================
   PACK SIZE CARD TILT (desktop only)
===================================================== */

document.querySelectorAll(".size-card").forEach(card => {

    card.addEventListener("mousemove", event => {

        if (window.innerWidth <= 768 || prefersReducedMotion) return;

        const rect = card.getBoundingClientRect();

        const rotateY = (((event.clientX - rect.left) / rect.width) - 0.5) * 6;
        const rotateX = (((event.clientY - rect.top) / rect.height) - 0.5) * -6;

        card.style.transform =
            `perspective(900px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-8px)`;

    });

    // Clear the inline style so the normal CSS (incl. hover) applies again
    card.addEventListener("mouseleave", () => {

        card.style.transform = "";

    });

});


/* =====================================================
   FOOTER YEAR
===================================================== */

const yearEl = document.getElementById("year");

if (yearEl) {

    yearEl.textContent = new Date().getFullYear();

}

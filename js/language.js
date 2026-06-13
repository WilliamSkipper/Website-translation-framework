// language.js

document.addEventListener("DOMContentLoaded", function () {
  const links = document.querySelectorAll(".language-selector a");

  // Function to set active language based on URL parameter
  function setActiveLanguage() {
    const urlParams = new URLSearchParams(window.location.search);
    const currentLang = urlParams.get('lang') || 'en'; // Default to 'en' if no lang parameter

    // Remove active class from all links
    links.forEach(link => {
      link.classList.remove('active');
    });

    // Add active class to current language
    const activeLink = document.querySelector(`[data-lang="${currentLang}"]`);
    if (activeLink) {
      activeLink.classList.add('active');
    }
  }

  // Set active language on page load
  setActiveLanguage();

  // Add click handlers
  links.forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault(); // prevent default anchor behavior
      const lang = link.getAttribute("data-lang");

      // Get current URL without query string
      const baseUrl = window.location.origin + window.location.pathname;

      // Redirect with ?lang=xx
      window.location.href = `${baseUrl}?lang=${lang}`;
    });
  });
});
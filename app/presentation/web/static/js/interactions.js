// Gestion des interactions de la page d'accueil

document.addEventListener("DOMContentLoaded", function () {
  // Gestion du formulaire de recherche
  const searchForm = document.getElementById("searchForm");
  const searchInput = document.getElementById("searchInput");

  if (searchForm) {
    searchForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const query = searchInput.value.trim();
      if (query) {
        console.log("Recherche:", query);
        // Rediriger vers les résultats de recherche
        window.location.href = `/search?q=${encodeURIComponent(query)}`;
      }
    });
  }

  // Gestion des pilules de catégories
  const categoryPills = document.querySelectorAll(".category-pill");
  categoryPills.forEach((pill) => {
    pill.addEventListener("click", function () {
      categoryPills.forEach((p) => p.classList.remove("active"));
      this.classList.add("active");

      const category = this.getAttribute("data-category");
      console.log("Catégorie sélectionnée:", category);
      // Charger les contenus de la catégorie
      loadContentsByCategory(category);
    });
  });

  // Gestion des boutons bookmark
  const bookmarkButtons = document.querySelectorAll(".bookmark-btn");
  bookmarkButtons.forEach((btn) => {
    btn.addEventListener("click", function (e) {
      e.preventDefault();
      this.classList.toggle("active");
      const documentId = this.getAttribute("data-document-id");

      if (this.classList.contains("active")) {
        this.innerHTML = "♥";
        saveBookmark(documentId);
      } else {
        this.innerHTML = "♡";
        removeBookmark(documentId);
      }
    });
  });

  // Gestion du sélecteur de discipline
  const disciplineSelect = document.getElementById("disciplineSelect");
  if (disciplineSelect) {
    disciplineSelect.addEventListener("change", function () {
      const discipline = this.value;
      console.log("Discipline changée:", discipline);
      loadContentsByDiscipline(discipline);
    });
  }

  // Gestion du bouton recherche avancée
  const advancedSearchBtn = document.getElementById("advancedSearchBtn");
  if (advancedSearchBtn) {
    advancedSearchBtn.addEventListener("click", function () {
      // Ouvrir le formulaire de recherche avancée
      window.location.href = "/advanced-search";
    });
  }

  // Animation au scroll
  observeScrollAnimations();
});

// Charger les contenus par catégorie
function loadContentsByCategory(category) {
  console.log("Chargement des contenus pour:", category);
  // À implémenter avec HTMX ou Fetch API
  // Exemple avec Fetch:
  /*
  fetch(`/api/contents/category/${category}`)
    .then(response => response.json())
    .then(data => updateCarousel(data));
  */
}

// Charger les contenus par discipline
function loadContentsByDiscipline(discipline) {
  console.log("Chargement des contenus pour la discipline:", discipline);
  // À implémenter
}

// Sauvegarder un signet
function saveBookmark(documentId) {
  console.log("Signet sauvegardé:", documentId);
  // À implémenter avec appel API
}

// Supprimer un signet
function removeBookmark(documentId) {
  console.log("Signet supprimé:", documentId);
  // À implémenter avec appel API
}

// Observer pour animations au scroll
function observeScrollAnimations() {
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("animate-slide-in-up");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.1 },
  );

  document.querySelectorAll(".animate-on-scroll").forEach((el) => {
    observer.observe(el);
  });
}

// Navigation du carrousel fluide
function setupCarouselNavigation() {
  const carousels = document.querySelectorAll(".carousel");

  carousels.forEach((carousel) => {
    const prevBtn =
      carousel.previousElementSibling?.querySelector(".carousel-prev");
    const nextBtn =
      carousel.nextElementSibling?.querySelector(".carousel-next");

    if (prevBtn) {
      prevBtn.addEventListener("click", () => {
        carousel.scrollLeft -= 300;
      });
    }

    if (nextBtn) {
      nextBtn.addEventListener("click", () => {
        carousel.scrollLeft += 300;
      });
    }
  });
}

// Appeler setupCarouselNavigation après le DOM chargé
document.addEventListener("DOMContentLoaded", setupCarouselNavigation);

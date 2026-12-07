document.addEventListener('DOMContentLoaded', () => {
  const dateInput = document.querySelector('input[name="service_date"]');
  if (dateInput && !dateInput.min) {
    const today = new Date();
    dateInput.min = [
      today.getFullYear(),
      String(today.getMonth() + 1).padStart(2, '0'),
      String(today.getDate()).padStart(2, '0')
    ].join('-');
  }

  const menuToggle = document.querySelector('.menu-toggle');
  const publicNav = document.querySelector('#public-nav');
  if (menuToggle && publicNav) {
    menuToggle.addEventListener('click', () => {
      const isOpen = menuToggle.getAttribute('aria-expanded') === 'true';
      menuToggle.setAttribute('aria-expanded', String(!isOpen));
      menuToggle.setAttribute('aria-label', isOpen ? 'Open menu' : 'Close menu');
      publicNav.classList.toggle('is-open', !isOpen);
    });

    publicNav.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        menuToggle.setAttribute('aria-expanded', 'false');
        menuToggle.setAttribute('aria-label', 'Open menu');
        publicNav.classList.remove('is-open');
      });
    });
  }

  const cards = Array.from(document.querySelectorAll('[data-service-card]'));
  const searchInputs = Array.from(document.querySelectorAll('[data-service-search]'));
  const filterButtons = Array.from(document.querySelectorAll('[data-service-filter]'));
  const emptyMessage = document.querySelector('[data-filter-empty]');
  let activeCategory = 'all';
  let searchTerm = '';

  const updateServices = () => {
    let visibleCount = 0;
    cards.forEach(card => {
      const matchesCategory = activeCategory === 'all' || card.dataset.category === activeCategory;
      const searchableText = `${card.dataset.search || ''} ${card.textContent}`.toLocaleLowerCase();
      const matchesSearch = !searchTerm || searchableText.includes(searchTerm);
      const isVisible = matchesCategory && matchesSearch;
      card.hidden = !isVisible;
      if (isVisible) visibleCount += 1;
    });
    if (emptyMessage) emptyMessage.hidden = visibleCount > 0;
  };

  searchInputs.forEach(input => {
    input.addEventListener('input', () => {
      searchTerm = input.value.trim().toLocaleLowerCase();
      searchInputs.forEach(otherInput => {
        if (otherInput !== input) otherInput.value = input.value;
      });
      updateServices();
    });
  });

  filterButtons.forEach(button => {
    button.addEventListener('click', () => {
      activeCategory = button.dataset.serviceFilter;
      filterButtons.forEach(filter => {
        const isActive = filter === button;
        filter.classList.toggle('is-active', isActive);
        filter.setAttribute('aria-pressed', String(isActive));
      });
      updateServices();
    });
  });

  document.querySelectorAll('[data-confirm]').forEach(button => {
    button.addEventListener('click', event => {
      if (!window.confirm(button.dataset.confirm)) event.preventDefault();
    });
  });

  document.querySelectorAll('.booking-details').forEach(details => {
    details.addEventListener('toggle', () => {
      if (!details.open) return;
      document.querySelectorAll('.booking-details[open]').forEach(other => {
        if (other !== details) other.open = false;
      });
    });
  });

  document.querySelectorAll('.booking-form').forEach(form => {
    form.addEventListener('submit', () => {
      const submit = form.querySelector('button[type="submit"]');
      if (submit) {
        submit.disabled = true;
        submit.textContent = 'Sending request…';
      }
    });
  });

  document.querySelectorAll('.flash').forEach((toast, index) => {
    window.setTimeout(() => {
      toast.classList.add('is-dismissing');
      window.setTimeout(() => toast.remove(), 300);
    }, 5000 + index * 250);
  });

  const revealItems = document.querySelectorAll('.service-card, .stat, .panel');
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    revealItems.forEach(item => item.classList.add('reveal-item'));
    document.body.classList.add('reveal-ready');
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('reveal-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });
    revealItems.forEach(item => observer.observe(item));
  }
});

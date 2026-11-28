document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('input[type="date"], input[name="service_date"]').forEach(input => {
    if (!input.min) input.min = new Date().toISOString().slice(0, 10);
  });

  document.querySelectorAll('[data-confirm]').forEach(button => {
    button.addEventListener('click', event => {
      if (!window.confirm(button.dataset.confirm)) event.preventDefault();
    });
  });

  document.querySelectorAll('.button, .service-card, .stat, .panel').forEach(el => {
    el.classList.add('interactive');
  });

  document.querySelectorAll('.flash').forEach((toast, index) => {
    toast.classList.add('toast-enter');
    setTimeout(() => toast.classList.add('toast-leave'), 4200 + index * 300);
  });

  document.querySelectorAll('.booking-form').forEach(form => {
    form.addEventListener('submit', () => {
      const submit = form.querySelector('button[type="submit"], button:not([type])');
      if (submit) {
        submit.disabled = true;
        submit.textContent = 'Submitting…';
      }
    });
  });

  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => entry.isIntersecting && entry.target.classList.add('reveal-visible'));
  }, { threshold: 0.12 });
  document.querySelectorAll('.service-card, .stat, .panel').forEach(el => observer.observe(el));
});

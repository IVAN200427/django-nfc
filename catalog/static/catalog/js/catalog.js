document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('[data-submit-once]').forEach(function (form) {
    form.addEventListener('submit', function () {
      const submitButton = form.querySelector('[data-submit-button]');

      if (!submitButton || submitButton.disabled) {
        return;
      }

      submitButton.disabled = true;
      submitButton.textContent = submitButton.dataset.submittingText || 'Sending...';
    });
  });

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cards = document.querySelectorAll('.product-card');

  if (!cards.length || reduceMotion || !('IntersectionObserver' in window)) {
    return;
  }

  document.documentElement.classList.add('js-cards');

  const observer = new IntersectionObserver(function (entries, currentObserver) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) {
        return;
      }

      entry.target.classList.add('is-visible');
      currentObserver.unobserve(entry.target);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -24px 0px' });

  cards.forEach(function (card) {
    observer.observe(card);
  });
});

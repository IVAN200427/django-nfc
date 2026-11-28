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

      const card = entry.target;
      const index = Number(card.dataset.cardIndex || 0);

      card.style.transitionDelay = (Math.min(index % 12, 11) * 45) + 'ms';
      card.classList.add('is-visible');
      window.setTimeout(function () {
        card.style.transitionDelay = '';
      }, 700);
      currentObserver.unobserve(card);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -24px 0px' });

  cards.forEach(function (card, index) {
    card.dataset.cardIndex = index;
    observer.observe(card);
  });
});

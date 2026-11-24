document.addEventListener('DOMContentLoaded', function () {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const revealTargets = document.querySelectorAll('.reveal');
  const counters = document.querySelectorAll('[data-count]');
  const navbar = document.querySelector('.site-navbar');
  const navSentinel = document.querySelector('.nav-sentinel');

  if (navbar && navSentinel && 'IntersectionObserver' in window) {
    const navObserver = new IntersectionObserver(function (entries) {
      navbar.classList.toggle('is-transparent', entries[0].isIntersecting);
    }, { threshold: 0 });
    navObserver.observe(navSentinel);
  }

  if (reduceMotion) {
    counters.forEach(function (element) {
      element.textContent = Number(element.dataset.count).toLocaleString();
    });
    return;
  }

  document.documentElement.classList.add('js-reveal');

  function animateCount(element, target) {
    const duration = 1400;
    const start = performance.now();
    element.textContent = '0';

    function tick(now) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      element.textContent = Math.round(target * eased).toLocaleString();

      if (progress < 1) {
        requestAnimationFrame(tick);
      } else {
        element.textContent = target.toLocaleString();
      }
    }

    requestAnimationFrame(tick);
  }

  if (!('IntersectionObserver' in window)) {
    revealTargets.forEach(function (element) {
      element.classList.add('is-visible');
    });
    counters.forEach(function (element) {
      element.textContent = Number(element.dataset.count).toLocaleString();
    });
    return;
  }

  const revealObserver = new IntersectionObserver(function (entries, observer) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) {
        return;
      }
      entry.target.classList.add('is-visible');
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -32px 0px' });

  revealTargets.forEach(function (element) {
    revealObserver.observe(element);
  });

  const countObserver = new IntersectionObserver(function (entries, observer) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) {
        return;
      }
      const target = Number(entry.target.dataset.count);
      if (Number.isFinite(target)) {
        animateCount(entry.target, target);
      }
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.6 });

  counters.forEach(function (element) {
    countObserver.observe(element);
  });
});

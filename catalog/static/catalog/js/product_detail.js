document.addEventListener('DOMContentLoaded', function () {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const infoPanel = document.querySelector('.product-detail-info');

  if (infoPanel) {
    if (reduceMotion) {
      infoPanel.classList.add('is-visible');
    } else if ('IntersectionObserver' in window) {
      document.documentElement.classList.add('js-product-detail');
      window.setTimeout(function () {
        infoPanel.classList.add('is-visible');
      }, 600);
      const infoObserver = new IntersectionObserver(function (entries, observer) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) {
            return;
          }
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        });
      }, { threshold: 0.12 });

      infoObserver.observe(infoPanel);
    } else {
      infoPanel.classList.add('is-visible');
    }
  }

  const lightbox = document.getElementById('product-lightbox');
  const lightboxOpen = document.querySelector('[data-lightbox-open]');

  if (lightbox && lightboxOpen) {
    const dialog = lightbox.querySelector('.product-lightbox__dialog');
    const closeButtons = lightbox.querySelectorAll('[data-lightbox-close]');
    const focusableSelector = 'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])';
    let lastFocused = null;

    function getFocusable() {
      return Array.prototype.filter.call(
        dialog.querySelectorAll(focusableSelector),
        function (element) {
          return !element.disabled && element.offsetParent !== null;
        }
      );
    }

    function handleKeydown(event) {
      if (event.key === 'Escape') {
        event.preventDefault();
        closeLightbox();
        return;
      }

      if (event.key !== 'Tab') {
        return;
      }

      const focusable = getFocusable();

      if (!focusable.length) {
        event.preventDefault();
        return;
      }

      const first = focusable[0];
      const last = focusable[focusable.length - 1];

      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      } else if (!dialog.contains(document.activeElement)) {
        event.preventDefault();
        first.focus();
      }
    }

    function openLightbox() {
      lastFocused = document.activeElement;
      lightbox.hidden = false;
      document.body.classList.add('product-lightbox-open');
      const closeButton = dialog.querySelector('[data-lightbox-close]');
      if (closeButton) {
        closeButton.focus();
      }
      document.addEventListener('keydown', handleKeydown);
    }

    function closeLightbox() {
      lightbox.hidden = true;
      document.body.classList.remove('product-lightbox-open');
      document.removeEventListener('keydown', handleKeydown);
      if (lastFocused && typeof lastFocused.focus === 'function') {
        lastFocused.focus();
      }
    }

    lightboxOpen.addEventListener('click', openLightbox);
    closeButtons.forEach(function (button) {
      button.addEventListener('click', closeLightbox);
    });
  }

  const errorSummary = document.querySelector('[data-quote-error-summary]');
  if (errorSummary) {
    errorSummary.focus();
  }

  const successMessage = document.querySelector('[data-quote-success]');
  if (successMessage) {
    successMessage.focus();
  }

  const quoteForm = document.querySelector('[data-quote-form]');
  if (quoteForm) {
    quoteForm.addEventListener('submit', function () {
      const submitButton = quoteForm.querySelector('[data-quote-submit]');
      if (!submitButton || submitButton.disabled) {
        return;
      }
      submitButton.disabled = true;
      submitButton.textContent = 'Sending...';
    });
  }
});

// The demo (an iframe of /demo/) says when its 30 answers are up; the page brings its App Store button forward.
window.addEventListener('message', e => {
  if (!e.data || e.data.jm !== 'demo-end') return;
  const b = document.querySelector('[data-cta]'); if (!b) return;
  b.scrollIntoView({ behavior: 'smooth', block: 'center' }); b.classList.remove('flash'); void b.offsetWidth; b.classList.add('flash');
});

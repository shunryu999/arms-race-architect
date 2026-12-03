'use strict';

// Redirect bookmarks to the interactive research views that moved off the homepage.
function routeArchiveBookmark() {
  const archiveViews = ['#timeline', '#timeline-2017-11-01', '#network', '#money', '#sources', '#method', '#claims', '#japan'];
  if (document.body.dataset.page === 'story' && archiveViews.includes(location.hash)) {
    location.replace('archive.html' + location.hash);
  }
}
routeArchiveBookmark();
window.addEventListener('hashchange', routeArchiveBookmark);

document.querySelectorAll('button[data-copy]').forEach(button => {
  button.hidden = false;
  button.addEventListener('click', async () => {
    const output = button.parentElement.querySelector('output');
    try {
      await navigator.clipboard.writeText(button.dataset.copy);
      output.textContent = 'Link copied.';
    } catch {
      output.textContent = 'Copy this address: ' + button.dataset.copy;
    }
  });
});

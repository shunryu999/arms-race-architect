'use strict';
// Preserve bookmarks to the interactive views that previously lived on index.html.
function routeArchiveBookmark() {
  const hash = location.hash;
  if (['#timeline','#timeline-2017-11-01','#network','#money','#sources','#method','#claims','#japan'].includes(hash)) {
    location.replace('archive.html' + hash);
  }
}
routeArchiveBookmark();
window.addEventListener('hashchange', routeArchiveBookmark);

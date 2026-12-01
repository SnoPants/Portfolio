// Shared header behaviour for every page: dropdowns open on click/tap and keyboard
// (mouse hover is handled in site.css). Also wires the image lightbox on sub-pages.

(() => {
  const dropdowns = document.querySelectorAll('.dropdown');

  function setDropdown(dropdown, open) {
    dropdown.classList.toggle('open', open);
    dropdown.querySelector('.dropbtn').setAttribute('aria-expanded', String(open));
  }

  dropdowns.forEach(dropdown => {
    dropdown.querySelector('.dropbtn').addEventListener('click', () => {
      const willOpen = !dropdown.classList.contains('open');
      dropdowns.forEach(other => setDropdown(other, false));
      setDropdown(dropdown, willOpen);
    });

    dropdown.addEventListener('focusout', e => {
      if (!dropdown.contains(e.relatedTarget)) setDropdown(dropdown, false);
    });
  });

  document.addEventListener('click', e => {
    if (!e.target.closest('.dropdown')) dropdowns.forEach(d => setDropdown(d, false));
  });

  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const open = document.querySelector('.dropdown.open');
    if (open) {
      setDropdown(open, false);
      open.querySelector('.dropbtn').focus();
    }
  });

  // Sub-page lightbox: any <button data-zoom="src"> opens #lightbox.
  const lightbox = document.getElementById('lightbox');
  const shots = document.querySelectorAll('[data-zoom]');
  if (!lightbox || !shots.length) return;

  const lightboxImg = document.getElementById('lightbox-img');
  let opener = null;

  function closeZoom() {
    if (!lightbox.classList.contains('active')) return;
    lightbox.classList.remove('active');
    if (opener) opener.focus();
  }

  shots.forEach(shot => shot.addEventListener('click', () => {
    opener = shot;
    const img = shot.querySelector('img');
    lightboxImg.src = shot.dataset.zoom;
    lightboxImg.alt = img ? img.alt : '';
    lightbox.classList.add('active');
  }));

  lightbox.addEventListener('click', closeZoom);
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeZoom();
  });
})();

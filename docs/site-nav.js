// Close an open menu after choosing a link, clicking elsewhere, or pressing Escape.
(function () {
  var menus = document.querySelectorAll('nav.site-nav details');
  function close(except) { menus.forEach(function (d) { if (d !== except) d.open = false; }); }
  document.addEventListener('click', function (e) {
    close(e.target.closest('a') ? null : e.target.closest('nav.site-nav details'));
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var open = document.querySelector('nav.site-nav details[open]');
    if (open) { open.open = false; open.querySelector('summary').focus(); }
  });
})();

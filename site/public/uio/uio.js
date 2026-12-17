/* @ds-bundle: {"format":4,"namespace":"UiO","components":[]} */
/* UiO — behaviour for the CSS components in bundle.css. Plain DOM, no dependencies.
   UiO.init(root) wires everything under root; each initX(root) wires one component.
   Safe to call more than once. */
(function () {
  var UiO = window.UiO || {};

  function each(root, selector, fn) {
    Array.prototype.forEach.call((root || document).querySelectorAll(selector), fn);
  }
  function once(el, key) {
    if (el['__uio_' + key]) return false;
    el['__uio_' + key] = true;
    return true;
  }
  function target(button) {
    var id = button.getAttribute('aria-controls');
    return id ? document.getElementById(id) : null;
  }

  /* Accordion: button[aria-expanded][aria-controls] inside .uio-accordion__header */
  UiO.initAccordions = function (root) {
    each(root, '.uio-accordion__header button', function (b) {
      if (!once(b, 'acc')) return;
      b.addEventListener('click', function () {
        var open = b.getAttribute('aria-expanded') !== 'true';
        b.setAttribute('aria-expanded', String(open));
        var panel = target(b);
        if (panel) panel.hidden = !open;
      });
    });
  };

  /* Expandable fact box: .uio-fact-box--expandable with a .uio-fact-box__toggle button */
  UiO.initFactBoxes = function (root, labels) {
    var more = (labels && labels.more) || 'Read more';
    var less = (labels && labels.less) || 'Show less';
    each(root, '.uio-fact-box--expandable .uio-fact-box__toggle', function (b) {
      if (!once(b, 'fact')) return;
      b.addEventListener('click', function () {
        var box = b.closest('.uio-fact-box');
        var open = !box.classList.contains('is-expanded');
        box.classList.toggle('is-expanded', open);
        b.setAttribute('aria-expanded', String(open));
        var label = b.querySelector('span');
        if (label) label.textContent = open ? less : more;
      });
    });
  };

  /* App header: dropdown menus and the small-screen menu toggle */
  UiO.initAppHeader = function (root) {
    each(root, '.uio-app-header__core', function (core) {
      if (!once(core, 'hdr')) return;
      var buttons = core.querySelectorAll('.uio-app-menu__button');
      function closeAll(except) {
        Array.prototype.forEach.call(buttons, function (o) {
          if (o === except) return;
          o.setAttribute('aria-expanded', 'false');
          var list = target(o);
          if (list) list.hidden = true;
        });
      }
      Array.prototype.forEach.call(buttons, function (b) {
        b.addEventListener('click', function () {
          var open = b.getAttribute('aria-expanded') !== 'true';
          closeAll(b);
          b.setAttribute('aria-expanded', String(open));
          var list = target(b);
          if (list) list.hidden = !open;
        });
      });
      var toggle = core.querySelector('.uio-app-header__menu-toggle');
      if (toggle) {
        toggle.addEventListener('click', function () {
          var open = !core.classList.contains('is-menu-open');
          core.classList.toggle('is-menu-open', open);
          toggle.setAttribute('aria-expanded', String(open));
        });
      }
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') closeAll(null);
      });
      document.addEventListener('click', function (e) {
        if (!core.contains(e.target)) closeAll(null);
      });
    });
  };

  /* Notification: the close button hides its notification */
  UiO.initNotifications = function (root) {
    each(root, '.uio-notification__close', function (b) {
      if (!once(b, 'note')) return;
      b.addEventListener('click', function () {
        var note = b.closest('.uio-notification');
        if (note) note.hidden = true;
      });
    });
  };

  UiO.init = function (root) {
    UiO.initAccordions(root);
    UiO.initFactBoxes(root);
    UiO.initAppHeader(root);
    UiO.initNotifications(root);
  };

  window.UiO = UiO;
})();

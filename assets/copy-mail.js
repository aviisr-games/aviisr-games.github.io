/* "Copy address" beside the support email. The button stays hidden without JavaScript. Nothing is counted or
 * stored. If the clipboard is blocked, the address is selected so it can be copied by hand. */
(function () {
  'use strict';
  Array.prototype.forEach.call(document.querySelectorAll('button[data-copy]'), function (button) {
    var box = button.parentNode;
    var status = box.querySelector('[role="status"]');
    function say(attr) {
      status.textContent = '';
      setTimeout(function () { status.textContent = box.querySelector(attr).textContent; }, 50);
    }
    function select() {
      var range = document.createRange();
      range.selectNodeContents(box.querySelector('a[href^="mailto:"]'));
      var selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      say('[data-copy-fail]');
    }
    button.hidden = false;
    button.addEventListener('click', function () {
      if (!navigator.clipboard || !navigator.clipboard.writeText) { select(); return; }
      navigator.clipboard.writeText(button.getAttribute('data-copy'))
        .then(function () { say('[data-copy-done]'); }, select);
    });
  });
})();

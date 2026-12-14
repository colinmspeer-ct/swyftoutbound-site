// Swyft Outbound: small progressive enhancement for lead forms. The site works without JS
// (the form falls back to a plain mailto: post). With JS, it opens the visitor's email app
// with a readable subject and body addressed to the address in data-email.
(function () {
  var forms = document.querySelectorAll('form.lead-form');
  for (var i = 0; i < forms.length; i++) setup(forms[i]);
  function setup(form) {
    var status = form.querySelector('.form-status');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var trap = form.querySelector('input[name="_gotcha"]');
      if (trap && trap.value) return;
      var email = form.getAttribute('data-email');
      var data = new FormData(form);
      var lines = [];
      data.forEach(function (v, k) {
        if (k === '_gotcha' || !String(v).trim()) return;
        lines.push(k.charAt(0).toUpperCase() + k.slice(1) + ': ' + v);
      });
      lines.push('Page: ' + location.href);
      var company = data.get('company');
      var subject = 'Swyft Outbound inquiry' + (company ? ' from ' + company : '');
      location.href = 'mailto:' + email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(lines.join('\n'));
      if (status) status.textContent = 'Opening your email app. If nothing happens, email ' + email + ' or call 267-606-8667.';
    });
  }
})();

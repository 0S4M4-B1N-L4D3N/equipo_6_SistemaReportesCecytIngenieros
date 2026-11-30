// Da el estilo de Bootstrap a los campos que genera Django con {{ form.as_div }}
document.querySelectorAll('form input, form textarea, form select').forEach(function (campo) {
  if (campo.type === 'checkbox') {
    campo.classList.add('form-check-input');
  } else if (campo.tagName === 'SELECT') {
    campo.classList.add('form-select');
  } else if (campo.type !== 'hidden' && campo.type !== 'submit') {
    campo.classList.add('form-control');
  }
});
document.querySelectorAll('form label').forEach(function (label) {
  label.classList.add('form-label');
});

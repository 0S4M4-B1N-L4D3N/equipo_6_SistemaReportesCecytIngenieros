// ===== JavaScript propio del proyecto =====
document.addEventListener('DOMContentLoaded', function () {

  // 1) Darle estilo de Bootstrap a los campos que genera Django con {{ form.as_p }}
  document.querySelectorAll('form input, form textarea, form select').forEach(function (campo) {
    if (['hidden', 'submit', 'button', 'checkbox', 'radio'].includes(campo.type)) return;
    campo.classList.add('form-control');
  });
  document.querySelectorAll('form label').forEach(function (label) {
    label.classList.add('form-label');
  });

  // 2) Cerrar automáticamente las alertas de éxito después de 4 segundos
  document.querySelectorAll('.alert-success.alert-dismissible').forEach(function (alerta) {
    setTimeout(function () {
      bootstrap.Alert.getOrCreateInstance(alerta).close();
    }, 4000);
  });
});

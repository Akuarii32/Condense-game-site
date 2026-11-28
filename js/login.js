// login.js: checks the login form and logs the person in.

const form = document.getElementById('login-form');

// If someone is already logged in, there is nothing to do here.
if (getCurrentUser() !== null) {
  window.location.href = 'account.html';
}

form.addEventListener('submit', function (event) {
  event.preventDefault();
  clearErrors();

  const email = document.getElementById('email').value.trim().toLowerCase();
  const password = document.getElementById('password').value;

  // Empty fields
  if (email === '') {
    showError('email', 'Enter your email address.');
  }
  if (password === '') {
    showError('password', 'Enter your password.');
  }
  if (document.querySelector('[aria-invalid="true"]') !== null) {
    focusFirstError();
    return;
  }

  // Look for an account with this email AND this password.
  const users = getUsers();
  let found = null;
  for (let i = 0; i < users.length; i++) {
    if (users[i].email === email && users[i].password === password) {
      found = users[i];
    }
  }

  if (found === null) {
    // One message for both "unknown email" and "wrong password", so it does not reveal which emails exist.
    showError('form', 'Incorrect email or password.');
    document.getElementById('password').value = '';
    return;
  }

  if (!setCurrentUser(found)) {
    showError('form', 'Your browser could not save the login. Check that saving site data is allowed.');
    return;
  }
  window.location.href = 'account.html';
});

// register.js: checks the sign-up form and creates an account.

const form = document.getElementById('register-form');

form.addEventListener('submit', function (event) {
  event.preventDefault();   // stop the browser from reloading the page
  clearErrors();

  // Read what the user typed
  const name = document.getElementById('name').value.trim();
  const email = document.getElementById('email').value.trim().toLowerCase();
  const password = document.getElementById('password').value;
  const confirm = document.getElementById('confirm').value;
  const chosenRole = document.querySelector('input[name="role"]:checked');

  // Check every field. Each problem shows a message next to its field.
  if (chosenRole === null) {
    showError('role', 'Choose whether you want to play or publish games.');
  }
  if (name.length < 2) {
    showError('name', 'Display name must be at least 2 characters.');
  }
  if (!email.includes('@') || !email.includes('.') || email.includes(' ')) {
    showError('email', 'Enter a valid email address.');
  }
  if (password.length < 8) {
    showError('password', 'Password must be at least 8 characters.');
  } else if (!/[A-Za-z]/.test(password) || !/[0-9]/.test(password)) {
    // /[A-Za-z]/ and /[0-9]/ are "regular expressions": they test for a letter and for a digit
    showError('password', 'Password must contain at least one letter and one number.');
  }
  if (confirm !== password) {
    showError('confirm', 'The two passwords do not match.');
  }

  // Is the email already used?
  const users = getUsers();
  for (let i = 0; i < users.length; i++) {
    if (users[i].email === email) {
      showError('email', 'An account with this email already exists.');
    }
  }

  // If anything was wrong, stop here and put the cursor on the first problem.
  if (document.querySelector('[aria-invalid="true"]') !== null) {
    focusFirstError();
    return;
  }

  // Everything is fine: save the new account and log the person in.
  // SKELETON ONLY: the password is saved as plain text in the browser. The real version
  // (Node back end) will store a hashed password on the server instead.
  const newUser = { name: name, email: email, password: password, role: chosenRole.value };
  users.push(newUser);

  if (!saveUsers(users) || !setCurrentUser(newUser)) {
    showError('form', 'Your browser could not save the account. Check that saving site data is allowed.');
    return;
  }
  window.location.href = 'account.html';
});

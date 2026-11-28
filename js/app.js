//small helper functions used by every page.

// Saving and loading data in the browser's local storage
// localStorage only stores text, so we turn objects into text with JSON.stringify
// and back into objects with JSON.parse.

function getUsers() {
  try {
    const text = localStorage.getItem('users');
    if (text === null) {
      return [];
    }
    return JSON.parse(text);
  } catch (error) {
    return [];   // if the saved data is broken, start with an empty list instead of crashing
  }
}

function saveUsers(users) {
  try {
    localStorage.setItem('users', JSON.stringify(users));
    return true;
  } catch (error) {
    return false;   // the browser refused to save (private mode, storage full, ...)
  }
}

// The "current user" is the person who is logged in. We never store their password here.
function getCurrentUser() {
  try {
    const text = localStorage.getItem('currentUser');
    if (text === null) {
      return null;
    }
    return JSON.parse(text);
  } catch (error) {
    return null;
  }
}

function setCurrentUser(user) {
  const safeCopy = { name: user.name, email: user.email, role: user.role };
  try {
    localStorage.setItem('currentUser', JSON.stringify(safeCopy));
    return true;
  } catch (error) {
    return false;
  }
}

function logout() {
  localStorage.removeItem('currentUser');
  window.location.href = 'index.html';
}

// Two demo accounts so the site can be tried right away
function createDemoUsers() {
  if (getUsers().length === 0) {
    saveUsers([
      { name: 'Alex', email: 'alex@indiemarket.test', password: 'Demo1234', role: 'player' },
      { name: 'Moss', email: 'moss@indiemarket.test', password: 'Demo1234', role: 'developer' }
    ]);
  }
}

// Building page elements
// Makes an element such as <p class="price">text</p>.
// textContent and not innerHTML is used so text is always shown as plain text, never run as HTML.
function makeElement(tag, text, className) {
  const element = document.createElement(tag);
  if (text) {
    element.textContent = text;
  }
  if (className) {
    element.className = className;
  }
  return element;
}

// Form errors
// Each input has a matching <p class="error" id="NAME-error"> under it in the HTML.
function showError(fieldId, message) {
  document.getElementById(fieldId + '-error').textContent = message;
  const field = document.getElementById(fieldId);
  if (field) {
    field.setAttribute('aria-invalid', 'true');   // tells screen readers the field is wrong
  }
}

//Wipe all old message before a new check
function clearErrors() {
  const messages = document.querySelectorAll('.error');
  for (let i = 0; i < messages.length; i++) {
    messages[i].textContent = '';
  }
  const fields = document.querySelectorAll('[aria-invalid]');
  for (let i = 0; i < fields.length; i++) {
    fields[i].removeAttribute('aria-invalid');
  }
}

// Moves the cursor to the first field with a problem.
function focusFirstError() {
  const firstBad = document.querySelector('[aria-invalid="true"]');
  if (firstBad) {
    firstBad.focus();
  }
}

// Header
function showAuthLinks() {
  const box = document.getElementById('auth-links');
  const user = getCurrentUser();
  box.innerHTML = '';

  if (user === null) {
    const loginLink = makeElement('a', 'Log in');
    loginLink.href = 'login.html';
    const registerLink = makeElement('a', 'Get started', 'button');
    registerLink.href = 'register.html';
    box.appendChild(loginLink);
    box.appendChild(registerLink);
  } else {
    const logoutButton = makeElement('button', 'Log out', 'outline');
    logoutButton.type = 'button';
    logoutButton.addEventListener('click', logout);
    box.appendChild(makeElement('strong', user.name));
    box.appendChild(logoutButton);
  }
}

// Run on every page
createDemoUsers();
showAuthLinks();

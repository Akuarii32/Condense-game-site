// protect.js: keeps visitors out of pages they are not allowed to see.
// Each protected page says which accounts may enter in its <body data-role="..."> tag:
//   data-role="any"        -> any logged-in user
//   data-role="developer"  -> developers only
//
// SKELETON ONLY: this check runs in the browser, so a determined person could get around it.
// The real protection will be done by the Node server in a later stage.

const user = getCurrentUser();
const requiredRole = document.body.getAttribute('data-role');

if (user === null) {
  // AUTHENTICATION: not logged in -> go to the login page
  window.location.href = 'login.html';
} else if (requiredRole !== 'any' && user.role !== requiredRole) {
  // AUTHORIZATION: logged in, but the wrong type of account
  const main = document.getElementById('main');
  main.innerHTML = '';
  main.appendChild(makeElement('h1', 'Access denied'));
  main.appendChild(makeElement('p', 'This page is only for ' + requiredRole + ' accounts, and you are logged in as a ' + user.role + '.'));
  const back = makeElement('a', 'Back to the home page', 'button');
  back.href = 'index.html';
  main.appendChild(back);
} else {
  // Allowed in: fill in the user's details wherever the page has a spot for them.
  const nameSpot = document.getElementById('user-name');
  if (nameSpot) {
    nameSpot.textContent = user.name;
  }
  const emailSpot = document.getElementById('user-email');
  if (emailSpot) {
    emailSpot.textContent = user.email;
  }
  const roleSpot = document.getElementById('user-role');
  if (roleSpot) {
    roleSpot.textContent = user.role;
  }
}

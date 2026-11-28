//the landing page. Shows the games and lets the visitor filter them.

const grid = document.getElementById('game-grid');
const searchBox = document.getElementById('search');
const message = document.getElementById('result-message');
const genreBox = document.getElementById('genre-buttons');

let selectedGenre = 'All';   // which genre button is active

// Builds one game card (an <article>) from a game object.
function makeCard(game) {
  const card = makeElement('article', '', 'card');

  const cover = makeElement('div', '', 'cover ' + game.cover);
  cover.setAttribute('aria-hidden', 'true');   // decorative picture
  card.appendChild(cover);

  card.appendChild(makeElement('h3', game.title));
  card.appendChild(makeElement('p', game.developer));

  let priceText = '$' + game.price.toFixed(2);
  if (game.price === 0) {
    priceText = 'Free';
  }
  card.appendChild(makeElement('p', priceText, 'price'));

  const tagLine = makeElement('p');
  for (let i = 0; i < game.tags.length; i++) {
    tagLine.appendChild(makeElement('span', game.tags[i], 'tag'));
  }
  card.appendChild(tagLine);

  // <details> opens and closes by itself: no JavaScript needed
  const details = makeElement('details');
  details.appendChild(makeElement('summary', 'About this game'));
  details.appendChild(makeElement('p', game.description));
  card.appendChild(details);

  return card;
}

// Redraws the list using the current search text and genre. (dynamic DOM feature)
function showGames() {
  const searchText = searchBox.value.trim().toLowerCase();
  let shown = 0;

  grid.innerHTML = '';   // remove the old cards

  for (let i = 0; i < games.length; i++) {
    const game = games[i];
    const genreMatches = (selectedGenre === 'All') || game.tags.includes(selectedGenre);
    const textMatches = game.title.toLowerCase().includes(searchText) ||
                        game.developer.toLowerCase().includes(searchText);

    if (genreMatches && textMatches) {
      grid.appendChild(makeCard(game));
      shown = shown + 1;
    }
  }

  // Friendly message instead of an empty page
  if (shown === 0) {
    message.textContent = 'No games match your search. Try a different genre or word.';
  } else if (shown === 1) {
    message.textContent = '1 game shown';
  } else {
    message.textContent = shown + ' games shown';
  }
}

// Marks the chosen genre button as pressed and updates the list.
function chooseGenre(genre) {
  selectedGenre = genre;
  const buttons = genreBox.querySelectorAll('button');
  for (let i = 0; i < buttons.length; i++) {
    if (buttons[i].textContent === genre) {
      buttons[i].setAttribute('aria-pressed', 'true');
    } else {
      buttons[i].setAttribute('aria-pressed', 'false');
    }
  }
  showGames();
}

// Create one button per genre.
for (let i = 0; i < genres.length; i++) {
  const button = makeElement('button', genres[i], 'chip');
  button.type = 'button';
  button.setAttribute('aria-pressed', 'false');
  button.addEventListener('click', function () {
    chooseGenre(genres[i]);
  });
  genreBox.appendChild(button);
}

// Update the list every time the visitor types in the search box.
searchBox.addEventListener('input', showGames);

// The "Buy Now" button: logged-out visitors are sent to log in first.
document.getElementById('buy-button').addEventListener('click', function () {
  if (getCurrentUser() === null) {
    window.location.href = 'login.html';
  } else {
    alert('Buying games will be built in a later stage.');
  }
});

chooseGenre('All');   // show all games when the page opens

// home.js: the game list on the home page.
// It asks the server for the games (/api/games), draws a card for each one,
// and filters them while the visitor types or clicks a genre.

const grid = document.getElementById('game-grid');
const message = document.getElementById('result-message');
const searchBox = document.getElementById('search');
const genreBox = document.getElementById('genre-buttons');
const describeForm = document.getElementById('describe-form');
const describeBox = document.getElementById('describe');

let allGames = [];        // every game from the server
let activeGenres = [];    // genres being shown; an empty list means "All"

// ---------- Building the cards ----------
// textContent (not innerHTML) is used so text is always shown as plain text.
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

function formatPrice(cents) {
  if (cents === 0) {
    return 'Free';
  }
  return '$' + (cents / 100).toFixed(2);
}

function makeCard(game) {
  const card = makeElement('article', '', 'card');

  const cover = makeElement('div', '', 'cover ' + game.cover);
  cover.setAttribute('aria-hidden', 'true');
  card.appendChild(cover);

  const title = makeElement('h3');
  const link = makeElement('a', game.title);
  link.href = '/game/' + game.id;
  title.appendChild(link);
  card.appendChild(title);

  card.appendChild(makeElement('p', game.developer));

  let priceLine = formatPrice(game.price_cents);
  if (game.rating !== null) {
    priceLine = priceLine + '  ·  ★ ' + game.rating;
  }
  if (game.in_stock === false) {
    priceLine = priceLine + '  ·  Sold out';
  }
  card.appendChild(makeElement('p', priceLine, 'price'));

  const tagLine = makeElement('p');
  for (let i = 0; i < game.genres.length; i++) {
    tagLine.appendChild(makeElement('span', game.genres[i], 'tag'));
  }
  card.appendChild(tagLine);
  return card;
}

// ---------- Filtering ----------
function matchesGenre(game) {
  if (activeGenres.length === 0) {
    return true;
  }
  for (let i = 0; i < activeGenres.length; i++) {
    if (game.genres.includes(activeGenres[i])) {
      return true;
    }
  }
  return false;
}

function showGames() {
  const searchText = searchBox.value.trim().toLowerCase();
  let shown = 0;

  grid.innerHTML = '';   // remove the old cards

  for (let i = 0; i < allGames.length; i++) {
    const game = allGames[i];
    const textMatches = game.title.toLowerCase().includes(searchText) ||
                        game.developer.toLowerCase().includes(searchText);
    if (matchesGenre(game) && textMatches) {
      grid.appendChild(makeCard(game));
      shown = shown + 1;
    }
  }

  if (allGames.length === 0) {
    message.textContent = 'There are no games yet.';
  } else if (shown === 0) {
    message.textContent = 'No games match your search. Try a different genre or word.';
  } else if (shown === 1) {
    message.textContent = '1 game shown';
  } else {
    message.textContent = shown + ' games shown';
  }
}

// Marks the buttons that match activeGenres as pressed.
function updateButtons() {
  const buttons = genreBox.querySelectorAll('button');
  for (let i = 0; i < buttons.length; i++) {
    const genre = buttons[i].getAttribute('data-genre');
    let pressed = false;
    if (genre === 'All') {
      pressed = (activeGenres.length === 0);
    } else {
      pressed = activeGenres.includes(genre);
    }
    buttons[i].setAttribute('aria-pressed', String(pressed));
  }
}

// ---------- Events ----------
const genreButtons = genreBox.querySelectorAll('button');
for (let i = 0; i < genreButtons.length; i++) {
  genreButtons[i].addEventListener('click', function () {
    const genre = genreButtons[i].getAttribute('data-genre');
    if (genre === 'All') {
      activeGenres = [];
    } else {
      activeGenres = [genre];
    }
    updateButtons();
    showGames();
  });
}

searchBox.addEventListener('input', showGames);

// "Describe what you want": the server turns the sentence into genres.
describeForm.addEventListener('submit', function (event) {
  event.preventDefault();
  const sentence = describeBox.value.trim();
  if (sentence === '') {
    message.textContent = 'Type a few words about what you feel like playing.';
    return;
  }
  fetch('/api/suggest?q=' + encodeURIComponent(sentence))
    .then(function (response) {
      if (!response.ok) {
        throw new Error('Server answered ' + response.status);
      }
      return response.json();
    })
    .then(function (data) {
      if (data.genres.length === 0) {
        message.textContent = 'We could not match that to a genre. Try words like cozy, calm, puzzle or pixel.';
        return;
      }
      activeGenres = data.genres;
      updateButtons();
      showGames();
      message.textContent = 'Showing ' + data.genres.join(', ') + ' games. ' + message.textContent;
    })
    .catch(function () {
      message.textContent = 'Sorry, the suggestion could not be loaded. Please try again.';
    });
});

// ---------- Start: load the games from the server ----------
fetch('/api/games')
  .then(function (response) {
    if (!response.ok) {
      throw new Error('Server answered ' + response.status);
    }
    return response.json();
  })
  .then(function (data) {
    allGames = data.games;
    showGames();
  })
  .catch(function () {
    message.textContent = 'Sorry, the games could not be loaded. Please refresh the page.';
  });

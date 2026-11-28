// the games shown on the landing page.
// Each game is an object. All the games live in one array called "games".

const games = [
  { title: 'Forest Cottage', developer: 'Moss & Lantern Studio', price: 14.99, tags: ['Cozy', 'Adventure'], cover: 'cover-1',
    description: 'A cozy woodland life-sim. Forage, craft, and make friends.' },
  { title: 'Star Gazing', developer: 'Nightowl Games', price: 9.99, tags: ['Chill', 'Adventure'], cover: 'cover-2',
    description: 'Climb a quiet hill, point your telescope, and listen to the night.' },
  { title: 'Tea & Tides', developer: 'Pixel Hearth', price: 7.5, tags: ['Cozy', 'Chill', 'Puzzle'], cover: 'cover-3',
    description: 'Run a seaside tea shop where every order is a tiny puzzle.' },
  { title: 'Fox Quest', developer: 'Daniele Rossi', price: 12, tags: ['RPG', 'Pixel Art', 'Adventure'], cover: 'cover-4',
    description: 'A fox, a lost lantern, and a pixel-art world full of secrets.' },
  { title: 'Timsider', developer: 'Nightowl Games', price: 5.99, tags: ['Chill', 'Adventure'], cover: 'cover-5',
    description: 'Wander a sleepy forest and find out what the stump is hiding.' },
  { title: 'Foll Green', developer: 'Pixel Hearth', price: 11.99, tags: ['Cozy', 'Pixel Art'], cover: 'cover-5',
    description: 'A mushroom hopper with a big heart and bigger jumps.' },
  { title: 'Lantern Maze', developer: 'Moss & Lantern Studio', price: 0, tags: ['Puzzle', 'Chill'], cover: 'cover-2',
    description: 'A free little puzzle game about carrying light through the dark.' },
  { title: 'Paper Skies', developer: 'Daniele Rossi', price: 6.99, tags: ['Pixel Art', 'Chill'], cover: 'cover-6',
    description: 'Fold, glide and drift through a city made of paper.' }
];

// The genre buttons above the game list ("All" shows every game).
const genres = ['All', 'Cozy', 'RPG', 'Pixel Art', 'Adventure', 'Chill', 'Puzzle'];

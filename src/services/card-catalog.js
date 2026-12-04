import { CARDS_PER_PACK, YEARS } from '../config.js';

const METADATA_URL = new URL('../../assets/cards_metadata.json', import.meta.url);
const CARD_IMAGES_URL = new URL('../../assets/cards/', import.meta.url);

export function getCardImageUrl(filename) {
  return new URL(filename, CARD_IMAGES_URL).href;
}

export function validateCatalog(data) {
  if (!Array.isArray(data)) {
    throw new Error('Invalid card catalog');
  }

  const cardsByYear = new Map(YEARS.map(year => [year, []]));
  for (const card of data) {
    if (
      !card ||
      !cardsByYear.has(card.year) ||
      typeof card.filename !== 'string' ||
      !/^[^/\\]+\.png$/.test(card.filename) ||
      typeof card.title !== 'string' ||
      typeof card.rarety !== 'string' ||
      typeof card.id !== 'string'
    ) {
      throw new Error('Invalid card metadata');
    }
    cardsByYear.get(card.year).push(card);
  }

  if (YEARS.some(year => cardsByYear.get(year).length !== CARDS_PER_PACK)) {
    throw new Error('Incomplete card collection');
  }

  return cardsByYear;
}

export function createCardCatalog(fetchData = fetch) {
  let catalog;

  async function load() {
    if (!catalog) {
      const response = await fetchData(METADATA_URL);
      if (!response.ok) throw new Error('Card metadata unavailable');
      catalog = validateCatalog(await response.json());
    }
  }

  function getCardsForYear(year) {
    if (!catalog) throw new Error('Load the catalog before selecting cards');
    const cards = catalog.get(year);
    if (!cards) throw new Error(`Unknown year: ${year}`);
    return [...cards];
  }

  return { load, getCardsForYear };
}

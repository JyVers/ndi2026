export const FIRST_YEAR = 2006;
export const YEAR_COUNT = 40;
export const CARDS_PER_PACK = 5;

export const YEARS = Array.from(
  { length: YEAR_COUNT },
  (_, index) => FIRST_YEAR + index,
);

import type { Part } from './model'

type Card = Pick<Part,'id'|'image'|'cardWidth'>

export function cardImage(item: Card) {
  return item.cardWidth ? 'data/' + item.id + '/card.webp' : item.image
}

export function fallbackImage(img: HTMLImageElement, item: Card) {
  if (!item.cardWidth || !img.currentSrc.endsWith('/' + cardImage(item))) return
  img.removeAttribute('srcset')
  img.src = item.image
}

// Square renders fit the shorter side of each grid image box. Match the
// two, three, four and five column layouts, including the desktop sidebar.
export const cardSizes = '(max-width:640px) calc(33vw - 14px), (max-width:960px) 20vw, ' +
  '(max-width:1120px) calc(20vw - 62px), (max-width:1649px) calc(14vw - 46px), 190px'

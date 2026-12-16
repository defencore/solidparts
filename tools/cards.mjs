import { cardLabels, robotSupply } from '../src/model.ts'

// Browsing only needs the default route, displayed labels and sort keys.
// The featured carousel also reads the first configuration's dimensions.
export function cardCatalog({groups, featured, items}) {
  const slides = new Set(featured)
  return {
    cards: true,
    groups, featured,
    items: items.map(part => {
      const {id, group, name, image, cardWidth, standard, description, source, variants} = part
      const first = variants[0]
      return {
        id, group, name, image, cardWidth, standard, description, source,
        card: {sizes:variants.length, labels:cardLabels(part), supply:robotSupply(part)},
        variants: [{
          id:first.id,
          ...(slides.has(id) && {options:first.options, specs:first.specs, seat:first.seat})
        }]
      }
    })
  }
}

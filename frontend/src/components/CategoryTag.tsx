/** Marks an upgrade as built drainage and power works, or a nature-based measure. */
export default function CategoryTag({ category }: { category: 'grey' | 'nature_based' }) {
  return <span className={`category-tag ${category}`}>{category === 'grey' ? 'Grey' : 'Nature-based'}</span>
}

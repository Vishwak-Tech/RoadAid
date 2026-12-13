
function Card({ children, className = '' }) {
  return (
    <section
      className={`rounded-xl border border-border bg-surface p-5 shadow-sm ${className}`}
    >
      {children}
    </section>
  )
}

export default Card

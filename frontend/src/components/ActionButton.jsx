export function ActionButton({ secondary = false, className = '', ...props }) {
  const classes = ['action-button', secondary && 'secondary', className]
    .filter(Boolean)
    .join(' ')

  return <button type="button" className={classes} {...props} />
}

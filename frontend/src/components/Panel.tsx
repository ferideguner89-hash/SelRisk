import type { ReactNode } from 'react'

// Adapted from TailAdmin's ComponentCard. See LICENSE-TailAdmin.md.
export function Panel({ title, description, action, children }: {
  title: string
  description?: string
  action?: ReactNode
  children: ReactNode
}) {
  return (
    <section className="panel min-w-0">
      <header className="flex flex-wrap items-start justify-between gap-3 px-5 py-4 sm:px-6">
        <div><h2>{title}</h2>{description && <p className="muted mt-1 text-sm">{description}</p>}</div>
        {action}
      </header>
      <div className="panel-body px-5 py-4 sm:px-6">{children}</div>
    </section>
  )
}

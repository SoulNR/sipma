import React from 'react'

export function Card({ className = '', children }) {
  return (
    <div
      className={`rounded-xl border border-zinc-200 bg-white text-zinc-950 shadow-xs ${className}`}
    >
      {children}
    </div>
  )
}

export function CardHeader({ className = '', children }) {
  return <div className={`flex flex-col space-y-1 p-5 pb-3 ${className}`}>{children}</div>
}

export function CardTitle({ className = '', children }) {
  return (
    <h3 className={`text-base font-semibold tracking-tight text-zinc-950 ${className}`}>
      {children}
    </h3>
  )
}

export function CardDescription({ className = '', children }) {
  return <p className={`text-sm text-zinc-500 ${className}`}>{children}</p>
}

export function CardContent({ className = '', children }) {
  return <div className={`p-5 pt-0 ${className}`}>{children}</div>
}

export function CardFooter({ className = '', children }) {
  return (
    <div className={`flex items-center border-t border-zinc-100 bg-zinc-50/70 px-5 py-3 text-xs text-zinc-500 rounded-b-xl ${className}`}>
      {children}
    </div>
  )
}

export function Badge({ variant = 'default', className = '', children }) {
  const styles = {
    default: 'bg-zinc-900 text-zinc-50 border-transparent',
    secondary: 'bg-zinc-100 text-zinc-900 border-transparent',
    outline: 'bg-white text-zinc-800 border-zinc-200',
    success: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    warning: 'bg-amber-50 text-amber-700 border-amber-200',
    destructive: 'bg-red-50 text-red-700 border-red-200',
  }
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium whitespace-nowrap ${styles[variant] || styles.default} ${className}`}
    >
      {children}
    </span>
  )
}

export function Button({
  variant = 'default',
  size = 'default',
  className = '',
  children,
  ...props
}) {
  const variants = {
    default: 'bg-zinc-900 text-zinc-50 hover:bg-zinc-800 border-zinc-900',
    outline: 'bg-white text-zinc-900 hover:bg-zinc-100 border-zinc-200',
    secondary: 'bg-zinc-100 text-zinc-900 hover:bg-zinc-200 border-transparent',
    ghost: 'bg-transparent text-zinc-700 hover:bg-zinc-100 hover:text-zinc-950 border-transparent',
    destructive: 'bg-red-600 text-white hover:bg-red-700 border-red-600',
  }
  const sizes = {
    default: 'h-10 px-4 py-2 text-sm',
    sm: 'h-8 px-3 text-xs',
  }
  return (
    <button
      className={`inline-flex items-center justify-center gap-2 rounded-lg border font-medium transition-colors cursor-pointer disabled:opacity-50 disabled:pointer-events-none ${variants[variant]} ${sizes[size]} ${className}`}
      {...props}
    >
      {children}
    </button>
  )
}

export function Input({ className = '', ...props }) {
  return (
    <input
      className={`flex h-10 w-full rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-950 placeholder:text-zinc-400 focus:outline-none focus:ring-2 focus:ring-zinc-900/15 focus:border-zinc-400 ${className}`}
      {...props}
    />
  )
}

export function Select({ className = '', children, ...props }) {
  return (
    <select
      className={`flex h-10 w-full rounded-lg border border-zinc-200 bg-white px-3 py-2 text-sm text-zinc-950 focus:outline-none focus:ring-2 focus:ring-zinc-900/15 focus:border-zinc-400 ${className}`}
      {...props}
    >
      {children}
    </select>
  )
}

export function Label({ className = '', children }) {
  return (
    <label className={`block text-sm font-medium text-zinc-800 mb-1.5 ${className}`}>
      {children}
    </label>
  )
}

export function KpiCard({ label, pill, value, footer, icon: Icon }) {
  return (
    <div className="flex flex-col justify-between rounded-xl border border-zinc-200 bg-gradient-to-b from-white to-zinc-50/70 p-4 shadow-xs">
      <div className="flex items-start justify-between gap-2">
        <span className="text-xs font-medium text-zinc-500 leading-snug">{label}</span>
        {pill && (
          <span className="inline-flex items-center gap-1 rounded-full border border-zinc-200 bg-white px-2 py-0.5 text-[11px] font-medium text-zinc-800 shrink-0">
            {Icon && <Icon className="h-3 w-3 text-zinc-500" />}
            {pill}
          </span>
        )}
      </div>
      <div className="my-2.5 text-2xl font-bold tracking-tight text-zinc-950 tabular-nums">
        {value}
      </div>
      <div className="text-xs text-zinc-500">{footer}</div>
    </div>
  )
}

export function ProgressBar({ label, value, highlight = false }) {
  const safeVal = Math.min(100, Math.max(0, Number(value) || 0))
  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-sm">
        <span className="font-medium text-zinc-800">{label}</span>
        <span className="font-semibold text-zinc-950 tabular-nums">{safeVal.toFixed(1)}%</span>
      </div>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-zinc-100">
        <div
          className={`h-full rounded-full transition-all duration-300 ${highlight ? 'bg-zinc-900' : 'bg-zinc-500'}`}
          style={{ width: `${safeVal}%` }}
        />
      </div>
    </div>
  )
}

export function TabsList({ tabs, active, onChange }) {
  return (
    <div className="inline-flex flex-wrap items-center gap-1 rounded-lg bg-zinc-100 p-1">
      {tabs.map((tab) => {
        const isActive = active === tab.id
        return (
          <button
            key={tab.id}
            type="button"
            onClick={() => onChange(tab.id)}
            className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs sm:text-sm font-medium transition-all cursor-pointer ${
              isActive
                ? 'bg-white text-zinc-950 shadow-xs'
                : 'text-zinc-600 hover:text-zinc-950'
            }`}
          >
            {tab.icon && <tab.icon className="h-3.5 w-3.5" />}
            {tab.label}
          </button>
        )
      })}
    </div>
  )
}

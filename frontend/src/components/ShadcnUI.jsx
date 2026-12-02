import React from 'react'
import { Moon, Sun } from 'lucide-react'
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

export function ThemeToggle({ theme, onToggle, className = '' }) {
  const isDark = theme === 'dark'
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-label={isDark ? 'Ganti ke mode terang' : 'Ganti ke mode gelap'}
      title={isDark ? 'Mode Terang' : 'Mode Gelap'}
      className={`inline-flex h-8 w-8 items-center justify-center rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 text-zinc-700 dark:text-zinc-200 hover:bg-zinc-100 dark:hover:bg-zinc-800 transition-colors cursor-pointer ${className}`}
    >
      {isDark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
    </button>
  )
}

export function Card({ className = '', children }) {
  return (
    <div
      className={`rounded-2xl border border-zinc-200/80 dark:border-zinc-800/80 bg-white dark:bg-zinc-900/70 text-zinc-950 dark:text-zinc-50 shadow-xs transition-colors ${className}`}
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
    <h3 className={`text-base font-semibold tracking-tight text-zinc-950 dark:text-zinc-50 ${className}`}>
      {children}
    </h3>
  )
}

export function CardDescription({ className = '', children }) {
  return <p className={`text-sm text-zinc-500 dark:text-zinc-400 ${className}`}>{children}</p>
}

export function CardContent({ className = '', children }) {
  return <div className={`p-5 pt-0 ${className}`}>{children}</div>
}

export function CardFooter({ className = '', children }) {
  return (
    <div className={`flex items-center border-t border-zinc-100 dark:border-zinc-800 bg-zinc-50/70 dark:bg-zinc-900/50 px-5 py-3 text-xs text-zinc-500 dark:text-zinc-400 rounded-b-xl ${className}`}>
      {children}
    </div>
  )
}

export function Badge({ variant = 'default', className = '', children }) {
  const styles = {
    default: 'bg-zinc-900 text-zinc-50 dark:bg-zinc-100 dark:text-zinc-950 border-transparent',
    secondary: 'bg-zinc-100 text-zinc-900 dark:bg-zinc-800 dark:text-zinc-100 border-transparent',
    outline: 'bg-white dark:bg-zinc-900 text-zinc-800 dark:text-zinc-200 border-zinc-200 dark:border-zinc-800',
    success: 'bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800/70',
    warning: 'bg-amber-50 dark:bg-amber-950/60 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800/70',
    destructive: 'bg-red-50 dark:bg-red-950/60 text-red-700 dark:text-red-300 border-red-200 dark:border-red-800/70',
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
    default: 'bg-zinc-900 text-zinc-50 hover:bg-zinc-800 border-zinc-900 dark:bg-zinc-50 dark:text-zinc-950 dark:hover:bg-zinc-200 dark:border-zinc-50',
    outline: 'bg-white dark:bg-zinc-900 text-zinc-900 dark:text-zinc-100 hover:bg-zinc-100 dark:hover:bg-zinc-800 border-zinc-200 dark:border-zinc-800',
    secondary: 'bg-zinc-100 dark:bg-zinc-800 text-zinc-900 dark:text-zinc-100 hover:bg-zinc-200 dark:hover:bg-zinc-700 border-transparent',
    ghost: 'bg-transparent text-zinc-700 dark:text-zinc-300 hover:bg-zinc-100 dark:hover:bg-zinc-800 hover:text-zinc-950 dark:hover:text-zinc-50 border-transparent',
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
      className={`flex h-10 w-full rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-950 px-3 py-2 text-sm text-zinc-950 dark:text-zinc-50 placeholder:text-zinc-400 dark:placeholder:text-zinc-500 focus:outline-none focus:ring-2 focus:ring-zinc-900/15 dark:focus:ring-zinc-100/20 focus:border-zinc-400 dark:focus:border-zinc-600 ${className}`}
      {...props}
    />
  )
}

export function Select({ className = '', children, ...props }) {
  return (
    <select
      className={`flex h-10 w-full rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-950 px-3 py-2 text-sm text-zinc-950 dark:text-zinc-50 focus:outline-none focus:ring-2 focus:ring-zinc-900/15 dark:focus:ring-zinc-100/20 focus:border-zinc-400 dark:focus:border-zinc-600 ${className}`}
      {...props}
    >
      {children}
    </select>
  )
}

export function Label({ className = '', children }) {
  return (
    <label className={`block text-sm font-medium text-zinc-800 dark:text-zinc-200 mb-1.5 ${className}`}>
      {children}
    </label>
  )
}

export function KpiCard({ label, pill, value, footer, icon: Icon }) {
  return (
    <div className="flex flex-col justify-between rounded-2xl border border-zinc-200/80 dark:border-zinc-800/80 bg-gradient-to-b from-white to-zinc-50/70 dark:from-zinc-900/90 dark:to-zinc-950 p-5 shadow-xs transition-colors">
      <div className="flex items-start justify-between gap-2">
        <span className="text-xs font-medium text-zinc-500 dark:text-zinc-400 leading-snug">{label}</span>
        {pill && (
          <span className="inline-flex items-center gap-1 rounded-full border border-zinc-200/80 dark:border-zinc-800 bg-white dark:bg-zinc-900 px-2.5 py-0.5 text-[11px] font-medium text-zinc-800 dark:text-zinc-200 shrink-0">
            {Icon && <Icon className="h-3 w-3 text-zinc-500 dark:text-zinc-400" />}
            {pill}
          </span>
        )}
      </div>
      <div className="my-2.5 text-2xl sm:text-3xl font-bold tracking-tight text-zinc-950 dark:text-zinc-50 tabular-nums">
        {value}
      </div>
      <div className="text-xs text-zinc-500 dark:text-zinc-400">{footer}</div>
    </div>
  )
}

export function ProgressBar({ label, value, highlight = false }) {
  const safeVal = Math.min(100, Math.max(0, Number(value) || 0))
  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-sm">
        <span className="font-medium text-zinc-800 dark:text-zinc-200">{label}</span>
        <span className="font-semibold text-zinc-950 dark:text-zinc-50 tabular-nums">{safeVal.toFixed(1)}%</span>
      </div>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-zinc-100 dark:bg-zinc-800">
        <div
          className={`h-full rounded-full transition-all duration-300 ${highlight ? 'bg-zinc-900 dark:bg-zinc-100' : 'bg-zinc-500 dark:bg-zinc-500'}`}
          style={{ width: `${safeVal}%` }}
        />
      </div>
    </div>
  )
}

export function TabsList({ tabs, active, onChange }) {
  return (
    <div className="flex w-full sm:w-auto sm:inline-flex items-center gap-1 overflow-x-auto flex-nowrap rounded-xl bg-zinc-100 dark:bg-zinc-900 border border-transparent dark:border-zinc-800 p-1">
      {tabs.map((tab) => {
        const isActive = active === tab.id
        return (
          <button
            key={tab.id}
            type="button"
            onClick={() => onChange(tab.id)}
            className={`inline-flex shrink-0 items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs sm:text-sm font-medium whitespace-nowrap transition-all cursor-pointer ${
              isActive
                ? 'bg-white dark:bg-zinc-800 text-zinc-950 dark:text-zinc-50 shadow-xs'
                : 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-950 dark:hover:text-zinc-100'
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

export function OutcomeChart({ outcomes = [], theme = 'light' }) {
  const isDark = theme === 'dark'
  const baseline = { Dropout: 32.1, Enrolled: 17.9, Graduate: 49.9 }
  const data = outcomes.map((o) => ({
    name: o.label,
    Prediksi: Number(Number(o.pct || 0).toFixed(1)),
    'Rata-rata UCI': baseline[o.key] ?? 33.3,
  }))
  const strokeMain = isDark ? '#fafafa' : '#18181b'
  const strokeRef = isDark ? '#71717a' : '#a1a1aa'

  return (
    <div className="h-48 w-full rounded-2xl border border-zinc-200/80 dark:border-zinc-800/80 bg-zinc-50/50 dark:bg-zinc-950/60 p-3">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 8, right: 12, left: -16, bottom: 0 }}>
          <defs>
            <linearGradient id="sipmaGradMain" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={strokeMain} stopOpacity={0.32} />
              <stop offset="95%" stopColor={strokeMain} stopOpacity={0.02} />
            </linearGradient>
            <linearGradient id="sipmaGradRef" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={strokeRef} stopOpacity={0.22} />
              <stop offset="95%" stopColor={strokeRef} stopOpacity={0.01} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke={isDark ? '#27272a' : '#e4e4e7'} />
          <XAxis
            dataKey="name"
            tick={{ fill: isDark ? '#a1a1aa' : '#71717a', fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fill: isDark ? '#a1a1aa' : '#71717a', fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: isDark ? '#09090b' : '#ffffff',
              borderColor: isDark ? '#27272a' : '#e4e4e7',
              borderRadius: '10px',
              fontSize: '12px',
              color: isDark ? '#fafafa' : '#09090b',
            }}
            formatter={(val, name) => [`${val}%`, name]}
          />
          <Area
            type="monotone"
            dataKey="Rata-rata UCI"
            stroke={strokeRef}
            strokeWidth={1.5}
            fill="url(#sipmaGradRef)"
          />
          <Area
            type="monotone"
            dataKey="Prediksi"
            stroke={strokeMain}
            strokeWidth={2.5}
            fill="url(#sipmaGradMain)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}

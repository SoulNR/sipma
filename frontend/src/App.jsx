import React, { useEffect, useState } from 'react'
import {
  BarChart3,
  Info,
  LayoutDashboard,
  LogOut,
  Menu,
  PanelLeft,
  PlusCircle,
  ShieldCheck,
  X,
} from 'lucide-react'
import { Badge, ThemeToggle } from './components/ShadcnUI'
import LoginPage from './pages/LoginPage'
import MulaiPage from './pages/MulaiPage'
import CekRisikoPage from './pages/CekRisikoPage'
import PerbandinganPage from './pages/PerbandinganPage'
import TentangPage from './pages/TentangPage'

const NAV_ITEMS = [
  { id: 'mulai', label: 'Mulai Di Sini', group: 'Menu Utama', icon: LayoutDashboard },
  { id: 'risiko', label: 'Cek Risiko', group: 'Menu Utama', icon: ShieldCheck },
  { id: 'model', label: 'Perbandingan Model', group: 'Analisis & Info', icon: BarChart3 },
  { id: 'tentang', label: 'Tentang dan Batasan', group: 'Analisis & Info', icon: Info },
]

const PAGE_TITLES = {
  mulai: {
    title: 'Prediksi Risiko Putus Kuliah',
    desc: 'Simulasi manual, upload & rapikan Excel/PDF, serta ekspor hasil prediksi.',
  },
  risiko: {
    title: 'Simulasi Profil Lengkap',
    desc: 'Uji skenario mahasiswa menggunakan 10 fitur utama hingga 20 fitur lanjutan Semester 1.',
  },
  model: {
    title: 'Perbandingan Model & Evaluasi',
    desc: 'Hasil Cross-Validation, uji kebocoran Semester 2, Confusion Matrix, dan EDA.',
  },
  tentang: {
    title: 'Tentang Dataset & Batasan',
    desc: 'Asal data terverifikasi UCI #697, etika penggunaan, dan batasan model.',
  },
}

export default function App() {
  const [session, setSession] = useState(() => {
    try {
      const raw = sessionStorage.getItem('sipma_session')
      return raw ? JSON.parse(raw) : null
    } catch {
      return null
    }
  })
  const [theme, setTheme] = useState(() => {
    try {
      return localStorage.getItem('sipma_theme') || 'light'
    } catch {
      return 'light'
    }
  })
  const [activePage, setActivePage] = useState('mulai')
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [meta, setMeta] = useState(null)
  const [metricsData, setMetricsData] = useState(null)

  useEffect(() => {
    const isDark = theme === 'dark'
    document.documentElement.classList.toggle('dark', isDark)
    const metaTheme = document.querySelector('meta[name="theme-color"]')
    if (metaTheme) metaTheme.setAttribute('content', isDark ? '#09090b' : '#ffffff')
    try {
      localStorage.setItem('sipma_theme', theme)
    } catch {}
  }, [theme])

  function toggleTheme() {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'))
  }

  const authUser = session?.username || ''
  const authRole = session?.role || 'tamu'
  const authDisplay = session?.displayName || authUser

  useEffect(() => {
    if (!authUser) return
    fetch('/api/meta')
      .then((r) => r.json())
      .then(setMeta)
      .catch(() => {})
    fetch('/api/metrics')
      .then((r) => r.json())
      .then(setMetricsData)
      .catch(() => {})
  }, [authUser])

  function handleLoginSuccess(sessObj) {
    sessionStorage.setItem('sipma_session', JSON.stringify(sessObj))
    setSession(sessObj)
    setActivePage('mulai')
  }

  function handleLogout() {
    sessionStorage.removeItem('sipma_session')
    setSession(null)
    setMobileMenuOpen(false)
  }

  if (!authUser) {
    return <LoginPage onLoginSuccess={handleLoginSuccess} theme={theme} onToggleTheme={toggleTheme} />
  }

  const pageMeta = PAGE_TITLES[activePage] || PAGE_TITLES.mulai
  const userInitial = authUser[0]?.toUpperCase() || 'U'

  function SidebarBody({ onNavigate }) {
    const groups = ['Menu Utama', 'Analisis & Info']
    return (
      <div className="flex h-full flex-col justify-between bg-zinc-50 dark:bg-zinc-950 p-4 transition-colors">
        <div className="space-y-5">
          <div className="flex items-center gap-2.5 px-1">
            <img
              src="/sipma_logo.png"
              alt="Logo SIPMA"
              className="h-8 w-8 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white object-cover shrink-0"
            />
            <div className="min-w-0">
              <p className="text-sm font-bold tracking-tight text-zinc-950 dark:text-zinc-50 leading-tight">
                SIPMA
              </p>
              <p className="text-[11px] text-zinc-500 dark:text-zinc-400 truncate">
                Prediksi Mahasiswa & Akademik
              </p>
            </div>
          </div>

          <div className="border-t border-zinc-200 dark:border-zinc-800 pt-4 space-y-5">
            <button
              type="button"
              onClick={() => {
                setActivePage('mulai')
                onNavigate?.()
              }}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-zinc-900 dark:bg-zinc-100 px-3 py-2 text-xs font-semibold text-white dark:text-zinc-950 hover:bg-zinc-800 dark:hover:bg-zinc-200 transition-colors cursor-pointer shadow-xs"
            >
              <PlusCircle className="h-3.5 w-3.5" />
              <span>Simulasi Baru</span>
            </button>
            {groups.map((grp) => (
              <div key={grp} className="space-y-1">
                <p className="px-2 pb-1 text-[11px] font-semibold uppercase tracking-wider text-zinc-500 dark:text-zinc-400">
                  {grp}
                </p>
                {NAV_ITEMS.filter((it) => it.group === grp).map((it) => {
                  const Icon = it.icon
                  const isActive = activePage === it.id
                  return (
                    <button
                      key={it.id}
                      type="button"
                      onClick={() => {
                        setActivePage(it.id)
                        onNavigate?.()
                      }}
                      className={`flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm font-medium transition-colors cursor-pointer ${
                        isActive
                          ? 'bg-zinc-900 text-zinc-50 dark:bg-zinc-100 dark:text-zinc-950'
                          : 'text-zinc-700 dark:text-zinc-300 hover:bg-zinc-200/70 dark:hover:bg-zinc-800/80 hover:text-zinc-950 dark:hover:text-zinc-50'
                      }`}
                    >
                      <Icon className="h-4 w-4 shrink-0 stroke-[1.75]" />
                      <span className="truncate">{it.label}</span>
                    </button>
                  )
                })}
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-2.5 border-t border-zinc-200 dark:border-zinc-800 pt-3">
          <div className="flex items-center gap-2.5 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 px-2.5 py-2">
            <span className="inline-flex h-7 w-7 items-center justify-center rounded-full bg-zinc-900 dark:bg-zinc-100 text-xs font-semibold text-white dark:text-zinc-950 shrink-0">
              {userInitial}
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-[10px] text-zinc-500 dark:text-zinc-400 leading-none mb-0.5">
                {authRole === 'tim' ? 'Akun Tim' : 'Mode Demo'}
              </p>
              <p className="text-xs font-semibold text-zinc-950 dark:text-zinc-50 truncate">{authDisplay}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm font-medium text-zinc-700 dark:text-zinc-300 hover:bg-zinc-200/70 dark:hover:bg-zinc-800/80 hover:text-zinc-950 dark:hover:text-zinc-50 transition-colors cursor-pointer"
          >
            <LogOut className="h-4 w-4 shrink-0" />
            <span>Keluar (Logout)</span>
          </button>
          <p className="px-1 text-[11px] leading-snug text-zinc-500 dark:text-zinc-400">
            Alat simulasi tugas kuliah Machine Learning. Bukan sistem resmi kampus.
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen w-full bg-white dark:bg-zinc-950 text-zinc-950 dark:text-zinc-50 transition-colors">
      {/* Desktop Fixed Sidebar */}
      {sidebarOpen && (
        <aside className="hidden md:block fixed inset-y-0 left-0 z-40 w-64 border-r border-zinc-200/80 dark:border-zinc-800/80 bg-zinc-50 dark:bg-zinc-950">
          <SidebarBody />
        </aside>
      )}

      {/* Mobile Drawer Sidebar */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div
            className="fixed inset-0 bg-black/50 backdrop-blur-xs"
            onClick={() => setMobileMenuOpen(false)}
          />
          <aside className="relative z-10 w-72 max-w-[82vw] h-full border-r border-zinc-200 dark:border-zinc-800 bg-zinc-50 dark:bg-zinc-950 shadow-xl">
            <button
              type="button"
              onClick={() => setMobileMenuOpen(false)}
              className="absolute right-3 top-3.5 rounded-md p-1 text-zinc-500 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-800 cursor-pointer"
              aria-label="Tutup menu"
            >
              <X className="h-5 w-5" />
            </button>
            <SidebarBody onNavigate={() => setMobileMenuOpen(false)} />
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className={`min-h-screen flex flex-col transition-all ${sidebarOpen ? 'md:pl-64' : ''}`}>
        <header className="sticky top-0 z-30 border-b border-zinc-200/80 dark:border-zinc-800/80 bg-white/95 dark:bg-zinc-950/90 backdrop-blur px-4 sm:px-6 lg:px-8 pt-[max(0.75rem,env(safe-area-inset-top))] pb-3">
          <div className="mx-auto max-w-7xl flex items-start sm:items-center justify-between gap-3">
            <div className="flex items-start sm:items-center gap-2.5 min-w-0 flex-1">
              <button
                type="button"
                onClick={() => setSidebarOpen((v) => !v)}
                className="hidden md:inline-flex shrink-0 h-8 w-8 items-center justify-center rounded-lg text-zinc-600 dark:text-zinc-300 hover:bg-zinc-100 dark:hover:bg-zinc-800 transition-colors cursor-pointer"
                aria-label="Toggle sidebar"
              >
                <PanelLeft className="h-4 w-4 stroke-[1.75]" />
              </button>
              <button
                type="button"
                onClick={() => setMobileMenuOpen(true)}
                className="inline-flex md:hidden shrink-0 mt-0.5 sm:mt-0 h-8 w-8 items-center justify-center rounded-lg text-zinc-800 dark:text-zinc-200 hover:bg-zinc-100 dark:hover:bg-zinc-800 cursor-pointer"
                aria-label="Buka menu"
              >
                <Menu className="h-4 w-4 stroke-[1.75]" />
              </button>
              <div className="min-w-0">
                <h1 className="text-base sm:text-xl font-bold tracking-tight text-zinc-950 dark:text-zinc-50 leading-snug">
                  {pageMeta.title}
                </h1>
                <p className="text-xs sm:text-sm text-zinc-500 dark:text-zinc-400 leading-snug mt-0.5">
                  {pageMeta.desc}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-2 shrink-0">
              <div className="hidden sm:flex items-center gap-1.5">
                <Badge variant="default">SIPMA</Badge>
                <Badge variant="secondary">UCI #697</Badge>
                <Badge variant="outline">Semester 1</Badge>
              </div>
              <ThemeToggle theme={theme} onToggle={toggleTheme} />
            </div>
          </div>
        </header>

        <main className="flex-1 px-4 sm:px-6 lg:px-8 py-6 pb-[max(1.5rem,env(safe-area-inset-bottom))]">
          <div className="mx-auto max-w-7xl">
            {activePage === 'mulai' && <MulaiPage username={authUser} role={authRole} meta={meta} theme={theme} />}
            {activePage === 'risiko' && <CekRisikoPage username={authUser} meta={meta} theme={theme} />}
            {activePage === 'model' && <PerbandinganPage metricsData={metricsData} theme={theme} />}
            {activePage === 'tentang' && <TentangPage />}
          </div>
        </main>
      </div>
    </div>
  )
}

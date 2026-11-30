import React, { useEffect, useState } from 'react'
import {
  BarChart3,
  Info,
  LayoutDashboard,
  LogOut,
  Menu,
  ShieldCheck,
  X,
} from 'lucide-react'
import { Badge } from './components/ShadcnUI'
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
  const [activePage, setActivePage] = useState('mulai')
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [meta, setMeta] = useState(null)
  const [metricsData, setMetricsData] = useState(null)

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
    return <LoginPage onLoginSuccess={handleLoginSuccess} />
  }

  const pageMeta = PAGE_TITLES[activePage] || PAGE_TITLES.mulai
  const userInitial = authUser[0]?.toUpperCase() || 'U'

  function SidebarBody({ onNavigate }) {
    const groups = ['Menu Utama', 'Analisis & Info']
    return (
      <div className="flex h-full flex-col justify-between bg-zinc-50 p-4">
        <div className="space-y-5">
          <div className="flex items-center gap-2.5 px-1">
            <img
              src="/sipma_logo.png"
              alt="Logo SIPMA"
              className="h-8 w-8 rounded-lg border border-zinc-200 bg-white object-cover shrink-0"
            />
            <div className="min-w-0">
              <p className="text-sm font-bold tracking-tight text-zinc-950 leading-tight">
                SIPMA
              </p>
              <p className="text-[11px] text-zinc-500 truncate">
                Prediksi Mahasiswa & Akademik
              </p>
            </div>
          </div>

          <div className="border-t border-zinc-200 pt-4 space-y-5">
            {groups.map((grp) => (
              <div key={grp} className="space-y-1">
                <p className="px-2 pb-1 text-[11px] font-semibold uppercase tracking-wider text-zinc-500">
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
                          ? 'bg-zinc-900 text-zinc-50'
                          : 'text-zinc-700 hover:bg-zinc-200/70 hover:text-zinc-950'
                      }`}
                    >
                      <Icon className="h-4 w-4 shrink-0" />
                      <span className="truncate">{it.label}</span>
                    </button>
                  )
                })}
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-2.5 border-t border-zinc-200 pt-3">
          <div className="flex items-center gap-2.5 rounded-lg border border-zinc-200 bg-white px-2.5 py-2">
            <span className="inline-flex h-7 w-7 items-center justify-center rounded-full bg-zinc-900 text-xs font-semibold text-white shrink-0">
              {userInitial}
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-[10px] text-zinc-500 leading-none mb-0.5">
                {authRole === 'tim' ? 'Akun Tim' : 'Mode Demo'}
              </p>
              <p className="text-xs font-semibold text-zinc-950 truncate">{authDisplay}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm font-medium text-zinc-700 hover:bg-zinc-200/70 hover:text-zinc-950 transition-colors cursor-pointer"
          >
            <LogOut className="h-4 w-4 shrink-0" />
            <span>Keluar (Logout)</span>
          </button>
          <p className="px-1 text-[11px] leading-snug text-zinc-500">
            Alat simulasi tugas kuliah Machine Learning. Bukan sistem resmi kampus.
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen w-full bg-white flex">
      {/* Desktop Sidebar */}
      <aside className="hidden md:block w-64 shrink-0 border-r border-zinc-200 bg-zinc-50 sticky top-0 h-screen">
        <SidebarBody />
      </aside>

      {/* Mobile Drawer Sidebar */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div
            className="fixed inset-0 bg-black/40"
            onClick={() => setMobileMenuOpen(false)}
          />
          <aside className="relative z-10 w-72 max-w-[82vw] h-full border-r border-zinc-200 bg-zinc-50 shadow-xl">
            <button
              type="button"
              onClick={() => setMobileMenuOpen(false)}
              className="absolute right-3 top-3.5 rounded-md p-1 text-zinc-500 hover:bg-zinc-200 cursor-pointer"
              aria-label="Tutup menu"
            >
              <X className="h-5 w-5" />
            </button>
            <SidebarBody onNavigate={() => setMobileMenuOpen(false)} />
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="sticky top-0 z-30 border-b border-zinc-200 bg-white/95 backdrop-blur px-4 sm:px-6 lg:px-8 py-3">
          <div className="mx-auto max-w-7xl flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-start sm:items-center gap-3 min-w-0">
              <button
                type="button"
                onClick={() => setMobileMenuOpen(true)}
                className="inline-flex md:hidden shrink-0 mt-0.5 sm:mt-0 items-center justify-center rounded-lg border border-zinc-200 bg-white p-2 text-zinc-800 hover:bg-zinc-100 cursor-pointer"
                aria-label="Buka menu"
              >
                <Menu className="h-4 w-4" />
              </button>
              <div className="min-w-0">
                <h1 className="text-base sm:text-xl font-bold tracking-tight text-zinc-950 leading-snug">
                  {pageMeta.title}
                </h1>
                <p className="text-xs sm:text-sm text-zinc-500 leading-snug mt-0.5">
                  {pageMeta.desc}
                </p>
              </div>
            </div>
            <div className="hidden sm:flex items-center gap-1.5">
              <Badge variant="default">SIPMA</Badge>
              <Badge variant="secondary">UCI #697</Badge>
              <Badge variant="outline">Semester 1</Badge>
            </div>
          </div>
        </header>

        <main className="flex-1 px-4 sm:px-6 lg:px-8 py-6">
          <div className="mx-auto max-w-7xl">
            {activePage === 'mulai' && <MulaiPage username={authUser} role={authRole} meta={meta} />}
            {activePage === 'risiko' && <CekRisikoPage username={authUser} meta={meta} />}
            {activePage === 'model' && <PerbandinganPage metricsData={metricsData} />}
            {activePage === 'tentang' && <TentangPage />}
          </div>
        </main>
      </div>
    </div>
  )
}

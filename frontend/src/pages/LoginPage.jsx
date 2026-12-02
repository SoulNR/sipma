import React, { useState } from 'react'
import { Eye, EyeOff, LogIn, Sparkles, AlertCircle, ShieldCheck, FileSpreadsheet, FileText, SlidersHorizontal, TrendingUp } from 'lucide-react'
import {
  Badge,
  Button,
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
  Input,
  Label,
  ThemeToggle,
} from '../components/ShadcnUI'

export default function LoginPage({ onLoginSuccess, theme, onToggleTheme }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPw, setShowPw] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function submitLogin(demo = false) {
    setError('')
    setLoading(true)
    try {
      const res = await fetch('/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password, demo }),
      })
      const data = await res.json()
      if (!res.ok) {
        setError(data.detail || 'Username atau password salah.')
      } else {
        onLoginSuccess({
          username: data.username,
          role: data.role || 'tamu',
          displayName: data.display_name || data.username,
        })
      }
    } catch {
      setError('Gagal terhubung ke server backend.')
    } finally {
      setLoading(false)
    }
  }

  function handleSubmit(e) {
    e.preventDefault()
    submitLogin(false)
  }

  return (
    <div className="min-h-screen w-full bg-zinc-50 dark:bg-zinc-950 text-zinc-950 dark:text-zinc-50 flex flex-col transition-colors">
      <header className="w-full border-b border-zinc-200/80 dark:border-zinc-800/80 bg-white/80 dark:bg-zinc-950/80 backdrop-blur px-4 sm:px-8 pt-[max(0.75rem,env(safe-area-inset-top))] pb-3">
        <div className="mx-auto max-w-5xl flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <img
              src="/sipma_logo.png"
              alt="Logo SIPMA"
              className="h-8 w-8 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white object-cover"
            />
            <span className="text-sm font-bold tracking-tight">SIPMA</span>
            <Badge variant="outline" className="hidden sm:inline-flex">UCI #697</Badge>
          </div>
          <div className="flex items-center gap-2">
            <Badge variant="secondary" className="hidden sm:inline-flex">Kelompok 1 • S7C</Badge>
            <ThemeToggle theme={theme} onToggle={onToggleTheme} />
          </div>
        </div>
      </header>

      <main className="flex-1 flex flex-col items-center justify-center px-4 py-8 sm:py-12">
        <div className="w-full max-w-[920px] space-y-8">
          <div className="text-center space-y-3 max-w-2xl mx-auto">
            <Badge variant="outline" className="gap-1.5 px-3 py-1">
              <ShieldCheck className="h-3.5 w-3.5" />
              Sistem Peringatan Dini Akademik
            </Badge>
            <h1 className="font-editorial text-4xl sm:text-5xl font-normal tracking-tight text-zinc-950 dark:text-zinc-50 leading-[1.08]">
              Deteksi Risiko Putus Kuliah,{' '}
              <span className="italic text-zinc-600 dark:text-zinc-300 whitespace-nowrap">Sejak Semester 1.</span>
            </h1>
            <p className="text-sm sm:text-base text-zinc-500 dark:text-zinc-400">
              Lebih awal mengenali pola akademik, lebih tepat membantu mahasiswa.
            </p>
            <div className="flex flex-wrap items-center justify-center gap-2 pt-1">
              {[
                { icon: SlidersHorizontal, label: 'Simulasi Manual' },
                { icon: FileSpreadsheet, label: 'Upload Excel / PDF' },
                { icon: TrendingUp, label: 'Analisis Faktor' },
                { icon: FileText, label: 'Laporan Resmi' },
              ].map((item) => (
                <span
                  key={item.label}
                  className="inline-flex items-center gap-1.5 rounded-full border border-zinc-200/80 dark:border-zinc-800 bg-white dark:bg-zinc-900 px-3 py-1 text-xs font-medium text-zinc-700 dark:text-zinc-300 shadow-2xs"
                >
                  <item.icon className="h-3 w-3 text-zinc-500 dark:text-zinc-400" />
                  {item.label}
                </span>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-stretch">
            <Card className="flex flex-col justify-between">
              <div>
                <CardHeader>
                  <CardTitle className="text-lg">Masuk ke Portal</CardTitle>
                  <CardDescription>
                    Gunakan akun tim atau masuk cepat untuk demo publik.
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                      <Label>Username</Label>
                      <Input
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        placeholder="Contoh: mahasiswa"
                        autoComplete="username"
                      />
                    </div>
                    <div>
                      <Label>Password</Label>
                      <div className="relative">
                        <Input
                          type={showPw ? 'text' : 'password'}
                          value={password}
                          onChange={(e) => setPassword(e.target.value)}
                          placeholder="Masukkan password"
                          autoComplete="current-password"
                          className="pr-10"
                        />
                        <button
                          type="button"
                          onClick={() => setShowPw(!showPw)}
                          className="absolute right-2.5 top-1/2 -translate-y-1/2 text-zinc-400 hover:text-zinc-700 dark:hover:text-zinc-200 cursor-pointer"
                          aria-label="Toggle password"
                        >
                          {showPw ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                        </button>
                      </div>
                    </div>

                    {error && (
                      <div className="flex items-center gap-2 rounded-lg border border-red-200 dark:border-red-900/70 bg-red-50 dark:bg-red-950/50 px-3 py-2 text-xs text-red-700 dark:text-red-300">
                        <AlertCircle className="h-4 w-4 shrink-0" />
                        <span>{error}</span>
                      </div>
                    )}

                    <Button type="submit" disabled={loading} className="w-full">
                      <LogIn className="h-4 w-4" />
                      Masuk
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      disabled={loading}
                      onClick={() => submitLogin(true)}
                      className="w-full"
                    >
                      <Sparkles className="h-4 w-4" />
                      Masuk Cepat (Mode Demo)
                    </Button>
                  </form>
                </CardContent>
              </div>
              <CardFooter>
                Akses tim mendukung unduh database SQLite & Excel penuh.
              </CardFooter>
            </Card>

            <Card className="flex flex-col justify-between">
              <div>
                <CardHeader>
                  <CardTitle className="text-lg">Tentang Portal SIPMA</CardTitle>
                  <CardDescription>
                    Sistem Informasi Prediksi Mahasiswa dan Akademik
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4 text-sm text-zinc-700 dark:text-zinc-300 leading-relaxed">
                  <p>
                    Memprediksi peluang status akademik (<em>Lulus</em>, <em>Masih Kuliah</em>, atau{' '}
                    <em>Putus Kuliah</em>) menggunakan pipeline <strong>Logistic Regression</strong>{' '}
                    berbasis data awal Semester 1 tanpa kebocoran Semester 2.
                  </p>
                  <div className="grid grid-cols-3 gap-2.5 pt-1">
                    <div className="rounded-lg border border-zinc-200 dark:border-zinc-800 bg-zinc-50 dark:bg-zinc-950 p-3">
                      <p className="text-[11px] text-zinc-500 dark:text-zinc-400">Dataset</p>
                      <p className="text-base font-bold tabular-nums mt-0.5">4.424</p>
                    </div>
                    <div className="rounded-lg border border-zinc-200 dark:border-zinc-800 bg-zinc-50 dark:bg-zinc-950 p-3">
                      <p className="text-[11px] text-zinc-500 dark:text-zinc-400">ROC-AUC</p>
                      <p className="text-base font-bold tabular-nums mt-0.5">0.9004</p>
                    </div>
                    <div className="rounded-lg border border-zinc-200 dark:border-zinc-800 bg-zinc-50 dark:bg-zinc-950 p-3">
                      <p className="text-[11px] text-zinc-500 dark:text-zinc-400">Recall</p>
                      <p className="text-base font-bold tabular-nums mt-0.5">73.6%</p>
                    </div>
                  </div>
                  <p className="text-zinc-500 dark:text-zinc-400 text-xs leading-relaxed">
                    Untuk pengujian publik atau presentasi, klik{' '}
                    <strong className="text-zinc-800 dark:text-zinc-200">Masuk Cepat (Mode Demo)</strong>{' '}
                    tanpa perlu mengisi password.
                  </p>
                </CardContent>
              </div>
              <CardFooter>
                Dataset publik UCI #697 (bukan sistem akademik resmi kampus).
              </CardFooter>
            </Card>
          </div>
        </div>
      </main>
    </div>
  )
}

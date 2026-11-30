import React, { useState } from 'react'
import { Eye, EyeOff, LogIn, Sparkles, AlertCircle } from 'lucide-react'
import {
  Button,
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
  Input,
  Label,
} from '../components/ShadcnUI'

export default function LoginPage({ onLoginSuccess }) {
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
    <div className="min-h-screen w-full bg-white flex items-center justify-center px-4 py-8">
      <div className="w-full max-w-[860px] grid grid-cols-1 md:grid-cols-2 gap-6 items-start">
        <Card>
          <CardHeader>
            <div className="flex items-center gap-3 mb-1">
              <img
                src="/sipma_logo.png"
                alt="Logo SIPMA"
                className="h-9 w-9 rounded-lg border border-zinc-200 bg-zinc-50 object-cover"
              />
              <div>
                <h1 className="text-xl font-bold tracking-tight text-zinc-950 leading-tight">
                  SIPMA
                </h1>
                <p className="text-xs text-zinc-500">
                  Sistem Informasi Prediksi Mahasiswa dan Akademik
                </p>
              </div>
            </div>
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
                    className="absolute right-2.5 top-1/2 -translate-y-1/2 text-zinc-400 hover:text-zinc-700 cursor-pointer"
                    aria-label="Toggle password"
                  >
                    {showPw ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
              </div>

              {error && (
                <div className="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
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
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Tentang Portal SIPMA</CardTitle>
            <CardDescription>
              Sistem Informasi Prediksi Mahasiswa dan Akademik
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-sm text-zinc-700 leading-relaxed">
            <p>
              Aplikasi ini memprediksi peluang status akademik mahasiswa (<em>Lulus</em>,{' '}
              <em>Masih Kuliah</em>, atau <em>Putus Kuliah</em>) menggunakan model{' '}
              <strong>Logistic Regression</strong> pada data awal Semester 1.
            </p>
            <p className="text-zinc-500 text-xs leading-relaxed">
              Untuk pengujian publik atau presentasi, silakan klik{' '}
              <strong>Masuk Cepat (Mode Demo)</strong> tanpa perlu mengisi password.
              Anggota tim dapat masuk menggunakan akun masing-masing untuk mengakses dan mengunduh database lengkap.
            </p>
          </CardContent>
          <CardFooter>
            Dataset publik UCI #697 (bukan sistem akademik resmi kampus).
          </CardFooter>
        </Card>
      </div>
    </div>
  )
}

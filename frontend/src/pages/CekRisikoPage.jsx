import React, { useEffect, useState } from 'react'
import { ChevronDown, ChevronUp, ShieldCheck } from 'lucide-react'
import {
  Badge,
  Button,
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
  Input,
  Label,
  OutcomeChart,
  ProgressBar,
  Select,
} from '../components/ShadcnUI'

export default function CekRisikoPage({ username, meta, theme = 'light' }) {
  const [form, setForm] = useState({})
  const [showAdvanced, setShowAdvanced] = useState(false)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (meta?.defaults) {
      setForm({ ...meta.defaults })
    }
  }, [meta])

  function setVal(key, val) {
    setForm((prev) => ({ ...prev, [key]: val }))
  }

  function applyPreset(type) {
    const base = { ...(meta?.defaults || {}) }
    if (type === 'low') {
      base['Curricular units 1st sem (enrolled)'] = 6
      base['Curricular units 1st sem (approved)'] = 6
      base['Curricular units 1st sem (grade)'] = 15.2
      base['Tuition fees up to date'] = 1
      base['Scholarship holder'] = 1
      base['Debtor'] = 0
      base['Age at enrollment'] = 19
    } else if (type === 'mid') {
      base['Curricular units 1st sem (enrolled)'] = 6
      base['Curricular units 1st sem (approved)'] = 3
      base['Curricular units 1st sem (grade)'] = 11.4
      base['Tuition fees up to date'] = 1
      base['Scholarship holder'] = 0
      base['Debtor'] = 0
      base['Age at enrollment'] = 21
    } else {
      base['Curricular units 1st sem (enrolled)'] = 6
      base['Curricular units 1st sem (approved)'] = 1
      base['Curricular units 1st sem (grade)'] = 7.5
      base['Tuition fees up to date'] = 0
      base['Scholarship holder'] = 0
      base['Debtor'] = 1
      base['Age at enrollment'] = 24
    }
    setForm(base)
  }

  async function handlePredict(e) {
    e.preventDefault()
    setLoading(true)
    try {
      const res = await fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          inputs: form,
          username,
          student_label: 'Cek Risiko Lengkap',
          save_history: true,
        }),
      })
      const data = await res.json()
      if (res.ok) setResult(data)
    } finally {
      setLoading(false)
    }
  }

  const opts = meta?.options || {}

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-2">
        <Button type="button" size="sm" variant="outline" onClick={() => applyPreset('low')}>
          Profil Risiko Rendah
        </Button>
        <Button type="button" size="sm" variant="outline" onClick={() => applyPreset('mid')}>
          Profil Risiko Sedang
        </Button>
        <Button type="button" size="sm" variant="outline" onClick={() => applyPreset('high')}>
          Profil Risiko Tinggi
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle>Input Simulasi Lengkap (Semester 1)</CardTitle>
            <CardDescription>
              10 fitur utama dengan nilai bawaan otomatis dan 20 fitur lanjutan opsional.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handlePredict} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <Label>Mata Kuliah Diambil (Sem 1)</Label>
                  <Input
                    type="number"
                    min="0"
                    max="26"
                    value={form['Curricular units 1st sem (enrolled)'] ?? 6}
                    onChange={(e) => setVal('Curricular units 1st sem (enrolled)', Number(e.target.value))}
                  />
                </div>
                <div>
                  <Label>Mata Kuliah Lulus (Sem 1)</Label>
                  <Input
                    type="number"
                    min="0"
                    max="26"
                    value={form['Curricular units 1st sem (approved)'] ?? 5}
                    onChange={(e) => setVal('Curricular units 1st sem (approved)', Number(e.target.value))}
                  />
                </div>
                <div>
                  <Label>Nilai Rata-rata Sem 1 (0–20)</Label>
                  <Input
                    type="number"
                    step="any"
                    min="0"
                    max="20"
                    value={form['Curricular units 1st sem (grade)'] ?? 12.3}
                    onChange={(e) => setVal('Curricular units 1st sem (grade)', Number(e.target.value))}
                  />
                </div>
                <div>
                  <Label>Usia Masuk Kuliah</Label>
                  <Input
                    type="number"
                    min="17"
                    max="70"
                    value={form['Age at enrollment'] ?? 18}
                    onChange={(e) => setVal('Age at enrollment', Number(e.target.value))}
                  />
                </div>
                <div>
                  <Label>Pembayaran Kuliah Lancar</Label>
                  <Select
                    value={form['Tuition fees up to date'] ?? 1}
                    onChange={(e) => setVal('Tuition fees up to date', Number(e.target.value))}
                  >
                    <option value={1}>Ya (Lancar)</option>
                    <option value={0}>Tidak (Menunggak)</option>
                  </Select>
                </div>
                <div>
                  <Label>Penerima Beasiswa</Label>
                  <Select
                    value={form['Scholarship holder'] ?? 0}
                    onChange={(e) => setVal('Scholarship holder', Number(e.target.value))}
                  >
                    <option value={0}>Tidak</option>
                    <option value={1}>Ya</option>
                  </Select>
                </div>
                <div>
                  <Label>Memiliki Tunggakan (Debtor)</Label>
                  <Select
                    value={form['Debtor'] ?? 0}
                    onChange={(e) => setVal('Debtor', Number(e.target.value))}
                  >
                    <option value={0}>Tidak</option>
                    <option value={1}>Ya</option>
                  </Select>
                </div>
                <div>
                  <Label>Nilai Ujian Masuk (0–200)</Label>
                  <Input
                    type="number"
                    step="any"
                    min="95"
                    max="190"
                    value={form['Admission grade'] ?? 126}
                    onChange={(e) => setVal('Admission grade', Number(e.target.value))}
                  />
                </div>
                <div>
                  <Label>Program Studi</Label>
                  <Select
                    value={form['Course'] ?? 9500}
                    onChange={(e) => setVal('Course', Number(e.target.value))}
                  >
                    {(opts.course || []).map((o) => (
                      <option key={o.value} value={o.value}>{o.label}</option>
                    ))}
                  </Select>
                </div>
                <div>
                  <Label>Waktu Kuliah</Label>
                  <Select
                    value={form['Daytime/evening attendance'] ?? 1}
                    onChange={(e) => setVal('Daytime/evening attendance', Number(e.target.value))}
                  >
                    {(opts.attendance || []).map((o) => (
                      <option key={o.value} value={o.value}>{o.label}</option>
                    ))}
                  </Select>
                </div>
              </div>

              <button
                type="button"
                onClick={() => setShowAdvanced(!showAdvanced)}
                className="inline-flex items-center gap-1.5 text-xs font-medium text-zinc-600 hover:text-zinc-950 cursor-pointer"
              >
                {showAdvanced ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                {showAdvanced ? 'Sembunyikan 20 Fitur Lanjutan' : 'Tampilkan Fitur Lanjutan (Demografi & Ekonomi)'}
              </button>

              {showAdvanced && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-zinc-50/70 dark:bg-zinc-950 p-4">
                  <div>
                    <Label>Jenis Kelamin</Label>
                    <Select
                      value={form['Gender'] ?? 0}
                      onChange={(e) => setVal('Gender', Number(e.target.value))}
                    >
                      {(opts.gender || []).map((o) => (
                        <option key={o.value} value={o.value}>{o.label}</option>
                      ))}
                    </Select>
                  </div>
                  <div>
                    <Label>Status Pernikahan</Label>
                    <Select
                      value={form['Marital status'] ?? 1}
                      onChange={(e) => setVal('Marital status', Number(e.target.value))}
                    >
                      {(opts.marital_status || []).map((o) => (
                        <option key={o.value} value={o.value}>{o.label}</option>
                      ))}
                    </Select>
                  </div>
                  <div>
                    <Label>Evaluasi/Ujian Sem 1</Label>
                    <Input
                      type="number"
                      min="0"
                      max="45"
                      value={form['Curricular units 1st sem (evaluations)'] ?? 8}
                      onChange={(e) => setVal('Curricular units 1st sem (evaluations)', Number(e.target.value))}
                    />
                  </div>
                  <div>
                    <Label>Nilai Kualifikasi Sebelumnya (0–200)</Label>
                    <Input
                      type="number"
                      step="any"
                      min="95"
                      max="190"
                      value={form['Previous qualification (grade)'] ?? 133}
                      onChange={(e) => setVal('Previous qualification (grade)', Number(e.target.value))}
                    />
                  </div>
                </div>
              )}

              <Button type="submit" disabled={loading} className="w-full">
                <ShieldCheck className="h-4 w-4" />
                {loading ? 'Menghitung Risiko...' : 'Hitung Prediksi Lengkap'}
              </Button>
            </form>
          </CardContent>
        </Card>

        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle>Hasil Simulasi Risiko</CardTitle>
            <CardDescription>Klasifikasi status & 5 faktor paling berpengaruh</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {!result ? (
              <div className="rounded-lg border border-dashed border-zinc-300 dark:border-zinc-700 bg-zinc-50/70 dark:bg-zinc-900/50 p-6 text-center text-xs text-zinc-500 dark:text-zinc-400">
                Pilih preset atau ubah profil di sebelah kiri lalu tekan <strong>Hitung Prediksi Lengkap</strong>.
              </div>
            ) : (
              <>
                <div className="rounded-xl border border-zinc-200 dark:border-zinc-800 bg-zinc-50/70 dark:bg-zinc-950 p-4 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-zinc-500 dark:text-zinc-400">Kategori Risiko</span>
                    <Badge
                      variant={
                        result.risk.status === 'Aman'
                          ? 'success'
                          : result.risk.status === 'Waspada'
                            ? 'warning'
                            : 'destructive'
                      }
                    >
                      {result.risk.status}
                    </Badge>
                  </div>
                  <p className="text-sm font-medium text-zinc-900 dark:text-zinc-100">{result.risk.summary}</p>
                  <p className="text-xs text-zinc-500 dark:text-zinc-400">{result.risk.action}</p>
                </div>

                <OutcomeChart outcomes={result.outcomes} theme={theme} />

                <div className="space-y-3">
                  {result.outcomes.map((o) => (
                    <ProgressBar
                      key={o.key}
                      label={o.label}
                      value={o.pct}
                      highlight={o.key === 'Dropout'}
                    />
                  ))}
                </div>

                <div>
                  <p className="text-sm font-semibold text-zinc-900 dark:text-zinc-100 mb-2">
                    5 Faktor Paling Berpengaruh
                  </p>
                  <ol className="list-decimal pl-5 space-y-1.5 text-xs sm:text-sm text-zinc-700 dark:text-zinc-300">
                    {result.factors.map((f, idx) => (
                      <li key={idx}>{f}</li>
                    ))}
                  </ol>
                </div>
              </>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

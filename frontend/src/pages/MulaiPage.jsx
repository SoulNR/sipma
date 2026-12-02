import React, { useEffect, useState } from 'react'
import {
  Download,
  FileSpreadsheet,
  FileText,
  GraduationCap,
  History,
  Play,
  SlidersHorizontal,
  Trash2,
  TrendingUp,
  Upload,
  AlertCircle,
} from 'lucide-react'
import {
  Badge,
  Button,
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
  Input,
  KpiCard,
  Label,
  OutcomeChart,
  ProgressBar,
  Select,
  TabsList,
} from '../components/ShadcnUI'

function RiskBadge({ status }) {
  if (status === 'Aman') return <Badge variant="success">Aman</Badge>
  if (status === 'Waspada') return <Badge variant="warning">Waspada</Badge>
  return <Badge variant="destructive">Berisiko</Badge>
}

async function downloadExport(endpoint, rows, filename) {
  const res = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ rows }),
  })
  if (!res.ok) return
  const blob = await res.blob()
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

export default function MulaiPage({ username, role = 'tamu', meta, theme = 'light' }) {
  const [subTab, setSubTab] = useState('manual')

  // Simulasi Manual state
  const [sem1Grade, setSem1Grade] = useState('12.30')
  const [sem2Note, setSem2Note] = useState('12.20')
  const [approved, setApproved] = useState('5')
  const [scholarship, setScholarship] = useState('0')
  const [payment, setPayment] = useState('1')
  const [age, setAge] = useState('18')
  const [manualResult, setManualResult] = useState(null)
  const [manualLoading, setManualLoading] = useState(false)

  // Batch Upload state
  const [batchFile, setBatchFile] = useState(null)
  const [batchData, setBatchData] = useState(null)
  const [batchError, setBatchError] = useState('')
  const [batchLoading, setBatchLoading] = useState(false)

  // SQLite History state
  const [historyItems, setHistoryItems] = useState([])
  const [historyLoading, setHistoryLoading] = useState(false)

  async function loadHistory() {
    setHistoryLoading(true)
    try {
      const res = await fetch(
        `/api/history?username=${encodeURIComponent(username)}&role=${encodeURIComponent(role)}&limit=100`
      )
      const data = await res.json()
      setHistoryItems(data.items || [])
    } catch {
      // ignore
    } finally {
      setHistoryLoading(false)
    }
  }

  useEffect(() => {
    if (subTab === 'history') {
      loadHistory()
    }
  }, [subTab])

  async function handleManualPredict(e) {
    e.preventDefault()
    setManualLoading(true)
    try {
      const defaults = meta?.defaults || {}
      const payload = {
        ...defaults,
        'Curricular units 1st sem (grade)': parseFloat(sem1Grade) || 0,
        'Curricular units 1st sem (approved)': parseInt(approved, 10) || 0,
        'Curricular units 1st sem (enrolled)': Math.max(parseInt(approved, 10) || 0, 6),
        'Scholarship holder': parseInt(scholarship, 10),
        'Tuition fees up to date': parseInt(payment, 10),
        'Age at enrollment': parseInt(age, 10) || 18,
      }
      const res = await fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          inputs: payload,
          username,
          student_label: 'Simulasi Manual',
          save_history: true,
        }),
      })
      const data = await res.json()
      if (res.ok) setManualResult(data)
    } finally {
      setManualLoading(false)
    }
  }

  async function handleBatchUpload(e) {
    e.preventDefault()
    if (!batchFile) {
      setBatchError('Pilih file Excel (.xlsx/.csv) atau PDF terlebih dahulu.')
      return
    }
    setBatchError('')
    setBatchLoading(true)
    try {
      const formData = new FormData()
      formData.append('file', batchFile)
      const res = await fetch(`/api/batch-upload?username=${encodeURIComponent(username)}`, {
        method: 'POST',
        body: formData,
      })
      const data = await res.json()
      if (!res.ok) {
        setBatchError(data.detail || 'Gagal memproses file.')
      } else {
        setBatchData(data)
      }
    } catch {
      setBatchError('Gagal menghubungi server saat memproses file.')
    } finally {
      setBatchLoading(false)
    }
  }

  async function clearHistory() {
    await fetch(`/api/history?role=${encodeURIComponent(role)}`, { method: 'DELETE' })
    setHistoryItems([])
  }

  const payLabel = payment === '1' ? 'Lancar' : 'Menunggak'
  const kpi4Val = manualResult ? manualResult.top_outcome.label : 'Siap Simulasi'
  const kpi4Pill = manualResult ? `${manualResult.top_outcome.pct.toFixed(1)}%` : `Usia ${age || 18}`
  const kpi4Foot = manualResult
    ? `Peluang Putus Kuliah: ${manualResult.probabilities.dropout.toFixed(1)}%`
    : 'Tekan Lihat Hasil Prediksi'

  const tabs = [
    { id: 'manual', label: 'Simulasi Manual', icon: SlidersHorizontal },
    { id: 'batch', label: 'Upload Excel / PDF', icon: Upload },
    { id: 'history', label: 'Riwayat Database', icon: History },
  ]

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          label="Nilai Semester 1"
          pill="Skala 0–20"
          value={`${(parseFloat(sem1Grade) || 0).toFixed(2)} / 20`}
          footer="Rata-rata nilai awal"
          icon={TrendingUp}
        />
        <KpiCard
          label="Pembayaran Kuliah"
          pill="UKT"
          value={payLabel}
          footer="Status administrasi biaya"
        />
        <KpiCard
          label="Mata Kuliah Lulus"
          pill="Sem 1"
          value={`${parseInt(approved, 10) || 0} Matkul`}
          footer="Capaian kelulusan awal"
          icon={GraduationCap}
        />
        <KpiCard
          label="Status Prediksi"
          pill={kpi4Pill}
          value={kpi4Val}
          footer={kpi4Foot}
        />
      </div>

      <TabsList tabs={tabs} active={subTab} onChange={setSubTab} />

      {subTab === 'manual' && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          <Card className="lg:col-span-5">
            <CardHeader>
              <CardTitle>Data Mahasiswa</CardTitle>
              <CardDescription>Isi profil akademik awal (skala nilai UCI 0–20).</CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleManualPredict} className="space-y-4">
                <div>
                  <Label>Nilai Rata-rata Semester 1 (skala 0–20)</Label>
                  <Input
                    type="number"
                    step="any"
                    min="0"
                    max="20"
                    value={sem1Grade}
                    onChange={(e) => setSem1Grade(e.target.value)}
                  />
                </div>
                <div>
                  <Label>Nilai Rata-rata Semester 2 (catatan pembanding)</Label>
                  <Input
                    type="number"
                    step="any"
                    min="0"
                    max="20"
                    value={sem2Note}
                    onChange={(e) => setSem2Note(e.target.value)}
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <Label>Matkul Lulus</Label>
                    <Input
                      type="number"
                      min="0"
                      max="26"
                      value={approved}
                      onChange={(e) => setApproved(e.target.value)}
                    />
                  </div>
                  <div>
                    <Label>Usia Masuk</Label>
                    <Input
                      type="number"
                      min="17"
                      max="70"
                      value={age}
                      onChange={(e) => setAge(e.target.value)}
                    />
                  </div>
                </div>
                <div>
                  <Label>Status Beasiswa</Label>
                  <Select value={scholarship} onChange={(e) => setScholarship(e.target.value)}>
                    <option value="0">Tidak Memiliki Beasiswa</option>
                    <option value="1">Penerima Beasiswa</option>
                  </Select>
                </div>
                <div>
                  <Label>Status Pembayaran Kuliah</Label>
                  <Select value={payment} onChange={(e) => setPayment(e.target.value)}>
                    <option value="1">Lancar</option>
                    <option value="0">Menunggak</option>
                  </Select>
                </div>
                <Button type="submit" disabled={manualLoading} className="w-full">
                  <Play className="h-4 w-4" />
                  {manualLoading ? 'Memproses...' : 'Lihat Hasil Prediksi'}
                </Button>
              </form>
            </CardContent>
          </Card>

          <Card className="lg:col-span-7">
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <CardTitle>Hasil Prediksi</CardTitle>
                  <CardDescription>
                    Distribusi peluang 3 status akademik dan faktor dominan.
                  </CardDescription>
                </div>
                {manualResult && (
                  <div className="flex items-center gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => downloadExport('/api/export/excel', [manualResult], 'hasil_sipma.xlsx')}
                    >
                      <FileSpreadsheet className="h-3.5 w-3.5" />
                      Excel
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => downloadExport('/api/export/pdf', [manualResult], 'laporan_sipma.pdf')}
                    >
                      <FileText className="h-3.5 w-3.5" />
                      PDF
                    </Button>
                  </div>
                )}
              </div>
            </CardHeader>
            <CardContent className="space-y-5">
              {!manualResult ? (
                <div className="rounded-lg border border-dashed border-zinc-300 dark:border-zinc-700 bg-zinc-50/70 dark:bg-zinc-900/50 p-6 text-center space-y-1.5">
                  <p className="text-sm font-semibold text-zinc-900 dark:text-zinc-100">Belum ada data yang diproses</p>
                  <p className="text-xs text-zinc-500 dark:text-zinc-400">
                    Isi Data Mahasiswa di sebelah kiri lalu tekan tombol Lihat Hasil Prediksi.
                  </p>
                </div>
              ) : (
                <>
                  <OutcomeChart outcomes={manualResult.outcomes} theme={theme} />

                  <div className="space-y-3.5">
                    {manualResult.outcomes.map((o) => (
                      <ProgressBar
                        key={o.key}
                        label={o.label}
                        value={o.pct}
                        highlight={o.label === manualResult.top_outcome.label}
                      />
                    ))}
                  </div>

                  <div className="rounded-xl border border-zinc-200 dark:border-zinc-800 bg-zinc-50/70 dark:bg-zinc-950 p-4 flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <p className="text-xs text-zinc-500 dark:text-zinc-400">Status Peluang Tertinggi</p>
                      <p className="text-xl font-bold text-zinc-950 dark:text-zinc-50 tabular-nums">
                        {manualResult.top_outcome.label} — {manualResult.top_outcome.pct.toFixed(1)}%
                      </p>
                    </div>
                    <RiskBadge status={manualResult.risk.status} />
                  </div>

                  <div>
                    <p className="text-sm font-semibold text-zinc-900 dark:text-zinc-100 mb-2">
                      Faktor yang Paling Berpengaruh
                    </p>
                    <ol className="list-decimal pl-5 space-y-1.5 text-sm text-zinc-700 dark:text-zinc-300">
                      {manualResult.factors.slice(0, 3).map((f, idx) => (
                        <li key={idx}>{f}</li>
                      ))}
                    </ol>
                  </div>
                </>
              )}
              <p className="text-xs text-zinc-500 dark:text-zinc-400 leading-relaxed pt-1 border-t border-zinc-100 dark:border-zinc-800">
                Catatan skala: Nilai memakai skala dataset UCI 0–20. Untuk simulasi lengkap 10 faktor utama dan 20 fitur lanjutan, buka menu <strong>Cek Risiko</strong> di sidebar.
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {subTab === 'batch' && (
        <div className="space-y-5">
          <Card>
            <CardHeader>
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <CardTitle>Upload File Excel / CSV / PDF (Auto-Rapikan)</CardTitle>
                  <CardDescription>
                    Unggah data mahasiswa yang masih berantakan atau rapi; sistem otomatis merapikan nama kolom, koma desimal, dan memprediksi seluruh baris.
                  </CardDescription>
                </div>
                <a
                  href="/api/batch-template"
                  className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-200 bg-white px-3 py-1.5 text-xs font-medium text-zinc-800 hover:bg-zinc-100"
                >
                  <Download className="h-3.5 w-3.5" />
                  Unduh Contoh Excel
                </a>
              </div>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleBatchUpload} className="flex flex-col sm:flex-row items-stretch sm:items-end gap-3">
                <div className="flex-1">
                  <Label>Pilih File (.xlsx, .xls, .csv, atau .pdf)</Label>
                  <Input
                    type="file"
                    accept=".xlsx,.xls,.csv,.pdf"
                    onChange={(e) => setBatchFile(e.target.files?.[0] || null)}
                    className="pt-1.5"
                  />
                </div>
                <Button type="submit" disabled={batchLoading} className="shrink-0">
                  <Upload className="h-4 w-4" />
                  {batchLoading ? 'Memproses...' : 'Rapikan & Prediksi'}
                </Button>
              </form>

              {batchError && (
                <div className="mt-3 flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
                  <AlertCircle className="h-4 w-4 shrink-0" />
                  <span>{batchError}</span>
                </div>
              )}
            </CardContent>
          </Card>

          {batchData && (
            <Card>
              <CardHeader>
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <CardTitle>
                      Hasil Batch: {batchData.filename} ({batchData.summary.total} mahasiswa)
                    </CardTitle>
                    <CardDescription>
                      Aman: {batchData.summary.aman} · Waspada: {batchData.summary.waspada} · Berisiko: {batchData.summary.berisiko}
                    </CardDescription>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => downloadExport('/api/export/excel', batchData.rows, 'hasil_batch_sipma.xlsx')}
                    >
                      <FileSpreadsheet className="h-3.5 w-3.5" />
                      Unduh Excel
                    </Button>
                    <Button
                      size="sm"
                      onClick={() => downloadExport('/api/export/pdf', batchData.rows, 'laporan_batch_sipma.pdf')}
                    >
                      <FileText className="h-3.5 w-3.5" />
                      Unduh PDF
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto rounded-lg border border-zinc-200 dark:border-zinc-800">
                  <table className="w-full text-left text-xs sm:text-sm">
                    <thead className="bg-zinc-50 dark:bg-zinc-900 text-zinc-600 dark:text-zinc-400 border-b border-zinc-200 dark:border-zinc-800">
                      <tr>
                        <th className="px-3 py-2.5 font-medium">Mahasiswa</th>
                        <th className="px-3 py-2.5 font-medium tabular-nums">Nilai Sem 1</th>
                        <th className="px-3 py-2.5 font-medium tabular-nums">Lulus</th>
                        <th className="px-3 py-2.5 font-medium">UKT</th>
                        <th className="px-3 py-2.5 font-medium tabular-nums">Putus (%)</th>
                        <th className="px-3 py-2.5 font-medium tabular-nums">Lulus (%)</th>
                        <th className="px-3 py-2.5 font-medium">Risiko</th>
                        <th className="px-3 py-2.5 font-medium">Faktor Dominan</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-100 dark:divide-zinc-800">
                      {batchData.rows.map((r, i) => (
                        <tr key={i} className="hover:bg-zinc-50/70 dark:hover:bg-zinc-900/50">
                          <td className="px-3 py-2.5 font-medium text-zinc-950 dark:text-zinc-50">{r.student_label}</td>
                          <td className="px-3 py-2.5 tabular-nums">{r.cleaned.sem1_grade.toFixed(2)}</td>
                          <td className="px-3 py-2.5 tabular-nums">{r.cleaned.sem1_approved}</td>
                          <td className="px-3 py-2.5">{r.cleaned.tuition_ok === 1 ? 'Lancar' : 'Menunggak'}</td>
                          <td className="px-3 py-2.5 tabular-nums">{r.probabilities.dropout.toFixed(1)}%</td>
                          <td className="px-3 py-2.5 tabular-nums">{r.probabilities.graduate.toFixed(1)}%</td>
                          <td className="px-3 py-2.5"><RiskBadge status={r.risk.status} /></td>
                          <td className="px-3 py-2.5 text-zinc-600 dark:text-zinc-400 max-w-xs truncate">{r.factors[0]}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      )}

      {subTab === 'history' && (
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle>Riwayat &amp; Database Lengkap (SQLite sipma.db)</CardTitle>
                <CardDescription>
                  {role === 'tim'
                    ? 'Akses penuh tim: melihat seluruh riwayat detail lintas penguji serta mengunduh database.'
                    : 'Menampilkan riwayat simulasi Anda sendiri pada sesi ini.'}
                </CardDescription>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <Button size="sm" variant="outline" onClick={loadHistory}>
                  Refresh
                </Button>
                {role === 'tim' && (
                  <>
                    <a
                      href="/api/export/database/excel?role=tim"
                      className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 px-3 py-1.5 text-xs font-medium text-zinc-900 dark:text-zinc-100 hover:bg-zinc-100 dark:hover:bg-zinc-800"
                    >
                      <FileSpreadsheet className="h-3.5 w-3.5" />
                      Unduh DB (.xlsx)
                    </a>
                    <a
                      href="/api/export/database/sqlite?role=tim"
                      className="inline-flex items-center gap-1.5 rounded-lg bg-zinc-900 dark:bg-zinc-100 px-3 py-1.5 text-xs font-medium text-white dark:text-zinc-950 hover:bg-zinc-800 dark:hover:bg-zinc-200"
                    >
                      <Download className="h-3.5 w-3.5" />
                      Unduh SQLite (.db)
                    </a>
                    {historyItems.length > 0 && (
                      <Button size="sm" variant="outline" onClick={clearHistory}>
                        <Trash2 className="h-3.5 w-3.5" />
                        Bersihkan
                      </Button>
                    )}
                  </>
                )}
              </div>
            </div>
          </CardHeader>
          <CardContent>
            {historyLoading ? (
              <p className="text-sm text-zinc-500 py-6 text-center">Memuat riwayat...</p>
            ) : historyItems.length === 0 ? (
              <p className="text-sm text-zinc-500 py-6 text-center">
                Belum ada riwayat prediksi tersimpan.
              </p>
            ) : (
              <div className="overflow-x-auto rounded-lg border border-zinc-200 dark:border-zinc-800">
                <table className="w-full text-left text-xs sm:text-sm">
                  <thead className="bg-zinc-50 dark:bg-zinc-900 text-zinc-600 dark:text-zinc-400 border-b border-zinc-200 dark:border-zinc-800">
                    <tr>
                      <th className="px-3 py-2.5 font-medium">Waktu</th>
                      <th className="px-3 py-2.5 font-medium">Penguji</th>
                      <th className="px-3 py-2.5 font-medium">Mahasiswa</th>
                      <th className="px-3 py-2.5 font-medium">Sumber</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Nilai</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Lulus</th>
                      <th className="px-3 py-2.5 font-medium">UKT</th>
                      <th className="px-3 py-2.5 font-medium">Beasiswa</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Usia</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Putus (%)</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Lulus (%)</th>
                      <th className="px-3 py-2.5 font-medium">Risiko</th>
                      <th className="px-3 py-2.5 font-medium">Faktor Dominan</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-zinc-100 dark:divide-zinc-800">
                    {historyItems.map((h) => (
                      <tr key={h.id} className="hover:bg-zinc-50/70 dark:hover:bg-zinc-900/50">
                        <td className="px-3 py-2.5 text-zinc-500 dark:text-zinc-400 whitespace-nowrap tabular-nums">{h.created_at}</td>
                        <td className="px-3 py-2.5 text-zinc-700 dark:text-zinc-300">{h.username}</td>
                        <td className="px-3 py-2.5 font-medium text-zinc-950 dark:text-zinc-50">{h.student_label}</td>
                        <td className="px-3 py-2.5 text-zinc-600 dark:text-zinc-400">{h.source}</td>
                        <td className="px-3 py-2.5 tabular-nums">{Number(h.sem1_grade).toFixed(2)}</td>
                        <td className="px-3 py-2.5 tabular-nums">{h.sem1_approved}</td>
                        <td className="px-3 py-2.5">{h.tuition_ok === 1 ? 'Lancar' : 'Menunggak'}</td>
                        <td className="px-3 py-2.5">{h.scholarship === 1 ? 'Ya' : 'Tidak'}</td>
                        <td className="px-3 py-2.5 tabular-nums">{h.age ?? 18}</td>
                        <td className="px-3 py-2.5 tabular-nums">{Number(h.p_dropout).toFixed(1)}%</td>
                        <td className="px-3 py-2.5 tabular-nums">{Number(h.p_graduate).toFixed(1)}%</td>
                        <td className="px-3 py-2.5"><RiskBadge status={h.risk_status} /></td>
                        <td className="px-3 py-2.5 text-zinc-600 dark:text-zinc-400 max-w-xs truncate">{h.top_factor}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  )
}

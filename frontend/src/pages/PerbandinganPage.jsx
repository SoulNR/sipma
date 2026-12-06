import React, { useState } from 'react'
import { BarChart3, ShieldCheck, Layers, PieChart } from 'lucide-react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from 'recharts'
import {
  Badge,
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
  KpiCard,
  ProgressBar,
  TabsList,
} from '../components/ShadcnUI'

function ChartTooltip({ active, payload, label, suffix = '' }) {
  if (!active || !payload || !payload.length) return null
  return (
    <div className="rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-950 px-3 py-2 text-xs shadow-md">
      <p className="font-semibold text-zinc-950 dark:text-zinc-50 mb-1">{label}</p>
      {payload.map((entry, idx) => (
        <div key={idx} className="flex items-center justify-between gap-4 text-zinc-600 dark:text-zinc-300">
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full" style={{ backgroundColor: entry.color }} />
            {entry.name}
          </span>
          <span className="font-semibold tabular-nums text-zinc-950 dark:text-zinc-50">
            {entry.value}{suffix}
          </span>
        </div>
      ))}
    </div>
  )
}

export default function PerbandinganPage({ metricsData, theme = 'light' }) {
  const [tab, setTab] = useState('models')
  const [scatterFilter, setScatterFilter] = useState('Semua')
  const [selectedPoint, setSelectedPoint] = useState(null)
  const isDark = theme === 'dark'

  const axisStroke = isDark ? '#a1a1aa' : '#71717a'
  const gridStroke = isDark ? '#27272a' : '#e4e4e7'
  const barPrimary = isDark ? '#fafafa' : '#18181b'
  const barSecondary = isDark ? '#71717a' : '#71717a'
  const barTertiary = isDark ? '#3f3f46' : '#d4d4d8'

  if (!metricsData) {
    return (
      <Card>
        <CardContent className="py-10 text-center text-sm text-zinc-500 dark:text-zinc-400">
          Memuat data evaluasi model...
        </CardContent>
      </Card>
    )
  }

  const { metrics, eda } = metricsData
  const exp = metrics?.experiments || {}
  const earlyNone = exp.early_no_sem2_unweighted || []
  const earlyBal = exp.early_no_sem2_balanced || []
  const fullBal = exp.full_with_sem2_balanced || []
  const selectedModelName = metrics?.metadata?.selected_model || 'Logistic Regression'
  const bestRec = earlyNone.find((r) => r.model_name === selectedModelName) || earlyNone[0]
  const cm = bestRec?.test_metrics?.confusion_matrix || [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
  const permTop = (metrics?.permutation_importance || []).slice(0, 10)
  const ea = metrics?.error_analysis || {}
  const fnInfo = ea.false_negative_dropout_as_graduate || {}

  const modelChartData = earlyNone.map((r) => ({
    name: r.model_name.replace('Classifier', ''),
    Akurasi: Number((Number(r.test_metrics?.accuracy || 0) * 100).toFixed(2)),
    'Recall Dropout': Number((Number(r.test_metrics?.dropout_recall || 0) * 100).toFixed(2)),
    'ROC-AUC': Number((Number(r.test_metrics?.roc_auc_ovr_macro || 0) * 100).toFixed(2)),
  }))

  const leakageChartData = earlyBal.map((eRec, idx) => {
    const fRec = fullBal[idx]
    return {
      name: eRec.model_name.replace('Classifier', ''),
      'Tanpa Sem 2': Number((Number(eRec.test_metrics?.accuracy || 0) * 100).toFixed(2)),
      'Dengan Sem 2': Number((Number(fRec?.test_metrics?.accuracy || 0) * 100).toFixed(2)),
    }
  })

  const permChartData = permTop.map((item) => ({
    name: item.label_id.length > 26 ? `${item.label_id.slice(0, 24)}…` : item.label_id,
    Skor: Number(item.importance_mean.toFixed(4)),
  }))

  const tabs = [
    { id: 'models', label: 'Ringkasan 3 Model', icon: BarChart3 },
    { id: 'leakage', label: 'Uji Kebocoran Sem 2', icon: ShieldCheck },
    { id: 'eval', label: 'Evaluasi & Faktor', icon: Layers },
    { id: 'eda', label: 'Eksplorasi Data', icon: PieChart },
  ]

  return (
    <div className="space-y-5">
      <TabsList tabs={tabs} active={tab} onChange={setTab} />

      {tab === 'models' && (
        <div className="space-y-5">
          <Card>
            <CardHeader>
              <CardTitle>Grafik Performa 3 Model Peringatan Dini</CardTitle>
              <CardDescription>
                Perbandingan Test Accuracy, Recall Dropout, dan ROC-AUC (skala %) pada 885 data uji
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={modelChartData} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke={gridStroke} />
                    <XAxis dataKey="name" tick={{ fill: axisStroke, fontSize: 12 }} axisLine={false} tickLine={false} />
                    <YAxis domain={[50, 100]} tick={{ fill: axisStroke, fontSize: 12 }} axisLine={false} tickLine={false} />
                    <Tooltip content={<ChartTooltip suffix="%" />} />
                    <Bar dataKey="Akurasi" fill={barPrimary} radius={[6, 6, 0, 0]} />
                    <Bar dataKey="Recall Dropout" fill={barSecondary} radius={[6, 6, 0, 0]} />
                    <Bar dataKey="ROC-AUC" fill={barTertiary} radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Tabel Lengkap 3 Model & Efek class_weight</CardTitle>
              <CardDescription>
                Evaluasi StratifiedKFold(5) + RandomizedSearchCV pada 3.539 data latih dan 885 data uji
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="overflow-x-auto rounded-lg border border-zinc-200 dark:border-zinc-800">
                <table className="w-full text-left text-xs sm:text-sm">
                  <thead className="bg-zinc-50 dark:bg-zinc-900 text-zinc-600 dark:text-zinc-400 border-b border-zinc-200 dark:border-zinc-800">
                    <tr>
                      <th className="px-3 py-2.5 font-medium">Model</th>
                      <th className="px-3 py-2.5 font-medium">class_weight</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">CV Macro-F1</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Test Acc</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Macro-F1</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Recall Dropout</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">ROC-AUC</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-zinc-100 dark:divide-zinc-800">
                    {[...earlyNone, ...earlyBal].map((rec, i) => {
                      const tm = rec.test_metrics
                      const isBest =
                        rec.model_name === selectedModelName && rec.class_weight === 'none'
                      return (
                        <tr key={i} className={isBest ? 'bg-zinc-50/90 dark:bg-zinc-900/70 font-medium' : ''}>
                          <td className="px-3 py-2.5 text-zinc-950 dark:text-zinc-50">
                            {rec.model_name}{' '}
                            {isBest && <Badge variant="default">Dipilih</Badge>}
                          </td>
                          <td className="px-3 py-2.5 text-zinc-600 dark:text-zinc-400">{rec.class_weight}</td>
                          <td className="px-3 py-2.5 tabular-nums">{Number(rec.cv_macro_f1_mean || 0).toFixed(4)}</td>
                          <td className="px-3 py-2.5 tabular-nums">{(Number(tm.accuracy || 0) * 100).toFixed(2)}%</td>
                          <td className="px-3 py-2.5 tabular-nums">{Number(tm.macro_f1 || 0).toFixed(4)}</td>
                          <td className="px-3 py-2.5 tabular-nums">{(Number(tm.dropout_recall || 0) * 100).toFixed(2)}%</td>
                          <td className="px-3 py-2.5 tabular-nums">{Number(tm.roc_auc_ovr_macro || 0).toFixed(4)}</td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
              <div className="rounded-xl border border-zinc-200/80 dark:border-zinc-800 bg-zinc-50/70 dark:bg-zinc-950 p-4 text-xs sm:text-sm text-zinc-700 dark:text-zinc-300 space-y-1.5">
                <p className="font-semibold text-zinc-950 dark:text-zinc-50">Kesimpulan Singkat:</p>
                <ul className="list-disc pl-5 space-y-1">
                  <li>
                    <strong>Logistic Regression (none) dipilih</strong> karena paling banyak menangkap mahasiswa berisiko putus kuliah (<strong>73,59%</strong>) dengan akurasi tertinggi (<strong>74,35%</strong>).
                  </li>
                  <li>
                    Opsi <code className="rounded bg-zinc-200/70 dark:bg-zinc-800 px-1 py-0.5 text-xs">balanced</code> sengaja tidak dipakai karena justru menurunkan deteksi mahasiswa berisiko putus kuliah menjadi 66,55%.
                  </li>
                </ul>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {tab === 'leakage' && (
        <div className="space-y-5">
          <Card>
            <CardHeader>
              <CardTitle>Dampak Kebocoran Data: Tanpa vs Dengan Fitur Semester 2</CardTitle>
              <CardDescription>
                Membandingkan model peringatan dini (Semester 1 saja) vs model yang membocorkan nilai Semester 2
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-5">
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={leakageChartData} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                    <defs>
                      <linearGradient id="fillSem2" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor={barSecondary} stopOpacity={0.35} />
                        <stop offset="95%" stopColor={barSecondary} stopOpacity={0.02} />
                      </linearGradient>
                      <linearGradient id="fillSem1" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor={barPrimary} stopOpacity={0.4} />
                        <stop offset="95%" stopColor={barPrimary} stopOpacity={0.02} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke={gridStroke} />
                    <XAxis dataKey="name" tick={{ fill: axisStroke, fontSize: 12 }} axisLine={false} tickLine={false} />
                    <YAxis domain={[60, 90]} tick={{ fill: axisStroke, fontSize: 12 }} axisLine={false} tickLine={false} />
                    <Tooltip content={<ChartTooltip suffix="%" />} />
                    <Area type="monotone" dataKey="Dengan Sem 2" stroke={barSecondary} fill="url(#fillSem2)" strokeWidth={2} />
                    <Area type="monotone" dataKey="Tanpa Sem 2" stroke={barPrimary} fill="url(#fillSem1)" strokeWidth={2.5} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>

              <div className="overflow-x-auto rounded-lg border border-zinc-200 dark:border-zinc-800">
                <table className="w-full text-left text-xs sm:text-sm">
                  <thead className="bg-zinc-50 dark:bg-zinc-900 text-zinc-600 dark:text-zinc-400 border-b border-zinc-200 dark:border-zinc-800">
                    <tr>
                      <th className="px-3 py-2.5 font-medium">Model</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Macro-F1 Tanpa Sem 2</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Macro-F1 Dengan Sem 2</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Accuracy Tanpa Sem 2</th>
                      <th className="px-3 py-2.5 font-medium tabular-nums">Accuracy Dengan Sem 2</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-zinc-100 dark:divide-zinc-800">
                    {earlyBal.map((eRec, idx) => {
                      const fRec = fullBal[idx]
                      return (
                        <tr key={eRec.model_name}>
                          <td className="px-3 py-2.5 font-medium text-zinc-950 dark:text-zinc-50">{eRec.model_name}</td>
                          <td className="px-3 py-2.5 tabular-nums">{eRec.test_metrics.macro_f1.toFixed(4)}</td>
                          <td className="px-3 py-2.5 tabular-nums">{fRec.test_metrics.macro_f1.toFixed(4)}</td>
                          <td className="px-3 py-2.5 tabular-nums">{(eRec.test_metrics.accuracy * 100).toFixed(2)}%</td>
                          <td className="px-3 py-2.5 tabular-nums">{(fRec.test_metrics.accuracy * 100).toFixed(2)}%</td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
              <div className="rounded-xl border border-zinc-200/80 dark:border-zinc-800 bg-zinc-50/70 dark:bg-zinc-950 p-4 text-xs sm:text-sm text-zinc-700 dark:text-zinc-300">
                <strong>Intinya:</strong> Nilai Semester 2 sengaja dibuang agar model murni menjadi <em>alarm dini</em> sejak Semester 1 (tidak mengintip hasil akhir).
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {tab === 'eval' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <Card>
            <CardHeader>
              <CardTitle>Confusion Matrix Data Uji (885 Mahasiswa)</CardTitle>
              <CardDescription>Baris = Status Asli, Kolom = Prediksi Model</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="overflow-x-auto">
                <table className="w-full text-center text-xs sm:text-sm border-collapse">
                  <thead>
                    <tr className="text-zinc-500 dark:text-zinc-400">
                      <th className="p-2 text-left">Asli \ Prediksi</th>
                      <th className="p-2">Dropout</th>
                      <th className="p-2">Enrolled</th>
                      <th className="p-2">Graduate</th>
                    </tr>
                  </thead>
                  <tbody>
                    {['Dropout', 'Enrolled', 'Graduate'].map((lbl, rIdx) => (
                      <tr key={lbl} className="border-t border-zinc-100 dark:border-zinc-800">
                        <td className="p-2.5 text-left font-medium text-zinc-900 dark:text-zinc-100">{lbl}</td>
                        {cm[rIdx].map((val, cIdx) => {
                          const isDiag = rIdx === cIdx
                          return (
                            <td key={cIdx} className="p-1.5">
                              <div
                                className={`rounded-lg py-2.5 font-semibold tabular-nums ${
                                  isDiag
                                    ? 'bg-zinc-900 text-white dark:bg-zinc-100 dark:text-zinc-950'
                                    : 'bg-zinc-100 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300'
                                }`}
                              >
                                {val}
                              </div>
                            </td>
                          )
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="rounded-lg border border-zinc-200 dark:border-zinc-800 bg-zinc-50 dark:bg-zinc-950 p-3 text-xs text-zinc-700 dark:text-zinc-300 space-y-1">
                <p><strong>Ringkasan Error Analysis (Error Rate Uji: {(Number(ea.overall_error_rate || 0) * 100).toFixed(2)}%):</strong></p>
                <p>
                  Dropout asli tertebak Graduate (False Negative): <strong>{fnInfo.count ?? 0}</strong> kasus
                  {fnInfo.median_sem1_grade != null ? ` (median nilai Sem 1: ${Number(fnInfo.median_sem1_grade).toFixed(2)}, UKT lancar: ${Number(fnInfo.pct_tuition_up_to_date || 0).toFixed(1)}%)` : ''}.
                </p>
                <p>
                  Graduate asli tertebak Dropout (False Positive): <strong>{ea.confusion_breakdown?.Graduate?.pred_counts?.Dropout ?? 0}</strong> kasus.
                </p>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Top 10 Permutation Importance</CardTitle>
              <CardDescription>Kontribusi fitur terhadap akurasi Macro-F1 pada data uji</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-80 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={permChartData} layout="vertical" margin={{ top: 4, right: 16, left: 8, bottom: 4 }}>
                    <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke={gridStroke} />
                    <XAxis type="number" tick={{ fill: axisStroke, fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis type="category" dataKey="name" width={150} tick={{ fill: axisStroke, fontSize: 11 }} axisLine={false} tickLine={false} />
                    <Tooltip content={<ChartTooltip />} />
                    <Bar dataKey="Skor" fill={barPrimary} radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {tab === 'eda' && (
        <div className="space-y-5">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <KpiCard
              label="Total Mahasiswa"
              pill="UCI #697"
              value={eda?.total_rows?.toLocaleString('id-ID') || '4.424'}
              footer="Data historis lengkap"
            />
            <KpiCard
              label="Jumlah Kolom"
              pill="36 Fitur + Target"
              value={eda?.total_cols || '37'}
              footer="Skala nilai 0–20"
            />
            <KpiCard
              label="Missing & Duplikat"
              pill="Terverifikasi"
              value="0 / 0"
              footer="Kualitas data bersih"
            />
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Distribusi Kelas Target</CardTitle>
              <CardDescription>Proporsi 3 status akademik pada dataset UCI #697</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={(eda?.target_counts || []).map((t) => ({ name: t.name, Jumlah: t.count }))} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke={gridStroke} />
                    <XAxis dataKey="name" tick={{ fill: axisStroke, fontSize: 12 }} axisLine={false} tickLine={false} />
                    <YAxis tick={{ fill: axisStroke, fontSize: 12 }} axisLine={false} tickLine={false} />
                    <Tooltip content={<ChartTooltip suffix=" mhs" />} />
                    <Bar dataKey="Jumlah" fill={barPrimary} radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              {(eda?.target_counts || []).map((t) => (
                <ProgressBar
                  key={t.name}
                  label={`${t.name} (${t.count.toLocaleString('id-ID')} mahasiswa)`}
                  value={t.pct}
                  highlight={t.name === 'Graduate'}
                />
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <CardTitle>Scatter Plot Sebaran Mahasiswa (Nilai vs Matkul Lulus Sem 1)</CardTitle>
                  <CardDescription>
                    Arahkan kursor atau tekan titik mana saja untuk melihat detail profil mahasiswa (sampel 240 data UCI #697)
                  </CardDescription>
                </div>
                <div className="flex flex-wrap items-center gap-1.5">
                  {['Semua', 'Graduate', 'Dropout', 'Enrolled'].map((cls) => (
                    <button
                      key={cls}
                      type="button"
                      onClick={() => setScatterFilter(cls)}
                      className={`rounded-full px-2.5 py-1 text-xs font-medium border transition-colors cursor-pointer ${
                        scatterFilter === cls
                          ? 'bg-zinc-900 text-white border-zinc-900 dark:bg-zinc-100 dark:text-zinc-950 dark:border-zinc-100'
                          : 'bg-white dark:bg-zinc-900 text-zinc-600 dark:text-zinc-300 border-zinc-200 dark:border-zinc-800 hover:bg-zinc-100 dark:hover:bg-zinc-800'
                      }`}
                    >
                      {cls}
                    </button>
                  ))}
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <ScatterChart margin={{ top: 10, right: 16, left: -10, bottom: 8 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke={gridStroke} />
                    <XAxis
                      type="number"
                      dataKey="x"
                      name="Matkul Lulus Sem 1"
                      tick={{ fill: axisStroke, fontSize: 11 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <YAxis
                      type="number"
                      dataKey="y"
                      name="Nilai Sem 1"
                      domain={[0, 20]}
                      tick={{ fill: axisStroke, fontSize: 11 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <ZAxis range={[45, 45]} />
                    <Tooltip
                      cursor={{ strokeDasharray: '3 3' }}
                      content={({ active, payload }) => {
                        if (!active || !payload || !payload.length) return null
                        const d = payload[0].payload
                        return (
                          <div className="rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-950 px-3 py-2 text-xs shadow-md space-y-0.5">
                            <p className="font-semibold text-zinc-950 dark:text-zinc-50">
                              Mahasiswa #{d.id} • {d.target}
                            </p>
                            <p className="text-zinc-600 dark:text-zinc-300">Nilai Sem 1: <strong>{d.y}</strong> / 20</p>
                            <p className="text-zinc-600 dark:text-zinc-300">Matkul Lulus: <strong>{d.x}</strong></p>
                            <p className="text-zinc-500 dark:text-zinc-400">Usia: {d.age} • UKT: {d.tuition_ok ? 'Lancar' : 'Menunggak'}</p>
                          </div>
                        )
                      }}
                    />
                    {(scatterFilter === 'Semua' || scatterFilter === 'Graduate') && (
                      <Scatter
                        name="Graduate (Lulus)"
                        data={(eda?.scatter_sample || []).filter((p) => p.target === 'Graduate')}
                        fill="#10b981"
                        fillOpacity={0.78}
                        onClick={(pt) => setSelectedPoint(pt?.payload || pt)}
                        className="cursor-pointer"
                      />
                    )}
                    {(scatterFilter === 'Semua' || scatterFilter === 'Dropout') && (
                      <Scatter
                        name="Dropout (Putus Kuliah)"
                        data={(eda?.scatter_sample || []).filter((p) => p.target === 'Dropout')}
                        fill="#ef4444"
                        fillOpacity={0.78}
                        onClick={(pt) => setSelectedPoint(pt?.payload || pt)}
                        className="cursor-pointer"
                      />
                    )}
                    {(scatterFilter === 'Semua' || scatterFilter === 'Enrolled') && (
                      <Scatter
                        name="Enrolled (Masih Kuliah)"
                        data={(eda?.scatter_sample || []).filter((p) => p.target === 'Enrolled')}
                        fill="#f59e0b"
                        fillOpacity={0.78}
                        onClick={(pt) => setSelectedPoint(pt?.payload || pt)}
                        className="cursor-pointer"
                      />
                    )}
                  </ScatterChart>
                </ResponsiveContainer>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-zinc-200/80 dark:border-zinc-800 bg-zinc-50/70 dark:bg-zinc-950 px-4 py-3 text-xs">
                <div className="flex flex-wrap items-center gap-4">
                  <span className="inline-flex items-center gap-1.5 text-zinc-700 dark:text-zinc-300">
                    <span className="h-2.5 w-2.5 rounded-full bg-emerald-500" /> Graduate (Lulus)
                  </span>
                  <span className="inline-flex items-center gap-1.5 text-zinc-700 dark:text-zinc-300">
                    <span className="h-2.5 w-2.5 rounded-full bg-red-500" /> Dropout (Putus Kuliah)
                  </span>
                  <span className="inline-flex items-center gap-1.5 text-zinc-700 dark:text-zinc-300">
                    <span className="h-2.5 w-2.5 rounded-full bg-amber-500" /> Enrolled (Masih Kuliah)
                  </span>
                </div>
                {selectedPoint ? (
                  <div className="font-medium text-zinc-950 dark:text-zinc-50">
                    Terpilih: <strong>#{selectedPoint.id} ({selectedPoint.target})</strong> — Nilai {selectedPoint.y}/20, Lulus {selectedPoint.x} matkul, Usia {selectedPoint.age}, UKT {selectedPoint.tuition_ok ? 'Lancar' : 'Menunggak'}, Beasiswa {selectedPoint.scholarship ? 'Ya' : 'Tidak'}
                  </div>
                ) : (
                  <span className="text-zinc-500 dark:text-zinc-400">Klik titik mana saja untuk mengunci detail mahasiswa</span>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}

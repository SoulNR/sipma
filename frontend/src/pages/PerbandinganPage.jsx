import React, { useState } from 'react'
import { BarChart3, ShieldCheck, Layers, PieChart } from 'lucide-react'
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

export default function PerbandinganPage({ metricsData }) {
  const [tab, setTab] = useState('models')

  if (!metricsData) {
    return (
      <Card>
        <CardContent className="py-10 text-center text-sm text-zinc-500">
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
              <CardTitle>Perbandingan 3 Model Peringatan Dini & Efek class_weight</CardTitle>
              <CardDescription>
                Evaluasi StratifiedKFold(5) + RandomizedSearchCV pada 3.539 data latih dan 885 data uji
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="overflow-x-auto rounded-lg border border-zinc-200">
                <table className="w-full text-left text-xs sm:text-sm">
                  <thead className="bg-zinc-50 text-zinc-600 border-b border-zinc-200">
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
                  <tbody className="divide-y divide-zinc-100">
                    {[...earlyNone, ...earlyBal].map((rec, i) => {
                      const tm = rec.test_metrics
                      const isBest =
                        rec.model_name === selectedModelName && rec.class_weight === 'none'
                      return (
                        <tr key={i} className={isBest ? 'bg-zinc-50/90 font-medium' : ''}>
                          <td className="px-3 py-2.5 text-zinc-950">
                            {rec.model_name}{' '}
                            {isBest && <Badge variant="default">Dipilih</Badge>}
                          </td>
                          <td className="px-3 py-2.5 text-zinc-600">{rec.class_weight}</td>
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
              <p className="text-sm text-zinc-600 leading-relaxed">
                Mengaktifkan <code className="rounded bg-zinc-100 px-1 py-0.5 text-xs">class_weight=&apos;balanced&apos;</code>{' '}
                menaikkan tebakan kelas minoritas Enrolled (dari 33,96% ke 59,12% pada Logistic Regression), tetapi menurunkan
                Recall Dropout dari 73,59% menjadi 66,55%. Karena melewatkan mahasiswa Dropout paling berbahaya,{' '}
                <strong>Logistic Regression (class_weight=none, C=10.0, solver=lbfgs)</strong> dipilih: Accuracy tertinggi
                (74,35%), Recall Dropout tertinggi (73,59%), dan Dropout ROC-AUC 0,9004.
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {tab === 'leakage' && (
        <Card>
          <CardHeader>
            <CardTitle>Dampak Kebocoran Data: Tanpa vs Dengan Fitur Semester 2</CardTitle>
            <CardDescription>
              Membandingkan model peringatan dini (Semester 1 saja) vs model yang membocorkan nilai Semester 2
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="overflow-x-auto rounded-lg border border-zinc-200">
              <table className="w-full text-left text-xs sm:text-sm">
                <thead className="bg-zinc-50 text-zinc-600 border-b border-zinc-200">
                  <tr>
                    <th className="px-3 py-2.5 font-medium">Model</th>
                    <th className="px-3 py-2.5 font-medium tabular-nums">Macro-F1 Tanpa Sem 2</th>
                    <th className="px-3 py-2.5 font-medium tabular-nums">Macro-F1 Dengan Sem 2</th>
                    <th className="px-3 py-2.5 font-medium tabular-nums">Accuracy Tanpa Sem 2</th>
                    <th className="px-3 py-2.5 font-medium tabular-nums">Accuracy Dengan Sem 2</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-zinc-100">
                  {earlyBal.map((eRec, idx) => {
                    const fRec = fullBal[idx]
                    return (
                      <tr key={eRec.model_name}>
                        <td className="px-3 py-2.5 font-medium text-zinc-950">{eRec.model_name}</td>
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
            <p className="text-sm text-zinc-600 leading-relaxed">
              Memasukkan fitur Semester 2 memang menaikkan skor Macro-F1 karena nilai akhir sudah hampir terlihat,
              tetapi tidak berguna untuk peringatan dini di awal kuliah. Karena itu model produksi SIPMA hanya memakai fitur hingga Semester 1.
            </p>
          </CardContent>
        </Card>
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
                    <tr className="text-zinc-500">
                      <th className="p-2 text-left">Asli \ Prediksi</th>
                      <th className="p-2">Dropout</th>
                      <th className="p-2">Enrolled</th>
                      <th className="p-2">Graduate</th>
                    </tr>
                  </thead>
                  <tbody>
                    {['Dropout', 'Enrolled', 'Graduate'].map((lbl, rIdx) => (
                      <tr key={lbl} className="border-t border-zinc-100">
                        <td className="p-2.5 text-left font-medium text-zinc-900">{lbl}</td>
                        {cm[rIdx].map((val, cIdx) => {
                          const isDiag = rIdx === cIdx
                          return (
                            <td key={cIdx} className="p-1.5">
                              <div
                                className={`rounded-lg py-2.5 font-semibold tabular-nums ${
                                  isDiag
                                    ? 'bg-zinc-900 text-white'
                                    : 'bg-zinc-100 text-zinc-700'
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
              <div className="rounded-lg border border-zinc-200 bg-zinc-50 p-3 text-xs text-zinc-700 space-y-1">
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
            <CardContent className="space-y-3">
              {permTop.map((item) => {
                const maxImp = permTop[0]?.importance_mean || 0.1
                const pct = Math.max(4, (item.importance_mean / maxImp) * 100)
                return (
                  <div key={item.feature} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="font-medium text-zinc-800 truncate pr-2">{item.label_id}</span>
                      <span className="text-zinc-500 tabular-nums shrink-0">{item.importance_mean.toFixed(4)}</span>
                    </div>
                    <div className="h-2 w-full rounded-full bg-zinc-100 overflow-hidden">
                      <div className="h-full rounded-full bg-zinc-900" style={{ width: `${pct}%` }} />
                    </div>
                  </div>
                )
              })}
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
        </div>
      )}
    </div>
  )
}

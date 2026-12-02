import React from 'react'
import { AlertTriangle, Database, ShieldAlert } from 'lucide-react'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
  KpiCard,
} from '../components/ShadcnUI'

export default function TentangPage() {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <KpiCard
          label="Sumber Dataset"
          pill="Terverifikasi"
          value="UCI #697"
          footer="Lisensi CC BY 4.0 Internasional"
          icon={Database}
        />
        <KpiCard
          label="Jumlah Data"
          pill="Bersih"
          value="4.424"
          footer="36 fitur, 0 missing & 0 duplikat"
        />
        <KpiCard
          label="Fokus Skenario"
          pill="Anti-Leakage"
          value="Semester 1"
          footer="Tanpa fitur bocor Semester 2"
        />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Asal Data Terverifikasi</CardTitle>
          <CardDescription>
            Instituto Politécnico de Portalegre, Portugal
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4 text-sm text-zinc-700 dark:text-zinc-300 leading-relaxed">
          <p>
            Dataset berasal dari UCI Machine Learning Repository (ID 697:{' '}
            <em>Predict Students&apos; Dropout and Academic Success</em>, DOI: 10.24432/C5MC89)
            di bawah lisensi Creative Commons Attribution 4.0 International (CC BY 4.0).
            Data dikumpulkan oleh Valentim Realinho, Mónica Vieira Martins, Jorge Machado,
            dan Luís Baptista (4.424 baris, 36 fitur).
          </p>
          <div className="flex items-start gap-3 rounded-lg border border-amber-200 dark:border-amber-900/70 bg-amber-50/70 dark:bg-amber-950/40 p-3.5 text-amber-900 dark:text-amber-200 text-xs leading-relaxed">
            <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5 text-amber-600 dark:text-amber-400" />
            <div>
              <p className="font-semibold mb-0.5">Bukan Data Kampus Lokal</p>
              <p>
                Data ini BUKAN berasal dari kampus Indonesia ataupun universitas mana pun tempat Anda berkuliah,
                sehingga skala nilai (0–20 Portugal) dan pola sosial-ekonominya tidak mewakili kondisi kampus lain.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <ShieldAlert className="h-4 w-4 text-zinc-700 dark:text-zinc-300" />
            <CardTitle>Etika Penggunaan & Batasan Model</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <ol className="list-decimal pl-5 space-y-2.5 text-sm text-zinc-700 dark:text-zinc-300 leading-relaxed">
            <li>
              <strong>Hanya alat bantu belajar dan simulasi akademik:</strong> SIPMA tidak boleh
              digunakan untuk menilai, memberi sanksi, atau menentukan nasib mahasiswa sungguhan.
            </li>
            <li>
              <strong>Prediksi dapat keliru dan mengandung bias:</strong> Pada data uji terverifikasi,
              model masih keliru sekitar 25,6% kasus (terutama kelas Enrolled) serta tidak menangkap kejadian
              mendadak di luar data semester 1.
            </li>
            <li>
              <strong>Bukan hubungan sebab-akibat:</strong> Faktor yang muncul menunjukkan pola statistik
              historis, bukan kepastian bahwa satu variabel menyebabkan kelulusan atau putus kuliah.
            </li>
            <li>
              <strong>Ambang risiko adalah aturan simulasi:</strong> Pembagian status Aman, Waspada, dan
              Berisiko merupakan aturan simulasi pembelajaran yang perlu dikalibrasi ulang oleh pakar pendidikan.
            </li>
            <li>
              <strong>Privasi terjaga:</strong> Login menggunakan akun demo simulasi; tidak ada pengiriman
              data pribadi mahasiswa ke pihak ketiga.
            </li>
          </ol>
        </CardContent>
      </Card>
    </div>
  )
}

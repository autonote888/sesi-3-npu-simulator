# Mini NPU Simulator

[English](README.md) | [한국어](README.ko.md) | **Bahasa Indonesia**

Program CLI Python yang menentukan apakah pola 3×3 berisi angka 0 dan 1 membentuk **X** atau **+**, dengan operasi MAC (Multiply–Accumulate).

Program ini dapat:

- membaca pola 3×3 dari keyboard, baris demi baris, dan menanyakan ulang baris yang salah;
- menghitung skor MAC terhadap template X dan +, lalu menentukan hasilnya;
- menyimpan pola ke `data.json` tanpa menghapus pola yang sudah ada;
- menganalisis semua pola di `data.json` sekaligus dan menyimpan hasilnya ke `result.json`.

## Daftar isi

1. [Cara menjalankan](#cara-menjalankan)
2. [Contoh penggunaan](#contoh-penggunaan)
3. [Cara kerja klasifikasi](#cara-kerja-klasifikasi)
4. [Mengapa hasilnya UNKNOWN jika semua sel bernilai 1?](#mengapa-hasilnya-unknown-jika-semua-sel-bernilai-1)
5. [Format file JSON](#format-file-json)
6. [Penanganan kesalahan](#penanganan-kesalahan)
7. [Struktur kode](#struktur-kode)

## Cara menjalankan

**Kebutuhan:** Python 3.10 atau lebih baru. Tidak perlu memasang pustaka tambahan, karena program hanya memakai `json` dan `os` dari pustaka standar.

1. Buka terminal di folder proyek ini.
2. Jalankan:

   ```
   python npu_sim.py
   ```

3. Pilih menu dengan mengetik angkanya, lalu tekan Enter:

| Pilihan | Fungsi |
|---|---|
| `1` | Memasukkan pola 3×3, melihat skor dan hasilnya, lalu menyimpannya jika diinginkan |
| `2` | Menganalisis semua pola di `data.json` dan menyimpan hasilnya ke `result.json` |
| `0` | Keluar dari program |

Menu muncul kembali setelah setiap pilihan, sampai pengguna memilih `0`.

Jalankan program dari folder proyek, karena `data.json` dan `result.json` dibaca dan ditulis di folder tempat terminal dibuka.

### Isi folder

| File | Isi |
|---|---|
| `npu_sim.py` | Kode program |
| `data.json` | Kumpulan pola: 6 pola contoh (`p1`–`p6`) dan 2 pola yang disimpan lewat menu 1 (`my_x`, `my_plus`) |
| `result.json` | Hasil analisis `data.json` dari menu 2 |
| `README.md`, `README.ko.md`, `README.id.md` | Dokumen ini dalam bahasa Inggris, Korea, dan Indonesia |

## Contoh penggunaan

### Menu 1: memasukkan dan menyimpan pola

Ketik 3 angka per baris, dipisahkan spasi. Pada contoh ini Row 2 salah, sehingga hanya baris itu yang ditanyakan ulang. Saat contoh ini dijalankan, `data.json` belum ada.

```
=== Mini NPU Simulator ===

[Select Mode]
1. User input (3x3)
2. Analyze data.json
0. Exit
Select: 1

Enter the 3x3 array, 3 values per row (0 or 1, separated by spaces)
Row 1: 1 0 1
Row 2: 0 1
  Invalid input: Enter exactly 3 numbers. Please try again.
Row 2: 0 1 0
Row 3: 1 0 1

[MAC score] X=5, +=1
[Result] X
Save to data.json? (y/n): y
Name to save (id): my_x
Saved to data.json. (1 total)
```

### Menu 2: menganalisis data.json

Hasil berikut berasal dari `data.json` yang ada di folder ini.

```
Select: 2

[Analyze data.json] 8 arrays
p1: X (X=5, +=1)
p2: + (X=1, +=5)
p3: X (X=4, +=1)
p4: + (X=2, +=5)
p5: UNKNOWN (X=5, +=5)
p6: INVALID (Not a 3x3 array)
my_x: X (X=5, +=1)
my_plus: + (X=1, +=5)
Results saved to result.json.
```

Pola `p6` berukuran 2×2, sehingga ditandai `INVALID`. Pola setelahnya tetap diproses.

## Cara kerja klasifikasi

### Template

Setiap pola dibandingkan dengan dua template. Angka 1 berarti sel terisi dan 0 berarti sel kosong.

```
Template X      Template +
1 0 1           0 1 0
0 1 0           1 1 1
1 0 1           0 1 0
```

### Operasi MAC

MAC mengalikan dua angka, lalu menambahkan hasilnya ke sebuah total. Program melakukannya untuk setiap sel pada posisi yang sama:

```
skor = jumlah dari input[i][j] × template[i][j], untuk i dan j dari 0 sampai 2
```

Hasil kali bernilai 1 hanya jika kedua sel bernilai 1. Jadi, skor menunjukkan **berapa banyak sel terisi yang bertumpuk** antara input dan template.

Contoh, pola X dibandingkan dengan template +:

```
Input X       Template +      Hasil kali
1 0 1         0 1 0           0 0 0
0 1 0    ×    1 1 1     =     0 1 0     → skor = 1
1 0 1         0 1 0           0 0 0
```

Pola yang sama mendapat skor 5 terhadap template X. Karena 5 > 1, hasilnya X.

Membandingkan satu pola dengan satu template membutuhkan 9 operasi MAC, sehingga satu pola membutuhkan 18 operasi untuk dua template. Perhitungannya memakai perulangan `for` bersarang, tanpa `sum()` atau NumPy.

### Aturan penentuan hasil

| Kondisi | Hasil |
|---|---|
| Skor X lebih besar dari skor + | `X` |
| Skor + lebih besar dari skor X | `+` |
| Kedua skor sama | `UNKNOWN` |

### Hasil untuk pola acuan

| Input | Skor X | Skor + | Hasil |
|---|---|---|---|
| X lengkap | 5 | 1 | X |
| + lengkap | 1 | 5 | + |
| X tanpa sel kanan bawah | 4 | 1 | X |
| + dengan tambahan sel kanan bawah | 2 | 5 | + |
| Semua 9 sel bernilai 1 | 5 | 5 | UNKNOWN |

## Mengapa hasilnya UNKNOWN jika semua sel bernilai 1?

Template X dan template + masing-masing memiliki 5 sel bernilai 1. Jika semua sel input bernilai 1, kelima sel pada kedua template itu tertutup seluruhnya, sehingga skornya sama-sama 5. Karena seri, program tidak memiliki dasar untuk memilih salah satu dan hasilnya `UNKNOWN`.

Template bernilai 0 pada sel kosong, sehingga sel input yang berlebih tidak mengurangi skor. Hasil `UNKNOWN` juga muncul pada pola lain yang skornya seri, misalnya pola yang semua selnya 0 (skor 0 dan 0).

## Format file JSON

### data.json

Daftar pola disimpan di bawah kunci `patterns`. Setiap pola memiliki `id` (nama) dan `grid` (isi pola).

```json
{
  "patterns": [
    {"id": "p1", "grid": [[1,0,1],[0,1,0],[1,0,1]]},
    {"id": "p6", "grid": [[1,0],[0,1]]}
  ]
}
```

### result.json

Hasil disimpan di bawah kunci `results`. Pola yang valid memiliki `scores`, sedangkan pola yang tidak valid memiliki `error`.

```json
{
  "results": [
    {"id": "p1", "label": "X", "scores": {"X": 5, "+": 1}},
    {"id": "p6", "label": "INVALID", "error": "Not a 3x3 array"}
  ]
}
```

Kedua contoh di atas dipersingkat. File yang ditulis program memakai indentasi 2 spasi, sehingga setiap angka berada di barisnya sendiri. File disimpan dengan UTF-8 dan `ensure_ascii=False`, agar nama dengan huruf non-Latin tetap terbaca.

`result.json` ditulis ulang setiap kali menu 2 dijalankan. Jalankan menu 2 lagi setelah menambah pola baru agar isinya sesuai.

## Penanganan kesalahan

| Keadaan | Yang dilakukan program |
|---|---|
| Pilihan menu selain 0, 1, 2 | Menampilkan `Please choose 0, 1, or 2.` dan kembali ke menu |
| Jumlah angka dalam satu baris bukan 3 | Menampilkan `Enter exactly 3 numbers` dan menanyakan baris itu lagi |
| Ada nilai selain 0 atau 1 | Menampilkan `Enter only 0 or 1` dan menanyakan baris itu lagi |
| `data.json` tidak ada saat menu 2 dipilih | Menampilkan `data.json not found.` dan kembali ke menu |
| `data.json` tidak ada saat menyimpan pola | Membuat file baru |
| Format `data.json` rusak | Menampilkan pesan kesalahan dan kembali ke menu, tanpa menimpa file tersebut |
| Pola di `data.json` bukan 3×3 | Mencatat `INVALID` dengan alasan `Not a 3x3 array`, lalu melanjutkan ke pola berikutnya |
| Pola di `data.json` berisi nilai selain 0 atau 1 | Mencatat `INVALID` dengan alasan `Only 0 or 1 allowed`, lalu melanjutkan ke pola berikutnya |
| Pengguna menekan Ctrl+C | Menampilkan `Exiting the program.` dan berhenti tanpa Traceback |

## Struktur kode

| Fungsi | Tugas |
|---|---|
| `parse_row(text)` | Mengubah satu baris teks menjadi list berisi 3 angka |
| `input_grid()` | Meminta 3 baris dan mengembalikan list 3×3 |
| `validate_grid(grid)` | Memeriksa ukuran dan nilai pola yang dibaca dari file |
| `mac_score(grid, template)` | Menghitung skor MAC dengan perulangan bersarang |
| `classify(grid)` | Membandingkan skor dan mengembalikan hasil beserta skornya |
| `load_patterns(path)` | Membaca daftar pola dari file JSON |
| `save_json(path, data)` | Menulis data ke file JSON |
| `save_pattern(grid)` | Meminta nama, lalu menambahkan pola ke `data.json` |
| `mode_user_input()` | Menjalankan menu 1 |
| `mode_analyze()` | Menjalankan menu 2 |
| `main()` | Menampilkan menu dan menjalankan pilihan pengguna |

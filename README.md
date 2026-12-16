# DSL Pemeriksa Penamaan Class, Atribut, dan Method Java

Tugas kelas Programming Language Pragmatics (teori), kelas 2B D4 Teknik Informatika, Politeknik Negeri Bandung.

Soal quiz PLP (Jumat, 11 Desember 2026) meminta sebuah DSL untuk memeriksa penamaan class menurut Java Naming Convention. Soal itu kemudian dijadikan tugas kelas dengan lingkup yang diperluas: yang diperiksa bukan hanya nama class (PascalCase), tetapi juga nama atribut dan method (camelCase). README ini menjawab setiap deliverable soal dengan urutan yang sama, a sampai d. Laporan lengkapnya ada di [laporan/PLP_DSL_Penamaan_Java_2B.pdf](laporan/PLP_DSL_Penamaan_Java_2B.pdf).

## Isi Repo

| Berkas | Isi |
|---|---|
| `kode/grammar.ebnf` | grammar EBNF DSL |
| `kode/grammar.lark` | grammar Lark yang dipakai program |
| `kode/periksa.py` | parser Lark, interpreter (`Visitor`), dan laporan hasil |
| `kode/tree-sitter-penamaan/` | grammar Tree-sitter (`grammar.js`) dan parser hasil `tree-sitter generate` (`src/`) |
| `kode/contoh/` | contoh positif, negatif, dan yang tidak sesuai grammar |
| `kode/hasil/` | keluaran asli program dan Tree-sitter untuk ketiga contoh |
| `gambar/` | parse tree, pipeline, dan DFA yang dipakai di README ini |
| `laporan/` | laporan lengkap dalam bentuk PDF |

## Cara Menjalankan

Dicoba dengan Python 3.14.6, Lark 1.3.1, dan tree-sitter CLI 0.27.2. Dari folder repo:

```
cd kode
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python periksa.py contoh/positif.java
python periksa.py contoh/negatif.java
python periksa.py contoh/salah_sintaks.java
```

Di Windows, buat venv dengan `python -m venv .venv` lalu aktifkan dengan `.venv\Scripts\activate`. Kode keluar program bisa dilihat dengan `echo $?`: 0 kalau semua nama sesuai, 1 kalau ada nama yang melanggar, dan 2 kalau berkas tidak sesuai grammar.

Parse tree Tree-sitter butuh `tree-sitter` CLI dan compiler C. Parser di `src/` sudah dibuat, jadi dari folder `kode/` cukup:

```
tree-sitter parse -p tree-sitter-penamaan --cst contoh/positif.java
tree-sitter parse -p tree-sitter-penamaan --cst contoh/negatif.java
tree-sitter parse -p tree-sitter-penamaan --cst contoh/salah_sintaks.java
```

Kalau `grammar.js` diubah, jalankan `tree-sitter generate` di folder `tree-sitter-penamaan` dulu. Baris `Parse: ... ms` pada keluaran Tree-sitter berisi waktu parse, jadi angkanya berbeda di setiap komputer.

## Soal

Ketentuan penamaan class di soal:

- a) Nama class harus diawali dengan huruf kapital (A sampai Z).
- b) Jika nama class terdiri atas dua kata atau lebih, setiap kata harus diawali dengan huruf kapital (PascalCase).
- c) Nama class tidak boleh mengandung spasi, underscore (_), atau tanda baca.
- d) Nama class bisa menggunakan kombinasi huruf dan angka, dengan ketentuan karakter pertama tetap berupa huruf kapital.

Deliverable: a) grammar EBNF, b) parse tree Tree-sitter yang menunjukkan hasil derivasi potongan program dengan skenario positif dan negatif, c) pipeline interpreter Lark, dan d) hasil dan pembahasan yang menjelaskan mekanisme proses dari perspektif teori bahasa.

Keputusan rancangan untuk lingkup yang diperluas:

| Hal | Keputusan |
|---|---|
| Bentuk masukan | potongan deklarasi Java yang disederhanakan: satu class atau lebih, isinya atribut `Tipe nama;` dan method `Tipe nama() { }`. Modifier, parameter, komentar, dan isi method di luar lingkup |
| Aturan class | PascalCase: huruf kapital di awal, sesudahnya hanya huruf dan angka (ketentuan a sampai d) |
| Aturan atribut dan method | camelCase: huruf kecil di awal, sesudahnya hanya huruf dan angka, kata kedua dan seterusnya ditandai huruf kapital (konvensi Java untuk variabel dan method) |
| Cara melapor | satu baris per nama: nomor baris, jenis (class, atribut, method), nama, lalu `OK` atau `SALAH` beserta gaya yang diharuskan dan karakter pertama yang tidak sesuai |
| Masukan yang tidak sesuai grammar | pemeriksaan dihentikan, program menampilkan baris, kolom, dan potongan teks tempat kesalahan, tanpa memeriksa nama |

## a) Grammar EBNF

```
(* Grammar EBNF DSL pemeriksa penamaan Java: class, atribut, method *)

(* 1. struktur deklarasi *)
program      = kelas , { kelas } ;
kelas        = "class" , nama_kelas , "{" , { atribut | method } , "}" ;
atribut      = tipe , nama_atribut , ";" ;
method       = tipe , nama_method , "(" , ")" , "{" , "}" ;

(* 2. posisi nama dan gaya yang wajib dipakai *)
nama_kelas   = pascal_case ;
nama_atribut = camel_case ;
nama_method  = camel_case ;

(* 3. gaya penamaan *)
pascal_case  = huruf_besar , { huruf_besar | huruf_kecil | angka } ;
camel_case   = huruf_kecil , { huruf_besar | huruf_kecil | angka } ;

(* 4. token *)
tipe         = huruf , { huruf | angka } ;
huruf        = huruf_besar | huruf_kecil ;
huruf_besar  = "A" | "B" | "C" | ... | "Z" ;
huruf_kecil  = "a" | "b" | "c" | ... | "z" ;
angka        = "0" | "1" | "2" | ... | "9" ;

(* spasi, tab, dan baris baru boleh ada di antara token, tetapi tidak di
   dalam token. tipe dan nama sesudahnya wajib dipisah spasi, karena
   intstok dibaca sebagai satu tipe, bukan int dan stok *)
```

Grammar dibagi menjadi empat bagian, dengan urutan yang sama di EBNF, Tree-sitter, dan Lark. Bagian 1 mengatur struktur deklarasi. Bagian 2 menentukan gaya yang wajib dipakai di setiap posisi nama, satu baris untuk satu jenis nama. Bagian 3 berisi gaya penamaannya, dan bagian 4 berisi token dasar. Dengan pembagian ini, mengubah aturan cukup mengganti satu baris di bagian 2 atau 3, sedangkan menambah jenis nama baru cukup meniru pasangan `atribut` dan `nama_atribut`.

| Ketentuan | Bagian grammar |
|---|---|
| a. diawali huruf kapital | `pascal_case` dimulai dengan `huruf_besar` |
| b. setiap kata diawali huruf kapital | pemisah kata selain huruf kapital (spasi, underscore) tidak ada di grammar, jadi kata baru hanya bisa ditandai `huruf_besar` |
| c. tanpa spasi, underscore, dan tanda baca | sesudah karakter pertama, `pascal_case` hanya mengulang `huruf_besar`, `huruf_kecil`, dan `angka`. Spasi memisahkan token, jadi nama berspasi terbaca sebagai dua token |
| d. huruf dan angka, karakter pertama tetap huruf kapital | `angka` hanya ada di dalam pengulangan `{ }`, tidak di posisi pertama |

Gaya `camel_case` dibentuk dengan cara yang sama, bedanya karakter pertamanya `huruf_kecil`.

Derivasi paling kiri (leftmost derivation) potongan `class Toko { int stok; }` dari simbol awal `program`, setiap langkah mengganti nonterminal paling kiri:

| Langkah | Hasil penurunan | Produksi yang dipakai |
|---|---|---|
| 0 | `program` | simbol awal |
| 1 | `kelas` | `program`, pengulangan `{ kelas }` nol kali |
| 2 | `class nama_kelas { atribut }` | `kelas`, pengulangan satu kali dengan pilihan `atribut` |
| 3 | `class pascal_case { atribut }` | `nama_kelas = pascal_case` |
| 4 | `class Toko { atribut }` | `pascal_case`: `T` dari `huruf_besar`, `o`, `k`, `o` dari `huruf_kecil` |
| 5 | `class Toko { tipe nama_atribut ; }` | `atribut = tipe , nama_atribut , ";"` |
| 6 | `class Toko { int nama_atribut ; }` | `tipe`: `i`, `n`, `t` dari `huruf` |
| 7 | `class Toko { int camel_case ; }` | `nama_atribut = camel_case` |
| 8 | `class Toko { int stok ; }` | `camel_case`: `s` dari `huruf_kecil`, `t`, `o`, `k` dari `huruf_kecil` |

Hasil langkah 8 sama dengan teks potongannya, jadi potongan itu anggota bahasa. Untuk potongan negatif `class Toko { int Stok; }`, langkah 1 sampai 7 sama, tetapi di langkah 8 `camel_case` harus dimulai `huruf_kecil`, sedangkan teksnya dimulai `S`. Tidak ada produksi yang bisa menghasilkan `S` di posisi itu, jadi derivasi gagal dan potongan tersebut bukan anggota bahasa.

## b) Parse Tree Tree-sitter

```js
// Grammar Tree-sitter DSL penamaan Java.
// Bedanya dengan grammar.lark: gaya penamaan langsung dipasang di posisi nama,
// jadi nama yang tidak sesuai gaya membuat derivasi gagal (muncul node ERROR).
module.exports = grammar({
  name: 'penamaan_java',

  rules: {
    // 1. struktur deklarasi
    program: $ => repeat1($.kelas),
    kelas: $ => seq('class', $.nama_kelas,
                    '{', repeat(choice($.atribut, $.method)), '}'),
    atribut: $ => seq($.tipe, $.nama_atribut, ';'),
    method: $ => seq($.tipe, $.nama_method, '(', ')', '{', '}'),

    // 2. posisi nama
    nama_kelas: $ => $.pascal_case,
    nama_atribut: $ => $.camel_case,
    nama_method: $ => $.camel_case,

    // 3. gaya penamaan
    pascal_case: $ => /[A-Z][A-Za-z0-9]*/,
    camel_case: $ => /[a-z][A-Za-z0-9]*/,

    // 4. token
    tipe: $ => /[A-Za-z][A-Za-z0-9]*/,
  },
});
```

Isinya sama dengan EBNF. Di Tree-sitter setiap nama adalah satu token, jadi gaya penamaan ditulis sebagai regex: `/[A-Z][A-Za-z0-9]*/` sama dengan `huruf_besar , { huruf_besar | huruf_kecil | angka }`. Gaya dipasang langsung di posisi nama, sehingga nama yang tidak sesuai gaya tidak punya derivasi dan muncul sebagai node `ERROR`.

Pada keluaran `--cst`, setiap baris diawali posisi awal dan akhir node (baris:kolom, dihitung dari 0). Teks dalam tanda petik adalah node anonim (kata kunci dan tanda baca), teks dalam backtick adalah isi token, dan tanda • menandai node yang di dalamnya ada kesalahan.

### Skenario Positif

```java
class Produk {
    String namaProduk;
    int stok;
    void tambahStok() { }
    double hitungHarga() { }
}

class Laporan2026 {
    int jumlahPesanan;
    String kodeToko1;
    void cetakRingkasan() { }
}
```

![Parse tree contoh/positif.java](gambar/parse_tree_positif.png)

Gambar di atas digambar dari keluaran `tree-sitter parse --xml` (node anonim tidak digambar). Keluaran asli `--cst`:

```
$ tree-sitter parse -p tree-sitter-penamaan --cst contoh/positif.java
0:0   - 12:0    program
0:0   - 5:1       kelas
0:0   - 0:5         "class"
0:6   - 0:12        nama_kelas
0:6   - 0:12          pascal_case `Produk`
0:13  - 0:14        "{"
1:4   - 1:22        atribut
1:4   - 1:10          tipe `String`
1:11  - 1:21          nama_atribut
1:11  - 1:21            camel_case `namaProduk`
1:21  - 1:22          ";"
2:4   - 2:13        atribut
2:4   - 2:7           tipe `int`
2:8   - 2:12          nama_atribut
2:8   - 2:12            camel_case `stok`
2:12  - 2:13          ";"
3:4   - 3:25        method
3:4   - 3:8           tipe `void`
3:9   - 3:19          nama_method
3:9   - 3:19            camel_case `tambahStok`
3:19  - 3:20          "("
3:20  - 3:21          ")"
3:22  - 3:23          "{"
3:24  - 3:25          "}"
4:4   - 4:28        method
4:4   - 4:10          tipe `double`
4:11  - 4:22          nama_method
4:11  - 4:22            camel_case `hitungHarga`
4:22  - 4:23          "("
4:23  - 4:24          ")"
4:25  - 4:26          "{"
4:27  - 4:28          "}"
5:0   - 5:1         "}"
7:0   - 11:1      kelas
7:0   - 7:5         "class"
7:6   - 7:17        nama_kelas
7:6   - 7:17          pascal_case `Laporan2026`
7:18  - 7:19        "{"
8:4   - 8:22        atribut
8:4   - 8:7           tipe `int`
8:8   - 8:21          nama_atribut
8:8   - 8:21            camel_case `jumlahPesanan`
8:21  - 8:22          ";"
9:4   - 9:21        atribut
9:4   - 9:10          tipe `String`
9:11  - 9:20          nama_atribut
9:11  - 9:20            camel_case `kodeToko1`
9:20  - 9:21          ";"
10:4  - 10:29       method
10:4  - 10:8          tipe `void`
10:9  - 10:23         nama_method
10:9  - 10:23           camel_case `cetakRingkasan`
10:23 - 10:24         "("
10:24 - 10:25         ")"
10:26 - 10:27         "{"
10:28 - 10:29         "}"
11:0  - 11:1        "}"
$ echo $?
0
```

Kedua class punya parse tree yang lengkap. Setiap `nama_kelas` turun ke `pascal_case`, dan setiap `nama_atribut` serta `nama_method` turun ke `camel_case`, tanpa satu pun node `ERROR`, sehingga Tree-sitter keluar dengan kode 0.

### Skenario Negatif

Potongan negatif berisi satu class yang sebagian namanya benar (`Produk`, `stok`), lalu nama-nama yang melanggar ketentuan a, c, dan d untuk ketiga jenis nama.

```java
class Produk {
    int stok;
    int harga_satuan;
    void tambah$Stok() { }
    String NamaProduk;
}

class Data_Pelanggan {
    String no.telp;
    void HitungTotal() { }
}

class Toko-Online { }

class produk { }

class 2ndPesanan { }
```

```
$ tree-sitter parse -p tree-sitter-penamaan --cst contoh/negatif.java
0:0   - 17:0    •program
0:0   - 5:1       •kelas
0:0   - 0:5          "class"
0:6   - 0:12         nama_kelas
0:6   - 0:12           pascal_case `Produk`
0:13  - 0:14        "{"
1:4   - 1:13        atribut
1:4   - 1:7           tipe `int`
1:8   - 1:12          nama_atribut
1:8   - 1:12            camel_case `stok`
1:12  - 1:13          ";"
2:4   - 2:21        •atribut
2:4   - 2:7           tipe `int`
2:8   - 2:13          nama_atribut
2:8   - 2:13            camel_case `harga`
2:13  - 2:20          •ERROR
2:13  - 2:20            •ERROR `_satuan`
2:20  - 2:21           ";"
3:4   - 3:26        •method
3:4   - 3:8            tipe `void`
3:9   - 3:15           nama_method
3:9   - 3:15             camel_case `tambah`
3:15  - 3:20          •ERROR
3:15  - 3:16            •ERROR `$`
3:16  - 3:20             pascal_case `Stok`
3:20  - 3:21           "("
3:21  - 3:22           ")"
3:23  - 3:24           "{"
3:25  - 3:26           "}"
4:4   - 4:22        •ERROR
4:4   - 4:10           tipe `String`
4:11  - 4:21           pascal_case `NamaProduk`
4:21  - 4:22           ";"
5:0   - 5:1          "}"
7:0   - 10:1      •kelas
7:0   - 7:5          "class"
7:6   - 7:11        •ERROR
7:6   - 7:10           nama_kelas
7:6   - 7:10             pascal_case `Data`
7:10  - 7:11          •ERROR `_`
7:11  - 7:20        nama_kelas
7:11  - 7:20          pascal_case `Pelanggan`
7:21  - 7:22        "{"
8:4   - 8:19        •atribut
8:4   - 8:10          tipe `String`
8:11  - 8:13          nama_atribut
8:11  - 8:13            camel_case `no`
8:13  - 8:18          •ERROR
8:13  - 8:18            •ERROR `.telp`
8:18  - 8:19           ";"
9:4   - 9:26        •ERROR
9:4   - 9:8            tipe `void`
9:9   - 9:20           pascal_case `HitungTotal`
9:20  - 9:21           "("
9:21  - 9:22           ")"
9:23  - 9:24           "{"
9:25  - 9:26           "}"
10:0  - 10:1         "}"
12:0  - 12:21     •kelas
12:0  - 12:5         "class"
12:6  - 12:11       •ERROR
12:6  - 12:10          nama_kelas
12:6  - 12:10            pascal_case `Toko`
12:10 - 12:11         •ERROR `-`
12:11 - 12:17       nama_kelas
12:11 - 12:17         pascal_case `Online`
12:18 - 12:19       "{"
12:20 - 12:21       "}"
14:0  - 14:16     •ERROR
14:0  - 14:5        "class"
14:6  - 14:12       •ERROR `produk`
14:13 - 14:14       "{"
14:15 - 14:16       "}"
16:0  - 16:20     •kelas
16:0  - 16:5        "class"
16:6  - 16:9        •ERROR
16:6  - 16:9          •ERROR `2nd`
16:9  - 16:16        nama_kelas
16:9  - 16:16          pascal_case `Pesanan`
16:17 - 16:18       "{"
16:19 - 16:20       "}"
contoh/negatif.java     Parse:    0.23 ms         1062 bytes/ms (ERROR [2, 13] - [2, 20])
$ echo $?
1
```

![Parse tree class pertama contoh/negatif.java](gambar/parse_tree_negatif_class1.png)

Gambar di atas adalah parse tree class pertama (baris 1 sampai 6), digambar dari keluaran `tree-sitter parse --xml`.

Pada atribut dan method, kalau kesalahan ada di tengah nama, seperti `harga_satuan`, `tambah$Stok`, dan `no.telp`, bagian depan nama masih bisa diturunkan dari `camel_case` (`harga` menjadi `camel_case`), lalu sisanya mulai dari karakter yang salah masuk ke `ERROR`. Pada nama class, Tree-sitter memulihkan diri dengan cara lain. Bagian depan `Data_Pelanggan` dan `Toko-Online` beserta karakter yang salah dibungkus `ERROR`, lalu sisanya (`Pelanggan`, `Online`) dibaca sebagai nama class. Kalau kesalahan ada di karakter pertama, seperti `NamaProduk`, `HitungTotal`, `produk`, dan `2ndPesanan`, tidak ada karakter yang bisa diturunkan dari gaya yang diminta, sehingga seluruh deklarasi atau bagian depan nama menjadi `ERROR`. Untuk `NamaProduk`, Tree-sitter membaca teks itu sebagai `pascal_case` ketika memulihkan diri, padahal di posisi atribut yang diterima hanya `camel_case`. Setelah `ERROR`, Tree-sitter melanjutkan parsing (error recovery), jadi deklarasi berikutnya tetap punya parse tree yang normal. Karena ada `ERROR`, Tree-sitter keluar dengan kode 1.

### Masukan yang Tidak Sesuai Grammar

```java
class Data Pelanggan {
    String nama;
}
```

```
$ tree-sitter parse -p tree-sitter-penamaan --cst contoh/salah_sintaks.java
0:0  - 3:0    •program
0:0  - 2:1      •kelas
0:0  - 0:5         "class"
0:6  - 0:10       •ERROR
0:6  - 0:10          nama_kelas
0:6  - 0:10            pascal_case `Data`
0:11 - 0:20       nama_kelas
0:11 - 0:20         pascal_case `Pelanggan`
0:21 - 0:22       "{"
1:4  - 1:16       atribut
1:4  - 1:10         tipe `String`
1:11 - 1:15         nama_atribut
1:11 - 1:15           camel_case `nama`
1:15 - 1:16         ";"
2:0  - 2:1        "}"
contoh/salah_sintaks.java       Parse:    0.10 ms          435 bytes/ms (ERROR [0, 6] - [0, 10])
$ echo $?
1
```

Nama `Data Pelanggan` terbaca sebagai dua token. `Data` masuk `ERROR`, lalu `Pelanggan` dianggap nama class-nya. Bagi Tree-sitter, nama yang salah gaya dan kesalahan susunan sama-sama `ERROR`. Pembedaan keduanya dilakukan di pipeline Lark pada bagian c.

## c) Pipeline Interpreter Lark

![Pipeline interpreter Lark](gambar/pipeline_lark.png)

1. **Membaca grammar.** Grammar dibaca sekali saat program mulai, lewat `Lark.open("grammar.lark", rel_to=__file__, parser="lalr", start=[...])`. Ada tiga simbol awal: `program` untuk berkas masukan, `pascal_case` dan `camel_case` untuk nama.
2. **Lexing.** Contextual lexer memecah teks menjadi token. Lexer ini hanya mencoba terminal yang diharapkan parser di posisi itu, sehingga `int` dibaca sebagai `TIPE` dan `stok` sebagai `NAMA` walaupun polanya tumpang tindih. Spasi dan baris baru dibuang.
3. **Parsing.** Parser LALR(1) menyusun token menjadi parse tree dengan shift dan reduce, dengan simbol awal `program`. Kalau ada karakter atau token yang tidak sesuai, Lark melempar `UnexpectedInput` lengkap dengan baris dan kolomnya, dan program berhenti dengan kode keluar 2.
4. **Menelusuri parse tree.** `PemeriksaNama`, turunan kelas `Visitor` milik Lark, menelusuri parse tree dari akar ke daun (`visit_topdown`), sehingga urutan laporan sama dengan urutan baris. Setiap node `nama_kelas`, `nama_atribut`, dan `nama_method` memanggil method yang namanya sama.
5. **Memeriksa nama.** `cek()` mem-parse ulang teks nama dengan simbol awal gaya yang diharuskan. Kalau berhasil, nama itu anggota bahasa gaya tersebut (`OK`). Kalau gagal, kolom kesalahan dari Lark menunjuk karakter pertama yang tidak bisa diturunkan (`SALAH`).
6. **Melapor.** `main()` mencetak hasil dan menentukan kode keluar 0 atau 1.

### Grammar Lark

```
// DSL pemeriksa penamaan Java: class, atribut, method

// 1. struktur deklarasi
program: kelas+
kelas: "class" nama_kelas "{" (atribut | method)* "}"
atribut: TIPE nama_atribut ";"
method: TIPE nama_method "(" ")" "{" "}"

// 2. posisi nama (gayanya diperiksa interpreter)
nama_kelas: NAMA
nama_atribut: NAMA
nama_method: NAMA

// 3. gaya penamaan
pascal_case: BESAR (BESAR | KECIL | ANGKA)*
camel_case: KECIL (BESAR | KECIL | ANGKA)*

// 4. token
TIPE: /[A-Za-z][A-Za-z0-9]*/
NAMA: /[^\s{}();]+/
BESAR: "A".."Z"
KECIL: "a".."z"
ANGKA: "0".."9"

%import common.WS
%ignore WS
```

Bagian 1 dan 3 sama dengan EBNF. Bedanya ada di bagian 2. Posisi nama tidak langsung diisi gaya, tetapi token `NAMA`, yaitu deretan karakter apa saja selain spasi dan tanda baca milik DSL (`{ } ( ) ;`). Gaya penamaan dijadikan simbol awal tambahan dan dipakai interpreter. Alasannya, parser berhenti di kesalahan pertama. Kalau gaya dipasang langsung seperti di EBNF, `harga_satuan` akan menghentikan parsing dan nama-nama sesudahnya tidak ikut diperiksa. Aturan penamaannya tetap sama dengan EBNF, hanya waktu pemeriksaannya yang dipindah ke interpreter, sesudah parse tree terbentuk.

Notasi `"A".."Z"` adalah rentang karakter, sama dengan `huruf_besar` di EBNF, dan `%ignore WS` membuang spasi di antara token.

### Interpreter

Potongan `kode/periksa.py` baris 9 sampai 44:

```python
from lark import Lark, Visitor
from lark.exceptions import UnexpectedInput

parser = Lark.open("grammar.lark", rel_to=__file__, parser="lalr",
                   start=["program", "pascal_case", "camel_case"])


class PemeriksaNama(Visitor):
    def __init__(self):
        self.hasil = []  # isinya (baris, jenis, nama, pesan)

    def cek(self, jenis, tree, gaya):
        nama = tree.children[0]
        try:
            parser.parse(nama, start=gaya)  # nama diturunkan dari simbol awal gaya
            pesan = "OK"
        except UnexpectedInput as e:
            k = e.column  # kolom tempat penurunan nama gagal
            pesan = f"SALAH: harus {gaya}, karakter ke-{k} '{nama[k - 1]}'"
        self.hasil.append((nama.line, jenis, str(nama), pesan))

    def nama_kelas(self, tree):
        self.cek("class", tree, "pascal_case")

    def nama_atribut(self, tree):
        self.cek("atribut", tree, "camel_case")

    def nama_method(self, tree):
        self.cek("method", tree, "camel_case")


def periksa(teks):
    tree = parser.parse(teks, start="program")
    pemeriksa = PemeriksaNama()
    pemeriksa.visit_topdown(tree)
    return pemeriksa.hasil
```

Ketiga jenis nama ditangani dengan bentuk yang sama: satu method `Visitor` yang memanggil `cek(jenis, tree, gaya)`. Isi `cek` hanya memanggil parser yang sama dengan simbol awal gaya. Jadi aturan penamaan tidak ditulis ulang di Python, tetapi diambil langsung dari grammar. Sisanya, `main()`, membaca berkas, memanggil `periksa()`, mencetak tabel hasil, dan mengembalikan kode keluar.

## d) Hasil dan Pembahasan

### Hasil Pemeriksaan

```
$ python periksa.py contoh/positif.java
contoh/positif.java
baris  jenis      nama             hasil
1      class      Produk           OK
2      atribut    namaProduk       OK
3      atribut    stok             OK
4      method     tambahStok       OK
5      method     hitungHarga      OK
8      class      Laporan2026      OK
9      atribut    jumlahPesanan    OK
10     atribut    kodeToko1        OK
11     method     cetakRingkasan   OK
9 nama diperiksa, 0 melanggar
$ echo $?
0
```

```
$ python periksa.py contoh/negatif.java
contoh/negatif.java
baris  jenis      nama             hasil
1      class      Produk           OK
2      atribut    stok             OK
3      atribut    harga_satuan     SALAH: harus camel_case, karakter ke-6 '_'
4      method     tambah$Stok      SALAH: harus camel_case, karakter ke-7 '$'
5      atribut    NamaProduk       SALAH: harus camel_case, karakter ke-1 'N'
8      class      Data_Pelanggan   SALAH: harus pascal_case, karakter ke-5 '_'
9      atribut    no.telp          SALAH: harus camel_case, karakter ke-3 '.'
10     method     HitungTotal      SALAH: harus camel_case, karakter ke-1 'H'
13     class      Toko-Online      SALAH: harus pascal_case, karakter ke-5 '-'
15     class      produk           SALAH: harus pascal_case, karakter ke-1 'p'
17     class      2ndPesanan       SALAH: harus pascal_case, karakter ke-1 '2'
11 nama diperiksa, 9 melanggar
$ echo $?
1
```

```
$ python periksa.py contoh/salah_sintaks.java
contoh/salah_sintaks.java: tidak sesuai grammar di baris 1 kolom 12
class Data Pelanggan {
           ^
nama tidak diperiksa
$ echo $?
2
```

Contoh positif lolos semua (9 nama, kode keluar 0). Contoh negatif menghasilkan 9 pelanggaran dari 11 nama (kode keluar 1), dan contoh yang tidak sesuai grammar dihentikan di baris 1 kolom 12 tanpa pemeriksaan nama (kode keluar 2).

| Nama | Jenis | Yang dilanggar |
|---|---|---|
| `harga_satuan` | atribut | mengandung underscore |
| `tambah$Stok` | method | mengandung tanda baca `$` |
| `NamaProduk` | atribut | huruf pertama kapital, seharusnya huruf kecil |
| `Data_Pelanggan` | class | ketentuan c, mengandung underscore |
| `no.telp` | atribut | mengandung tanda baca `.` |
| `HitungTotal` | method | huruf pertama kapital, seharusnya huruf kecil |
| `Toko-Online` | class | ketentuan c, mengandung tanda baca `-` |
| `produk` | class | ketentuan a, huruf pertama bukan huruf kapital |
| `2ndPesanan` | class | ketentuan a dan d, karakter pertama angka |

### Perbandingan dengan Tree-sitter

| Nama | Lark | Tree-sitter |
|---|---|---|
| `harga_satuan` | karakter ke-6 `_` | `camel_case 'harga'`, lalu `ERROR '_satuan'` |
| `tambah$Stok` | karakter ke-7 `$` | `camel_case 'tambah'`, lalu `ERROR` berisi `'$'` dan `'Stok'` |
| `NamaProduk` | karakter ke-1 `N` | seluruh deklarasi atribut menjadi `ERROR` |
| `Data_Pelanggan` | karakter ke-5 `_` | `ERROR` berisi `'Data'` dan `'_'`, lalu `nama_kelas 'Pelanggan'` |
| `no.telp` | karakter ke-3 `.` | `camel_case 'no'`, lalu `ERROR '.telp'` |
| `HitungTotal` | karakter ke-1 `H` | seluruh deklarasi method menjadi `ERROR` |
| `Toko-Online` | karakter ke-5 `-` | `ERROR` berisi `'Toko'` dan `'-'`, lalu `nama_kelas 'Online'` |
| `produk` | karakter ke-1 `p` | seluruh class menjadi `ERROR` |
| `2ndPesanan` | karakter ke-1 `2` | `ERROR '2nd'`, lalu `nama_kelas 'Pesanan'` |

Kedua alat sepakat. Setiap nama yang dilaporkan `SALAH` oleh Lark memunculkan `ERROR` di Tree-sitter yang mencakup karakter yang ditunjuk Lark, dan nama yang `OK` punya derivasi normal. Bedanya ada pada cara melanjutkan. Tree-sitter menebak cara memulihkan diri, sehingga `Data_Pelanggan` terlihat seolah-olah class bernama `Pelanggan`. Lark tidak perlu menebak karena strukturnya diperiksa dengan `NAMA` yang longgar, lalu setiap nama diperiksa utuh.

### Pembahasan dari Sisi Teori Bahasa

**Tiga lapisan.** Pemeriksaan ini melewati lapisan leksikal (teks dipecah menjadi token `class`, `TIPE`, `NAMA`, dan tanda baca, spasi dibuang), lapisan sintaksis (token disusun menurut grammar bebas konteks menjadi parse tree), dan lapisan aturan penamaan yang diperiksa setelah parse tree terbentuk. Pembagian ini sama dengan lexer, parser, dan analisis semantik di pertemuan sebelumnya. `harga_satuan` sah secara leksikal dan sintaksis di grammar Lark, tetapi melanggar aturan yang bergantung pada posisinya.

**Gaya penamaan adalah bahasa reguler.** Grammar gaya hanya memakai pilihan dan pengulangan `{ }`, tanpa aturan yang memanggil dirinya sendiri (rekursi), sehingga `pascal_case` setara dengan regex `[A-Z][A-Za-z0-9]*` dan bisa dikenali DFA di bawah. Langkah parser Lark saat menurunkan nama bisa dibaca seperti DFA itu: `BESAR` pertama memindahkan q0 ke q1, huruf atau angka berikutnya tetap di q1, dan karakter lain masuk ke state mati. Masuk ke state mati inilah yang di Lark muncul sebagai `UnexpectedInput` di kolom karakter tersebut.

![DFA untuk gaya pascal_case](gambar/dfa_pascal_case.png)

**Struktur ditulis sebagai grammar bebas konteks.** DSL ini belum punya struktur bersarang (class di dalam class atau blok di dalam blok), jadi bahasanya sebenarnya masih reguler. Grammar bebas konteks tetap dipakai karena menghasilkan parse tree yang memberi tahu jenis setiap nama, dan karena perluasan seperti class bersarang memang butuh rekursi yang tidak bisa ditangani bahasa reguler.

**Posisi menentukan aturan.** Token `NAMA` yang sama diperiksa dengan gaya yang berbeda tergantung induknya di parse tree, `pascal_case` di bawah `nama_kelas` dan `camel_case` di bawah `nama_atribut`. Ini mirip atribut warisan (inherited attribute) pada attribute grammar: informasi gaya yang diharuskan turun dari induk ke daun nama. Di EBNF dan Tree-sitter informasi itu ditulis langsung di grammar, sedangkan di Lark dijalankan oleh `Visitor`.

**Bahasa ketat dan bahasa longgar.** Misalkan L(E) adalah bahasa grammar EBNF dan L(S) bahasa grammar struktur di Lark, yang posisi namanya diisi `NAMA`. Setiap anggota L(E) juga anggota L(S), tetapi tidak sebaliknya: `class Toko { int Stok; }` anggota L(S) tetapi bukan anggota L(E). Program membagi masukan menjadi tiga kelompok. Teks yang bukan anggota L(S) ditolak sebagai kesalahan sintaks (kode keluar 2). Anggota L(S) yang punya nama salah gaya, yaitu yang membuatnya keluar dari L(E), dilaporkan `SALAH` (kode keluar 1). Sisanya lolos (kode keluar 0).

**Batasan.** Ketentuan b hanya bisa diperiksa sejauh huruf kapital. `Orderitem` tetap lolos walaupun seharusnya `OrderItem`, karena grammar tidak tahu batas kata tanpa kamus. Nama berspasi seperti `Data Pelanggan` dilaporkan sebagai kesalahan sintaks, bukan pelanggaran penamaan, karena spasi sudah memisahkan token di lapisan leksikal. Kata kunci Java seperti `int` atau `class` juga belum dilarang dipakai sebagai nama.

"""Pemeriksa penamaan class, atribut, dan method Java.

Pemakaian: python periksa.py <berkas>
Kode keluar: 0 semua nama sesuai, 1 ada nama yang melanggar,
             2 berkas tidak sesuai grammar (nama tidak diperiksa).
"""
import sys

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


def main(path):
    with open(path, encoding="utf-8") as f:
        teks = f.read()
    try:
        hasil = periksa(teks)
    except UnexpectedInput as e:
        print(f"{path}: tidak sesuai grammar di baris {e.line} kolom {e.column}")
        print(e.get_context(teks).rstrip())
        print("nama tidak diperiksa")
        return 2

    print(path)
    print(f"{'baris':<6} {'jenis':<10} {'nama':<16} hasil")
    for baris, jenis, nama, pesan in hasil:
        print(f"{baris:<6} {jenis:<10} {nama:<16} {pesan}")
    salah = sum(pesan != "OK" for _, _, _, pesan in hasil)
    print(f"{len(hasil)} nama diperiksa, {salah} melanggar")
    return 1 if salah else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

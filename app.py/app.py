import json
import os

from flask import Flask, jsonify, request


class Buku:
    def __init__(self, id, judul, penulis, tahun):
        self.id = id
        self.judul = judul
        self.penulis = penulis
        self.tahun = tahun

    def to_dict(self):
        return {"id": self.id, "judul": self.judul,
                "penulis": self.penulis, "tahun": self.tahun}


class Perpustakaan:
    """Mengelola data buku dan menyimpannya ke file JSON."""

    def __init__(self, file_data="buku.json"):
        self.__file = file_data
        self.__buku = {}
        self.__muat()

    def __muat(self):
        if os.path.exists(self.__file):
            with open(self.__file, encoding="utf-8") as f:
                for data in json.load(f):
                    self.__buku[data["id"]] = Buku(**data)

    def __simpan(self):
        with open(self.__file, "w", encoding="utf-8") as f:
            json.dump(self.semua(), f, indent=2)

    def semua(self):
        return [b.to_dict() for b in self.__buku.values()]

    def cari(self, id):
        return self.__buku.get(id)

    def tambah(self, judul, penulis, tahun):
        id_baru = max(self.__buku, default=0) + 1
        buku = Buku(id_baru, judul, penulis, tahun)
        self.__buku[id_baru] = buku
        self.__simpan()
        return buku

    def ubah(self, id, data):
        buku = self.cari(id)
        if buku is None:
            return None
        buku.judul = data.get("judul", buku.judul)
        buku.penulis = data.get("penulis", buku.penulis)
        buku.tahun = data.get("tahun", buku.tahun)
        self.__simpan()
        return buku

    def hapus(self, id):
        if self.__buku.pop(id, None) is None:
            return False
        self.__simpan()
        return True


class PerpustakaanAPI:
    """Menghubungkan class Perpustakaan dengan endpoint REST."""

    def __init__(self, perpustakaan):
        self.perpus = perpustakaan
        self.app = Flask(__name__)
        self.__daftar_route()

    def __daftar_route(self):
        rute = [
            ("/buku", "lihat_semua", self.lihat_semua, "GET"),
            ("/buku/<int:id>", "lihat_satu", self.lihat_satu, "GET"),
            ("/buku", "tambah", self.tambah, "POST"),
            ("/buku/<int:id>", "ubah", self.ubah, "PUT"),
            ("/buku/<int:id>", "hapus", self.hapus, "DELETE"),
        ]
        for url, nama, fungsi, method in rute:
            self.app.add_url_rule(url, nama, fungsi, methods=[method])

    def lihat_semua(self):
        return jsonify(self.perpus.semua())

    def lihat_satu(self, id):
        buku = self.perpus.cari(id)
        if buku is None:
            return jsonify(pesan="Buku tidak ditemukan"), 404
        return jsonify(buku.to_dict())

    def tambah(self):
        data = request.get_json(silent=True)
        wajib = ("judul", "penulis", "tahun")
        if not isinstance(data, dict) or not all(data.get(k) for k in wajib):
            return jsonify(pesan="judul, penulis, dan tahun wajib diisi"), 400
        buku = self.perpus.tambah(data["judul"], data["penulis"], data["tahun"])
        return jsonify(buku.to_dict()), 201

    def ubah(self, id):
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(pesan="Data harus berupa JSON"), 400
        buku = self.perpus.ubah(id, data)
        if buku is None:
            return jsonify(pesan="Buku tidak ditemukan"), 404
        return jsonify(buku.to_dict())

    def hapus(self, id):
        if not self.perpus.hapus(id):
            return jsonify(pesan="Buku tidak ditemukan"), 404
        return jsonify(pesan="Buku berhasil dihapus")

    def jalankan(self):
        self.app.run(debug=True)


if __name__ == "__main__":
    PerpustakaanAPI(Perpustakaan()).jalankan()

import requests

URL = "http://127.0.0.1:5000/buku"


def tampil(judul, res):
    print(f"\n== {judul} [{res.status_code}]")
    print(res.json())


res = requests.post(URL, json={"judul": "Laskar Pelangi",
                               "penulis": "Andrea Hirata", "tahun": 2005})
tampil("CREATE", res)
id_buku = res.json()["id"]

tampil("READ SEMUA", requests.get(URL))
tampil("READ SATU", requests.get(f"{URL}/{id_buku}"))
tampil("UPDATE", requests.put(f"{URL}/{id_buku}", json={"tahun": 2008}))
tampil("DELETE", requests.delete(f"{URL}/{id_buku}"))
tampil("CEK SETELAH DIHAPUS", requests.get(f"{URL}/{id_buku}"))

from typing import List, Optional 
from pydantic import BaseModel, ConfigDict, Field

class ChatExtractRequest(BaseModel):
    # validasi bahwa harus benar-benar ada karakter huruf sebelum diteruskan ke Gemini
    model_config = ConfigDict(str_strip_whitespace=True)

    raw_chat: str = Field(
        ..., # Field wajib diisi, kalau berupa request kosong, maka tidak akan diteruskan ke Gemini
        min_length=10, # Minimal 10 Karakter, supaya teks asal kayak "tes" tidak terkirim
        description='Raw copy-paste atau ringkasan percakapan dengan pelanggan di WhatsApp',
        examples=[ # contoh buat tes di Swagger UI 
            """Customer: siang min mau nanya klo bikin kaos lengan pendek warna navy trus sablon dtf logo PT di depan kena brp ya? 
            Admin: Halo kak, untuk kaos short sleeve dan sablon depan kita bisa di dada tengah, kanan atau kiri kak, 
            dan untuk di tengah kita terdapat ukuran 28x10cm jadi memanjang, lalu ukuran A4, dan A3. Customer: bahannya apa ya min? 
            Admin: untuk bahan kita menggunakan cotton combed 30s reaktif atau cotton combed 24s kak Customer: oke deh min mau pesen di dada 
            tengah yang memanjang 100 pcs yang combed 30s. terus ukuran M 30 pcs untuk ukuran L 50 pcs dan XL 20 pcs Admin: Siap kak, 
            ada tambahan lain? Customer: Sama sekalian topi item deh min bahannya pake apa ya dan kena berapa per pcs nya? 
            Admin: untuk topi kita pake bahan topi baseball kak dan ada di 30 ribu per pcs kak Customer: oke sekalian pesen juga berarti 100 ya min, bordir di depan aja 
            Admin: baik kak, atas nama siapa dan dikirim ke mana ya kak? 
            Customer: atas nama Yudha PT Indokoin Semesta 081213141516 kirim ke Sequis Tower, Jl. Jenderal Sudirman 
            No. Kav. 71 (Lantai 7 / Lantai 25), RT.5/RW.3, Senayan, Kec. Kebayoran Baru, Kota Jakarta Selatan, DKI Jakarta 12190 
            sama sebelum tanggal 5 udah jadi bisa ya min? Admin: mengingat pesanannya cukup banyak kemungkinan tanggal 9 baru selesai kak gimana? 
            Customer: tanggal 7 deh min bisa ya? Admin: kami coba usahakan dulu ya kak"""
        ] 
    )

class CustomerInfo(BaseModel):
    customer_name: Optional[str] = Field(
        default=None, description='Nama Pelanggan/PIC Pesanan, null jika tidak disebutkan'
    )
    company_name: Optional[str] = Field(
        default=None, description='Nama Perusahaan/instansi/komunitas pelanggan, null jika tidak disebutkan'
    )
    phone_number: Optional[str] = Field(
        default=None, description='Nomor Telepon Pelanggan, biasanya dimulai dari angka `08` atau `+628`, lalu null jika tidak disebutkan'
    )
    shipping_address: Optional[str] = Field(
        default=None, description='Alamat pengiriman lengkap, null jika tidak disebutkan'
    )

class SizeItem(BaseModel):
    size: str = Field(
        ...,
        description=(
            "Ukuran produk yang tersedia: "
            "untuk `Kaos` dan `Kaos Polo` yaitu `XS`, `S`, `M`, `L`, `XL`, `XXL (2XL)`, `XXXL (3XL)`, `XXXXL (4XL)`, `XXXXXL (5XL)`; "
            "untuk `Topi` yaitu `All Size`; "
            "untuk `Tote Bag Velcro` dan `Tote Bag Zipper` yaitu `25x35 cm`, `30x35 cm`, `30x40 cm`, `35x40 cm`."
        ),
    )
    quantity: int = Field(
        ...,
        description="Jumlah pesanan untuk ukuran tersebut (bilangan bulat positif)"
    )

class OrderItem(BaseModel):
    product_type: str = Field(
        ...,
        description=(
            "Jenis Produk yang tersedia yaitu: `Kaos`, `Kaos Polo`, `Jersey`, `Topi`, `Tote Bag Velcro` (jika memakai perekat/velcro), "
            "dan `Tote Bag Zipper` (jika memakai resleting/zipper). "
            "Jika pelanggan memesan tote bag tetapi tidak menyebutkan jenis penutupnya, isi dengan `Tote Bag` saja."
            "jika pelanggan menyebutkan `Kaos Oblong` maka itu sama dengan jenis produk `Kaos`"
        ),
    )

    sleeve_type: Optional[str] = Field(
        default=None, 
        description="""Tipe panjang lengan pada tipe produk `Kaos`, `Kaos Polo`, dan `Jersey`. 
        jika di percakapan disebutkan lengan pendek, maka isi dengan `Short Sleeve`.
        jika di percakapan disebutkan lengan panjang, maka isi dengan `Long Sleeve`. 
        jika di percakapan disebutkan oversize, maka isi dengan `Oversize`.
        jika di percakapan disebutkan raglan, maka isi dengan `Raglan`.
        isi dengan null untuk tipe produk `Topi`, `Tote Bag Velcro`, `Tote Bag Zipper`, atau jika panjang lengan tidak disebutkan."""
    )

    material: Optional[str] = Field(
        default=None, 
        description="""Jenis bahan yang tersedia yaitu: untuk tipe produk `Kaos` menggunakan bahan `Cotton Combed 24s` dan `Cotton Combed 30s`.
                    Lalu untuk `Kaos Polo` terdapat varian bahan `Polyester` dan `Lacoste Cotton Pique` sebagai varian bahan katunnya. Lalu untuk `Jersey` terdapat bahan `Dryfit Grade A` dan `Embos Topo`.
                    Lalu untuk `Topi`, isi bahan/material dengan `Baseball` dan untuk produk `Tote Bag Velcro` maupun `Tote Bag Zipper` menggunakan bahan `Kanvas`."""
    )

    color: Optional[str] = Field(
        default=None, 
        description="""Warna yang tersedia yaitu:
        Abu Tua
        Merah Maron
        Putih Bersih
        Hitam Solid
        Mustard
        Navy Tua
        Hijau Army
        Merah Solid
        Abu Misty M71
        Biru Turkish
        Biru Benhur
        Hijau Botol
        Orange
        Pink Baby
        Kuning Kenari
        Coklat Tua
        Biru Baby
        Hijau Tosca
        Cream
        Pink Fanta
        Ungu Lilac
        Teracota
        Dusty Pink
        Hijau Neon
        Ungu Violet
        Khaki
        Sage Green
        Steel Blue
        Salem
        Classic Blue
        Mint
        Caramel
        Pale Yellow
        Forest Green
        Light Gray
        Hijau Fuji
        Jika warna yang disepakati di percakapan mirip dengan salah satu warna-warna tersebut, maka pilihlah dari list warna tersebut yang mendekati. misal seperti `Maroon` yang berarti `Merah Maron`. isi dengan null jika warna yang disebutkan di percakapan, tidak ada yang mirip satupun dengan list warna-warna tadi.  
        """
    )

    customization_type: Optional[str] = Field(
        default=None,
        description=(
            "Jenis kustomisasi yang tersedia adalah `Sablon UV`, `Sablon DTF`, `Sablon Polyflex Glow in The Dark`, `Sablon Polyflex Bludru`, `Sablon Polyflex Metallic`, dan `Bordir Komputer`"
            "Isi dengan null selain jenis kustomisasi-kustomisasi tersebut atau jika jenis kustomisasi tidak disebutkan di percakapan."
        ),
    )

    customization_notes: Optional[str] = Field(
        default=None, description="""Kode detail posisi/area Sablon atau Bordir berdasarkan tipe produk:

        A. Khusus `Kaos` dan `Kaos Polo`:
        1. `A1`: Depan saja (spesifik dada kiri/kanan)
        2. `A2`: Depan (dada kiri/kanan) + Belakang (punggung) ukuran A4
        3. `A3`: Depan (dada kiri/kanan) + Belakang (punggung) ukuran A3
        4. `A4`: Depan saja (dada tengah, ukuran 28x10 cm memanjang seperti persegi panjang)
        5. `A5`: Depan saja (dada tengah, ukuran A4)
        6. `A6`: Depan saja (dada tengah, ukuran A3)
        7. `A7`: Depan (dada tengah) + Belakang (punggung) ukuran A4
        8. `A8`: Depan (dada tengah, ukuran A4) + Belakang (punggung) ukuran A3
        9. `A9`: Depan (dada tengah) + Belakang (punggung) ukuran A3

        B. Khusus `Tote Bag Velcro` dan `Tote Bag Zipper`:
        1. `1S 10x10`: Sablon 1 sisi ukuran 10x10 cm
        2. `1S 25x20`: Sablon 1 sisi ukuran 25x20 cm
        3. `1S 25x35`: Sablon 1 sisi ukuran 25x35 cm
        4. `2S 10x10`: Sablon 2 sisi ukuran 10x10 cm
        5. `2S 25x20`: Sablon 2 sisi ukuran 25x20 cm
        6. `2S 25x35`: Sablon 2 sisi ukuran 25x35 cm

        C. Khusus `Topi`:
        1. misal di percakapan hanya disebutkan depan saja atau belakang saja, yang berarti 1 titik sablon/bordir, maka isi dengan `1T`  
        2. misal di percakapan disebutkan di depan dan di belakang atau di posisi lainnya yang secara tidak langsung terhitung 2 titik sablon/bordir, maka isi dengan `2T`
        3. misal di percakapan disebutkan di depan, belakang, dan atas atau di posisi lainnya yang secara tidak langsung terhitung 3 titik sablon/bordir, maka isi dengan `3T`

        Jika detail posisi/titik kustomisasi tidak disebutkan atau posisinya selain keterangan dari daftar kode-kode tadi, wajib isi dengan null, jangan mengarang.
        """
    )

    size_breakdown: List[SizeItem] = Field(
        default_factory=list,
        description=(
            "Daftar rincian jumlah per ukuran yang dipesan "
            "(gunakan `All Size` hanya untuk `Topi`, dan gunakan `25x35 cm`, `30x35 cm`, `30x40 cm`, atau `35x40 cm` untuk `Tote Bag Velcro` & `Tote Bag Zipper`)"
            "kembalikan array kosong `[]` jika rincian jumlah ukuran tidak disebutkan di teks percakapan (misalnya dikirim lewat gambar atau menyusul)"
        ),
    )

# class blueprint supaya response Gemini persis seperti di class ini
class ChatExtractResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "customer_info": {
                    "customer_name": "Verdy",
                    "company_name": "PT Anugra Utama Makmur",
                    "phone_number": "083435383994",
                    "shipping_address": "JALAN PANGERAN JAYAKARTA KOMPLEK 123 NO. 10, RW. 07 RT. 006 Kec. SAWAH BESAR JAKARTA PUSAT - 10730",
                },
                "deadline_requested": "2026-11-24",
                "items": [
                    {
                        "product_type": "Kaos Polo",
                        "sleeve_type": "Short Sleeve",
                        "material": "Lacoste Cotton Pique",
                        "color": "Navy Tua",
                        "customization_type": "Bordir Komputer",
                        "customization_notes": "A2",
                        "size_breakdown": [
                            {"size": "M", "quantity": 30},
                            {"size": "L", "quantity": 50},
                            {"size": "XL", "quantity": 50},
                            {"size": "XXL (2XL)", "quantity": 20},
                        ],
                    },
                    {
                        "product_type": "Topi",
                        "sleeve_type": None,
                        "material": "Bahan Topi Baseball",
                        "color": "Hitam Solid",
                        "customization_type": "Bordir Komputer",
                        "customization_notes": "1T",
                        "size_breakdown": [
                            {"size": "All Size", "quantity": 150}
                        ],
                    },
                    {
                        "product_type": "Tote Bag Velcro",
                        "sleeve_type": None,
                        "material": "Kanvas",
                        "color": "Cream",
                        "customization_type": "Sablon DTF",
                        "customization_notes": "1S 25x20",
                        "size_breakdown": [
                            {"size": "30x40 cm", "quantity": 100}
                        ],
                    },
                ],
                "notes": None
            }
        }
    )

    customer_info: CustomerInfo
    deadline_requested: Optional[str] = Field(
        default=None, 
        description="""Target tanggal selesai pesanan hasil kesepakatan akhir kedua belah pihak dalam format `YYYY-MM-DD`
                    dihitung berdasarkan konteks waktu saat ini pada system instruction. isi dengan null jika tidak disebutkan."""
    )
    items: List[OrderItem]
    notes: Optional[str] = Field(
        default=None, description="Catatan tambahan pesanan misal untuk acara apa"
    )

class ErrorResponse(BaseModel):
    detail: str
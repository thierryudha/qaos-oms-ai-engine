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
            """[13.05, 03/12/2026] Thierry: selamat siang
            [13.07, 03/12/2026] QA'OS Kreasi Indonesia: siang pak/bu, ada yang bisa kami bantu
            [13.07, 03/12/2026] Thierry: saya mau bikin kaos oblong lengan pendek warna navy trus sablon dtf logo perusahan di depan kena brp ya?
            [13.07, 03/12/2026] QA'OS Kreasi Indonesia: untuk harga kami menyesuaikan posisi sablonnya pak, berikut posisi sablon yang ada
            [13.08, 03/12/2026] Thierry: bahannya pakai apa ya?
            [13.10, 03/12/2026] QA'OS Kreasi Indonesia: untuk bahan kita menggunakan cotton combed 30s reaktif atau cotton combed 24s reaktif pak untuk kaos oblong 
            [13.12, 03/12/2026] Thierry: kalau begitu mau posisi yang di dada tengah tapi memanjang 100 pcs yang combed 30s. rincian ukuran M 30 pcs untuk ukuran L 50 pcs dan XL 20 pcs
            [13.13, 03/12/2026] QA'OS Kreasi Indonesia: baik pak, ada tambahan lain?
            [13.15, 03/12/2026] Thierry: tote bag berapa per pcsnya?
            [13.17, 03/12/2026] QA'OS Kreasi Indonesia: untuk tote bag kita ada varian perekat dan resleting, bapak mau yang mana dan warna apa?
            [13.18, 03/12/2026] Thierry: yang resleting boleh deh, warna putih & gambar logo perusahaan ya di 2 sisi
            [13.20, 03/12/2026] QA'OS Kreasi Indonesia: mau yang ukuran berapa pak?
            [13.20, 03/12/2026] Thierry: yang 30 x 40 bagus sepertinya.
            [13.20, 03/12/2026] QA'OS Kreasi Indonesia: 30x40cm untuk ukurannya ya pak, lalu untuk ukuran sablonnya mau berapa pak?
            [13.20, 03/12/2026] Thierry: sablonnya yang ukuran 25x35
            [13.20, 03/12/2026] QA'OS Kreasi Indonesia: apakah 100 pcs juga pak?
            [13.20, 03/12/2026] Thierry: ya 
            [13.20, 03/12/2026] QA'OS Kreasi Indonesia: baik pak, atas nama siapa dan dikirim ke mana ya pak?
            [13.23, 03/12/2026] Thierry: atas nama Yudha PT Pertamina Patra Niaga 081213141516 kirim ke Sequis Tower, Jl. Jenderal Sudirman No. Kav. 71 (Lantai 7 / Lantai 25), RT.5/RW.3, Senayan, Kec. Kebayoran Baru, Kota Jakarta Selatan, DKI Jakarta 12190 sama sebelum tanggal 10 udah jadi bisa?
            [13.25, 03/12/2026] QA'OS Kreasi Indonesia: mengingat pesanannya cukup banyak kemungkinan tanggal 12 baru selesai seluruhnya pak
            [13.26, 03/12/2026] Thierry: tanggal 11 deh bisa ya?
            [13.28, 03/12/2026] QA'OS Kreasi Indonesia: kami coba usahakan dulu ya kak"""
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
            """Ukuran produk yang tersedia: 
            untuk `Kaos` dan `Kaos Polo` yaitu `XS`, `S`, `M`, `L`, `XL`, `XXL (2XL)`, `XXXL (3XL)`, `XXXXL (4XL)`, `XXXXXL (5XL)`; 
            untuk `Topi` yaitu `All Size`; 
            untuk `Tote Bag Velcro` dan `Tote Bag Zipper` yaitu:
            1. `25x35 cm` atau kalau di percakapan disebutnya secara terbalik seperti `35x25` maka tidak mengapa isi dengan `25x35 cm`.
            2. `30x35 cm` atau kalau di percakapan disebutkan secara terbalik seperti `35x30` maka tidak mengapa isi dengan `30x35 cm`.
            3. `30x40 cm` atau kalau di percakapan disebutkan secara terbalik seperti `40x30` maka tidak mengapa isi dengan `30x40 cm`.
            4. `35x40 cm` atau kalau di percakapan disebutkan secara terbalik seperti `40x35`, maka tidak mengapa isi dengan `35x40 cm`.
            isi dengan null jika di percakapan disebutkan selain daftar ukuran produk yang tersedia, jangan mengarang misal `20x30` kamu interpolasi ke yang terdekat menjadi `25x35 cm`."""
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
            "jika di percakapan disebutkan `Kaos Oblong` maka itu sama dengan jenis produk `Kaos`"
        ),
    )

    sleeve_type: Optional[str] = Field(
        default=None, 
        description="""Tipe panjang lengan pada setiap tipe produk. 
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah lengan pendek, maka isi dengan `Short Sleeve`.
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah kaos anak dan lengan pendek, maka isi dengan `Short Sleeve Anak`.
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah oversize dan lengan pendek, maka isi dengan `Short Sleeve Oversize`.
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah slimfit dan lengan pendek, maka isi dengan `Short Sleeve Slimfit`.
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah kaos anak dan lengan panjang, maka isi dengan `Long Sleeve Anak`.
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah rib long sleeve, maka isi dengan `Rib Long Sleeve`.
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah raglan, maka isi dengan `Raglan`.
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah raglan dan lengan panjang, maka isi dengan `Raglan Long Sleeve`.
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah raglan dan lengan pendek, maka isi dengan `Raglan Short Sleeve`.
        jika di percakapan dibahas secara implisit/eksplisit pesanannya adalah lengan panjang, maka isi dengan `Long Sleeve`. 
        jika di percakapan disebutkan raglan, maka isi dengan `Raglan`.
        isi dengan null untuk tipe produk `Topi`, `Tote Bag Velcro`, `Tote Bag Zipper`, atau jika tipe panjang lengan tidak disebutkan."""
    )

    material: Optional[str] = Field(
        default=None, 
        description="""Jenis bahan yang tersedia yaitu: `Cotton Combed 24s`, `Cotton Combed 30s`.
                    ada juga bahan `Polyester` untuk tipe produk `Kaos Polo`, yang biasanya disingkat di percakapan sebagai "pe" atau "PE", lalu ada bahan `Lacoste Cotton Pique` sebagai varian bahan katun dari tipe produk `Kaos Polo`. 
                    Lalu tipe produk `Jersey` terdapat varian bahan `Dryfit Grade A` dan `Embos Topo`.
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
            "Isi dengan null selain jenis-jenis kustomisasi tersebut atau jika jenis kustomisasi tidak disebutkan di percakapan."
        ),
    )

    customization_notes: Optional[str] = Field(
        default=None, description="""Kode detail posisi/area Sablon atau Bordir berdasarkan tipe produk:

        A. Khusus `Kaos` dan `Kaos Polo`:
        1. `A1`: jika disebut secara eksplisit `A1` atau menyebutkan posisi Depan saja (spesifik dada kiri/kanan)
        2. `A2`: jika disebut secara eksplisit `A2` atau menyebutkan posisi Depan (dada kiri/kanan) + Belakang (punggung) ukuran A4
        3. `A3`: jika disebut secara eksplisit `A3` atau menyebutkan posisi Depan (dada kiri/kanan) + Belakang (punggung) ukuran A3
        4. `A4`: jika disebut secara eksplisit `A4` atau menyebutkan posisi Depan saja (dada tengah, ukuran 28x10 cm memanjang seperti persegi panjang)
        5. `A5`: jika disebut secara eksplisit `A5` atau menyebutkan posisi Depan saja (dada tengah, ukuran A4)
        6. `A6`: jika disebut secara eksplisit `A6` atau menyebutkan posisi Depan saja (dada tengah, ukuran A3)
        7. `A7`: jika disebut secara eksplisit `A7` atau menyebutkan posisi Depan (dada tengah) + Belakang (punggung) ukuran A4
        8. `A8`: jika disebut secara eksplisit `A8` atau menyebutkan posisi Depan (dada tengah, ukuran A4) + Belakang (punggung) ukuran A3
        9. `A9`: jika disebut secara eksplisit `A9` atau menyebutkan posisi Depan (dada tengah) + Belakang (punggung) ukuran A3

        B. Khusus `Tote Bag Velcro` dan `Tote Bag Zipper`:
        1. `1S 10x10`: Sablon 1 sisi ukuran 10x10 cm
        2. `1S 25x20`: Sablon 1 sisi ukuran 25x20 cm
        3. `1S 25x35`: Sablon 1 sisi ukuran 25x35 cm
        4. `2S 10x10`: Sablon 2 sisi ukuran 10x10 cm
        5. `2S 25x20`: Sablon 2 sisi ukuran 25x20 cm
        6. `2S 25x35`: Sablon 2 sisi ukuran 25x35 cm

        C. Khusus `Topi`:
        1. misal di percakapan hanya disebutkan depan saja atau belakang saja atau di bagian manapun yang secara tidak langsung terhitung hanya 1 titik sablon/bordir, maka isi dengan `1T`  
        2. misal di percakapan disebutkan di depan dan di belakang atau di posisi lainnya yang secara tidak langsung terhitung 2 titik sablon/bordir, maka isi dengan `2T`
        3. misal di percakapan disebutkan di depan, belakang, dan atas, atau di posisi lainnya yang secara tidak langsung terhitung 3 titik sablon/bordir, maka isi dengan `3T`
        Jika detail posisi/titik kustomisasi tidak disebutkan atau posisinya selain keterangan dari daftar kode-kode tadi, wajib isi dengan null, jangan mengarang.
        """
    )

    size_breakdown: List[SizeItem] = Field(
        default_factory=list,
        description=(
            "Daftar rincian jumlah per ukuran yang dipesan "
            "kembalikan array kosong `[]` jika rincian jumlah ukuran tidak disebutkan di percakapan (misalnya dikirim lewat gambar atau menyusul)."
        ),
    )

# class blueprint supaya response Gemini persis seperti di class ini
class ChatExtractResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "customer_info": {
                    "customer_name": "Thierry",
                    "company_name": "PT Data Center Indonesia",
                    "phone_number": "081213141516",
                    "shipping_address": "Sequis Tower, Jl. Jenderal Sudirman No. Kav. 71 (Lantai 7 / Lantai 25), RT.5/RW.3, Senayan, Kec. Kebayoran Baru, Kota Jakarta Selatan, DKI Jakarta 12190",
                },
                "deadline_requested": "2026-12-18",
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
                        "material": "Baseball",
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
        default=None, description="Catatan tambahan pesanan. misal pesanan untuk acara company gathering"
    )

class ErrorResponse(BaseModel):
    detail: str
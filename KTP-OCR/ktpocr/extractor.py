import cv2
import json
import re
import pytesseract
from ktpocr.form import KTPInformation

class KTPOCR(object):
    def __init__(self, image):
        self.image = cv2.imread(image)
        self.gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        self.th, self.threshed = cv2.threshold(self.gray, 127, 255, cv2.THRESH_TRUNC)
        self.result = KTPInformation()
        self.master_process()

    def process(self, image):
        custom_config = r'--oem 3 --psm 6'
        raw_extracted_text = pytesseract.image_to_string(self.threshed, lang="ind")
        return raw_extracted_text

    def word_to_number_converter(self, word):
        word_dict = {
            '|': "1"
        }
        res = ""
        for letter in word:
            if letter in word_dict:
                res += word_dict[letter]
            else:
                res += letter
        return res

    def nik_extract(self, word):
        word_dict = {
            'b': "6", 'e': "2", 'D': "0", 'O': "0", 'o': "0",
            'I': "1", 'l': "1", '|': "1", 'Z': "2", 'S': "5",
            's': "5", 'B': "8", 'g': "9"
        }
        res = ""
        for letter in word:
            res += word_dict.get(letter, letter)
        res = re.sub(r'[^0-9]', '', res)
        return res[:16]

    def clean_field(self, text):
        if text is None:
            return ""
        text = text.replace('“', '').replace('”', '').strip()
        return text.strip('\'" ,.!-–—:;')

    def extract(self, extracted_result):
        self.result.golongan_darah = '-'

        for word in extracted_result.split("\n"):
            if "NIK" in word:
                word = word.split(':')
                self.result.nik = self.nik_extract(word[-1].replace(" ", ""))
                continue

            if "Nama" in word:
                word = word.split(':')
                self.result.nama = word[-1].replace('Nama ', '').lstrip('1').strip()
                self.result.nama = re.sub(r'[^A-Z\s]', '', self.result.nama.upper())
                continue

            if "Tempat" in word:
                parts = word.split(':')
                if len(parts) > 1:
                    tanggal_lahir_match = re.search(r"([0-9]{2}\-[0-9]{2}\-[0-9]{4})", parts[-1])
                    if tanggal_lahir_match:
                        self.result.tanggal_lahir = tanggal_lahir_match.group(0)
                        tempat_raw = parts[-1].replace(self.result.tanggal_lahir, '')
                        tempat_clean = re.sub(r'[^A-Z\s]', '', tempat_raw.upper()).strip()
                        tempat_clean = re.sub(r'\s+', ' ', tempat_clean)
                        tempat_clean = tempat_clean.split()
                        if tempat_clean:
                            self.result.tempat_lahir = ' '.join(tempat_clean[:2])
                continue

            if 'Darah' in word:
                jenis_kelamin_match = re.search(r"(LAKI-LAKI|LAKI|LELAKI|PEREMPUAN)", word, re.IGNORECASE)
                if jenis_kelamin_match:
                    jk = jenis_kelamin_match.group(0).upper()
                    if 'LAKI' in jk:
                        self.result.jenis_kelamin = "LAKI-LAKI"
                    elif 'PEREMPUAN' in jk:
                        self.result.jenis_kelamin = "PEREMPUAN"
                parts = word.split(':')
                if len(parts) > 1:
                    gol_darah_match = re.search(r"(O|A|B|AB)", parts[-1].upper())
                    if gol_darah_match:
                        self.result.golongan_darah = gol_darah_match.group(0)
                continue

            if 'Alamat' in word:
                match = re.search(r'Alamat\s*[:1]?\s*(.+)', word)
                if match:
                    alamat_raw = self.word_to_number_converter(match.group(1)).strip()
                    alamat_raw = alamat_raw.replace("Ji.", "Jl.")
                    alamat_raw = alamat_raw.replace("JLL", "Jl.")
                    alamat_parts = alamat_raw.split()
                    if len(alamat_parts) > 1 and re.fullmatch(r'[A-Za-z]{1,2}', alamat_parts[-1]):
                        alamat_parts.pop()
                    self.result.alamat = ' '.join(alamat_parts)

            if "Kecamatan" in word:
                parts = word.split(':')
                if len(parts) > 1:
                    self.result.kecamatan = parts[1].strip()

            if "Desa" in word:
                wrd = word.split()
                desa = []
                blacklist = {'KOTAADMINISTRASI', 'KOTA', 'VA', 'KABUPATEN', 'ADM'}
                for wr in wrd:
                    kata = wr.upper()
                    if 'desa' not in kata.lower() and ':' not in kata and not kata.isdigit() and kata not in blacklist:
                        desa.append(wr)
                self.result.kelurahan_atau_desa = ' '.join(desa).strip(' -–—:,.!')

            if 'Pekerjaan' in word:
                daftar_kota = {
                    'AMBON', 'ATAMBUA', 'BALIKPAPAN', 'BANDA ACEH', 'BANDUNG', 'BANGKALAN', 'BANJARBARU', 'BANJARMASIN',
                    'BANYUWANGI', 'BATAM', 'BEKASI', 'BIMA', 'BINJAI', 'BLITAR', 'BLORA', 'BOGOR',
                    'BONDOWOSO', 'BONTANG', 'CIANJUR', 'CILEGON', 'CIREBON', 'DENPASAR', 'DEPOK',
                    'ENDE', 'GRESIK', 'GUNUNGSITOLI', 'JAKARTA', 'JEMBER', 'KEDIRI', 'KEFAMENANU',
                    'KENDARI', 'KOTA', 'KUPANG', 'LABUAN BAJO', 'LAMONGAN', 'LEBAK', 'LHOKSEUMAWE',
                    'LUWUK', 'MAGELANG', 'MAGETAN', 'MAJALENGKA', 'MAKASSAR', 'MALANG', 'MANADO',
                    'MATARAM', 'MAUMERE', 'MEDAN', 'METRO', 'MOJOKERTO', 'MADIUN', 'NIAS', 'NGANJUK',
                    'PADANG', 'PALANGKA RAYA', 'PALU', 'PAMEKASAN', 'PANGKALPINANG', 'PALOPO',
                    'PAMEKASAN', 'PANGKALPINANG', 'PATI', 'PAREPARE', 'PEKANBARU', 'PONTIANAK', 'PROBOLINGGO',
                    'PURWOKERTO', 'RUTENG', 'SABANG', 'SALATIGA', 'SAMARINDA', 'SAMPANG', 'SAMPIT', 'SEMARANG', 'SERANG',
                    'SIBOLGA', 'SINGKAWANG', 'SITUBONDO', 'SOLO', 'SOLOK', 'SORONG', 'SUKABUMI', 'SUMENEP',
                    'SURABAYA', 'SURAKARTA', 'TANJUNGBALAI', 'TANJUNG PINANG', 'TARAKAN',
                    'TASIKMALAYA', 'TEGAL', 'TERNATE', 'TIDORE', 'TOMOHON', 'TRENGGALEK',
                    'TUBAN', 'TUAL', 'TULUNGAGUNG', 'WAINGAPU', 'YOGYAKARTA'
                }

                wrod = word.split()
                pekerjaan = []

                for wr in wrod:
                    kata = wr.upper().strip('.,')  # hapus titik dan koma
                    if (
                        '-' not in wr and
                        not re.match(r'^\d+$', wr) and
                        kata != 'PEKERJAAN' and
                        kata not in daftar_kota
                    ):
                        pekerjaan.append(wr.strip('.,'))

                pekerjaan_text = ' '.join(pekerjaan).strip()
                self.result.pekerjaan = pekerjaan_text if pekerjaan_text else '-'

            daftar_agama = ['ISLAM', 'KRISTEN', 'KATHOLIK', 'HINDU', 'BUDDHA', 'KONGHUCU']
            if 'Agama' in word:
                agama_text = word.replace('Agama', '').strip()
                if agama_text.startswith(':'):
                    agama_text = agama_text[1:].strip()
                agama_text = re.sub(r'[^A-Z ]+', '', agama_text.upper())

                for kata in agama_text.split():
                    if kata == 'KATOLIK':  # koreksi typo tanpa H
                        kata = 'KATHOLIK'
                    if kata in daftar_agama:
                        self.result.agama = kata
                        break

            if 'Perkawinan' in word:
                parts = word.split(':')
                if len(parts) > 1:
                    status = parts[1].strip()
                    match = re.search(r'(BELUM KAWIN|KAWIN|CERAI HIDUP|CERAI MATI)', status, re.IGNORECASE)
                    self.result.status_perkawinan = match.group(0).upper() if match else status.upper()

            if 'RT' in word or 'RW' in word or 'RTRW' in word:
                cleaned = word.replace('!', '1').replace('i', '1').replace('l', '1')\
                              .replace('O', '0').replace('o', '0').replace('S', '5').replace('s', '5')
                match = re.search(r'(\d{1,3})\s*/\s*(\d{1,3})', cleaned)
                if match:
                    self.result.rt = match.group(1).zfill(3)
                    self.result.rw = match.group(2).zfill(3)
                else:
                    self.result.rt = ''
                    self.result.rw = ''

        # Final cleanup
        self.result.nik = self.clean_field(self.result.nik)
        self.result.nama = self.clean_field(self.result.nama)
        self.result.tempat_lahir = self.clean_field(self.result.tempat_lahir)
        self.result.tanggal_lahir = self.clean_field(self.result.tanggal_lahir)
        self.result.jenis_kelamin = self.clean_field(self.result.jenis_kelamin)
        self.result.golongan_darah = self.clean_field(self.result.golongan_darah)
        if not self.result.golongan_darah.strip():
            self.result.golongan_darah = '-'
        self.result.alamat = self.clean_field(self.result.alamat)
        self.result.rt = self.clean_field(self.result.rt)
        self.result.rw = self.clean_field(self.result.rw)
        self.result.kelurahan_atau_desa = self.clean_field(self.result.kelurahan_atau_desa)
        self.result.kecamatan = self.clean_field(self.result.kecamatan)
        self.result.agama = self.clean_field(self.result.agama)
        self.result.status_perkawinan = self.clean_field(self.result.status_perkawinan)
        self.result.pekerjaan = self.clean_field(self.result.pekerjaan)
        self.result.kewarganegaraan = self.clean_field(self.result.kewarganegaraan)

    def master_process(self):
        raw_text = self.process(self.image)
        self.extract(raw_text)

    def to_json(self):
        return json.dumps(self.result.__dict__, indent=4)

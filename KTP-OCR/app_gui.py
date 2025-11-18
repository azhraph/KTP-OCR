import sys
import os
import json
import csv
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QLineEdit, QMessageBox, QScrollArea, QFormLayout
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from ocr import KTPOCR
from generator import DesignCertificate

class KTPApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KTP OCR & Sertifikat Generator")
        self.image_path = None
        self.data_fields = {}

        # Layouts
        main_layout = QVBoxLayout()
        top_layout = QHBoxLayout()
        form_layout = QFormLayout()

        # Upload Button
        self.btn_upload = QPushButton("Upload Gambar KTP")
        self.btn_upload.clicked.connect(self.upload_image)
        top_layout.addWidget(self.btn_upload)

        # Image Preview
        self.image_label = QLabel("Preview Gambar KTP")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMaximumSize(400, 250)
        top_layout.addWidget(self.image_label)

        # Scrollable form
        form_container = QWidget()
        form_container.setLayout(form_layout)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(form_container)

        # Data fields (11 kolom)
        self.fields = [
            "nama", "tempat_lahir", "tanggal_lahir", "jenis_kelamin",
            "alamat", "kelurahan_atau_desa", "kecamatan", "agama",
            "status_perkawinan", "pekerjaan", "kewarganegaraan"
        ]

        for field in self.fields:
            line = QLineEdit()
            self.data_fields[field] = line
            form_layout.addRow(field.replace('_', ' ').title(), line)

        # Tombol Generate
        self.btn_generate = QPushButton("Generate Sertifikat + Simpan Data")
        self.btn_generate.clicked.connect(self.generate_all)

        # Final Layout
        main_layout.addLayout(top_layout)
        main_layout.addWidget(scroll)
        main_layout.addWidget(self.btn_generate)

        self.setLayout(main_layout)
        self.resize(750, 600)

    def upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Pilih Gambar KTP", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.image_path = file_path
            pixmap = QPixmap(file_path)
            scaled_pixmap = pixmap.scaled(self.image_label.maximumSize(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.image_label.setPixmap(scaled_pixmap)
            self.extract_data()

    def extract_data(self):
        try:
            ocr = KTPOCR(self.image_path)
            data = json.loads(ocr.to_json())
            for field in self.fields:
                self.data_fields[field].setText(data.get(field, ""))
        except Exception as e:
            QMessageBox.critical(self, "OCR Gagal", str(e))

    def generate_all(self):
        # Ambil data dari form
        data = {field: self.data_fields[field].text().strip() for field in self.fields}

        if not data['nama']:
            QMessageBox.warning(self, "Validasi", "Nama tidak boleh kosong!")
            return

        # Simpan ke JSON
        json_path = "hasil_ktp2.json"
        all_data = []
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                try:
                    all_data = json.load(f)
                except:
                    all_data = []
        all_data.append(data)
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, indent=4)

        # Simpan ke CSV
        csv_path = "hasil_ktp.csv"
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.fields)
            writer.writeheader()
            writer.writerows(all_data)

        # Generate Sertifikat PNG
        try:
            DesignCertificate(data['nama'])
            QMessageBox.information(self, "Sukses", "Sertifikat berhasil dibuat dan data disimpan!")

            # Reset form dan gambar
            self.image_label.clear()
            self.image_label.setText("Preview Gambar KTP")
            self.image_path = None
            for field in self.fields:
                self.data_fields[field].clear()

        except Exception as e:
            QMessageBox.critical(self, "Gagal Buat Sertifikat", str(e))

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = KTPApp()
    window.show()
    sys.exit(app.exec_())

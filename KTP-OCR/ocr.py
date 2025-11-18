import os
import json
import cv2
import numpy as np
import pytesseract
import sys
import csv
from ktpocr import KTPOCR

def read(ktp_path):
    img = cv2.imread(ktp_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    th, threshed = cv2.threshold(gray, 127, 255, cv2.THRESH_TRUNC)
    result = pytesseract.image_to_string((threshed), lang="ind")
    final = []

    for word in result.split("\n"):
        if "”—" in word:
            word = word.replace("”—", ":")
        if "NIK" in word:
            nik_char = word.split()
        if "?" in word:
            word = word.replace("?", "7") 
        final.append(word)
    return final

if __name__ == "__main__": 
    try: 
        ktppath = sys.argv[1]    
    except:
        ktppath = None
        print('Definisikan jalur gambar Anda. Contoh: python ocr.py /path/of/image.jpg')

    if ktppath:
        ocr = KTPOCR(ktppath)
        word = ocr.to_json()
        print(word)
        filename = 'hasil_ktp.json'

        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                try:
                    data_all = json.load(f)
                    if not isinstance(data_all, list):
                        data_all = [data_all]
                except json.JSONDecodeError:
                    data_all = []
        else:
            data_all = []

        new_data = json.loads(word)
        data_all.append(new_data)

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data_all, f, indent=4)

        csv_file = 'hasil_ktp.csv'
        if data_all and isinstance(data_all, list):
            keys = data_all[0].keys()
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(data_all)
            print(f"Data berhasil disimpan ke {csv_file}")
        else:
            print("Data kosong atau format tidak sesuai untuk dikonversi ke CSV.")


        os.makedirs('CertificateGenerator', exist_ok=True)
        names_file = os.path.join('CertificateGenerator', 'names.txt')
        with open(names_file, 'w', encoding='utf-8') as f:
            for data in data_all:
                if 'nama' in data and data['nama']:
                    f.write(data['nama'] + '\n')
        print(f"Nama-nama berhasil disimpan ke {names_file}")

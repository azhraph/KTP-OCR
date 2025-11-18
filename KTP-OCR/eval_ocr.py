import json

with open('hasil_ktp.json', 'r', encoding='utf-8') as f:
    ground_truth = json.load(f)

with open('hasil_ktp2.json', 'r', encoding='utf-8') as f:
    ocr_result = json.load(f)

assert len(ground_truth) == len(ocr_result), "Jumlah data tidak sama!"

total_fields = 0
correct_fields = 0
total_chars = 0
correct_chars = 0

for gt_row, ocr_row in zip(ground_truth, ocr_result):
    for key in gt_row:
        total_fields += 1
        gt_value = gt_row.get(key, "").strip().upper()
        ocr_value = ocr_row.get(key, "").strip().upper()
        if gt_value == ocr_value:
            correct_fields += 1

        for c1, c2 in zip(gt_value, ocr_value):
            total_chars += 1
            if c1 == c2:
                correct_chars += 1

        total_chars += abs(len(gt_value) - len(ocr_value))

field_accuracy = correct_fields / total_fields * 100
char_accuracy = correct_chars / total_chars * 100

print(f"Akurasi per field: {field_accuracy:.2f}%")
print(f"Akurasi karakter: {char_accuracy:.2f}%")

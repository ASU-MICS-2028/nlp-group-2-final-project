"""Write the starter term list (c01 facts, Prosit 3 clinical words, common Ghanaian terms) to OUT_DIR.

Run first:  python data_scripts/medical_terms/build_starter.py OUT_DIR
"""
import csv,sys
rows=[]
def add(src,cat,words):
    for w in words.split():
        rows.append((w.lower(),cat,src))
# c01 key facts (PR 4, n3-scripts)
add("c01","drug","artemether lumefantrine paracetamol")
add("c01","condition","malaria")
add("c01","symptom","fever headache vomited cough allergies allergy")
add("c01","dose_unit","tablets twice daily hours g temperature")
# Prosit 3 AfriSpeech clinical transcripts (evidence/d1-manifest.csv + pilots)
add("afrispeech-prosit3","drug","diuretics diuretic thiazide laxative hepatotoxin sulfonylureas sulfonamides insulin contraceptives amiodarone desethylamiodarone suppository medications")
add("afrispeech-prosit3","condition","metastases necrosis tuberculoma tuberculosis rickets niddm anxiety cysts tumour")
add("afrispeech-prosit3","anatomy_clinical","carotid ganglia larynx thyroid parathyroids lymph collagen fibroblasts sinusoids macrophages intracranial uterus cervix adnexa ovarian nodal suction")
# Common in Ghanaian primary care (from memory; team to check against Ghana STG / NHIS list)
add("common-ghana","drug","ibuprofen diclofenac amoxicillin clavulanate ciprofloxacin metronidazole cotrimoxazole azithromycin doxycycline ceftriaxone cefuroxime flucloxacillin erythromycin gentamicin penicillin artesunate amodiaquine dihydroartemisinin piperaquine quinine sulfadoxine pyrimethamine metformin glibenclamide gliclazide amlodipine nifedipine lisinopril losartan hydrochlorothiazide bendroflumethiazide atenolol methyldopa hydralazine furosemide aspirin atorvastatin omeprazole salbutamol prednisolone chlorpheniramine loratadine cetirizine ors zinc albendazole mebendazole ferrous folic multivitamin oxytocin magnesium sulphate sulfate tramadol diazepam carbamazepine phenobarbital tenofovir lamivudine dolutegravir efavirenz isoniazid rifampicin ethambutol pyrazinamide fluconazole clotrimazole nystatin")
add("common-ghana","condition","hypertension diabetes pneumonia typhoid diarrhoea diarrhea gastroenteritis anaemia anemia asthma hiv preeclampsia eclampsia sickle ulcer gastritis uti otitis tonsillitis conjunctivitis malnutrition dehydration stroke cholera measles hepatitis meningitis schistosomiasis tumor")
add("common-ghana","symptom","vomiting nausea chills rigors dizziness fatigue weakness pain swelling rash itching palpitations breathlessness wheeze constipation bleeding convulsions jaundice polyuria thirst")
add("common-ghana","dose_unit","mg ml mcg tablet capsule capsules syrup injection thrice hourly units mmhg degrees")
seen={};out=[]
for w,c,s in rows:
    if w in seen: seen[w][2]+=";"+s; continue
    seen[w]=[w,c,s]; out.append(seen[w])
out.sort(key=lambda r:(r[1],r[0]))
d=sys.argv[1]
with open(d+"/medical_terms.csv","w",newline="") as f:
    wr=csv.writer(f); wr.writerow(["term","category","source"]); wr.writerows(out)
with open(d+"/medical_terms.txt","w") as f:
    f.write("\n".join(r[0] for r in out)+"\n")
from collections import Counter
print(len(out),Counter(r[1] for r in out),Counter(r[2].split(';')[0] for r in out))

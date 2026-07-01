import pandas as pd
import numpy as np

# =========================
# DATASET ASLI (48 baris)
# =========================

data = {
    'umur': [8,14,17,22,19,26,31,28,35,24,11,16,21,27,33,42,15,29,18,25,34,45,38,51,48,56,60,43,37,52,46,58,41,55,49,63,44,57,39,62,53,47,40,59,36,54,61,50],
    'jenis_kelamin': [1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0],
    'demam': [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,1,0,1,1,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1],
    'mual': [1,1,1,1,0,1,1,1,1,0,1,1,1,0,1,1,1,1,0,1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0],
    'muntah': [0,1,0,1,1,1,0,1,1,1,0,1,1,1,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0],
    'ruam': [1,1,1,0,1,1,1,1,0,1,0,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    'nyeri_otot': [1,1,1,1,1,1,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,0,1,0,0,1,0,0,0,1,0,0,0,1,0,0,1,0,0,1,0,0,0,1,0,0,0,1],
    'sakit_kepala': [1,1,1,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,1,0,0,0,0,1,0,0,0,1,0,0,0],
    'lemas': [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,1,1,1,0,0,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0],
    'mimisan': [0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    'lama_demam': [4,5,5,6,4,5,4,6,5,5,4,5,6,5,4,5,4,5,5,6,1,2,0,1,1,2,0,1,1,2,1,2,1,1,0,2,1,1,1,2,1,1,0,2,1,2,1,2],
    'nyeri_belakang_mata': [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    'nafsu_makan_menurun': [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    'pendarahan_gusi': [0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    'suhu_tubuh': [38.7,39.4,39.0,39.6,38.9,39.2,38.8,39.5,39.1,39.3,38.5,39.0,39.7,39.2,38.9,39.1,38.8,39.4,39.0,39.8,36.7,37.5,36.8,37.2,37.0,37.6,36.5,37.4,36.9,37.3,36.8,37.5,37.0,37.2,36.6,37.4,36.9,37.1,36.8,37.5,36.9,37.2,36.7,37.4,36.8,37.3,36.9,37.5],
    'hasil': ['DBD']*20 + ['Tidak DBD']*28
}

df = pd.DataFrame(data)

# =========================
# TAMBAH KOLOM DATA LAB
# =========================

np.random.seed(42)

trombosit_list  = []
hematokrit_list = []
leukosit_list   = []
ns1_list        = []

for _, row in df.iterrows():
    if row['hasil'] == 'DBD':
        trombosit_list.append(int(np.random.randint(40000, 130000)))
        hematokrit_list.append(round(np.random.uniform(44, 52), 1))
        leukosit_list.append(int(np.random.randint(2000, 4500)))
        ns1_list.append(1)
    else:
        trombosit_list.append(int(np.random.randint(150000, 400000)))
        hematokrit_list.append(round(np.random.uniform(36, 46), 1))
        leukosit_list.append(int(np.random.randint(4500, 11000)))
        ns1_list.append(0)

df['trombosit']  = trombosit_list
df['hematokrit'] = hematokrit_list
df['leukosit']   = leukosit_list
df['ns1']        = ns1_list

# =========================
# TAMBAH DATA AMBIGU (8 baris)
# =========================

data_ambigu = pd.DataFrame([
    {'umur':30,'jenis_kelamin':1,'demam':1,'mual':1,'muntah':0,'ruam':0,'nyeri_otot':0,'sakit_kepala':1,'lemas':1,'mimisan':0,'lama_demam':2,'nyeri_belakang_mata':0,'nafsu_makan_menurun':1,'pendarahan_gusi':0,'suhu_tubuh':37.8,'trombosit':140000,'hematokrit':43.0,'leukosit':5000,'ns1':0,'hasil':'Tidak DBD'},
    {'umur':25,'jenis_kelamin':0,'demam':1,'mual':1,'muntah':1,'ruam':0,'nyeri_otot':1,'sakit_kepala':1,'lemas':1,'mimisan':0,'lama_demam':3,'nyeri_belakang_mata':0,'nafsu_makan_menurun':1,'pendarahan_gusi':0,'suhu_tubuh':38.5,'trombosit':148000,'hematokrit':44.0,'leukosit':4200,'ns1':0,'hasil':'DBD'},
    {'umur':40,'jenis_kelamin':1,'demam':1,'mual':0,'muntah':0,'ruam':0,'nyeri_otot':1,'sakit_kepala':1,'lemas':0,'mimisan':0,'lama_demam':2,'nyeri_belakang_mata':0,'nafsu_makan_menurun':0,'pendarahan_gusi':0,'suhu_tubuh':39.0,'trombosit':180000,'hematokrit':42.0,'leukosit':6000,'ns1':0,'hasil':'Tidak DBD'},
    {'umur':18,'jenis_kelamin':0,'demam':1,'mual':1,'muntah':0,'ruam':1,'nyeri_otot':0,'sakit_kepala':0,'lemas':1,'mimisan':0,'lama_demam':3,'nyeri_belakang_mata':1,'nafsu_makan_menurun':1,'pendarahan_gusi':0,'suhu_tubuh':38.8,'trombosit':120000,'hematokrit':45.0,'leukosit':3800,'ns1':1,'hasil':'DBD'},
    {'umur':7,'jenis_kelamin':1,'demam':1,'mual':1,'muntah':1,'ruam':0,'nyeri_otot':0,'sakit_kepala':1,'lemas':1,'mimisan':0,'lama_demam':3,'nyeri_belakang_mata':0,'nafsu_makan_menurun':1,'pendarahan_gusi':0,'suhu_tubuh':38.6,'trombosit':135000,'hematokrit':44.5,'leukosit':4100,'ns1':0,'hasil':'DBD'},
    {'umur':55,'jenis_kelamin':0,'demam':1,'mual':1,'muntah':1,'ruam':1,'nyeri_otot':1,'sakit_kepala':1,'lemas':1,'mimisan':0,'lama_demam':3,'nyeri_belakang_mata':1,'nafsu_makan_menurun':1,'pendarahan_gusi':0,'suhu_tubuh':38.9,'trombosit':160000,'hematokrit':43.5,'leukosit':5500,'ns1':0,'hasil':'Tidak DBD'},
    {'umur':32,'jenis_kelamin':1,'demam':1,'mual':0,'muntah':0,'ruam':0,'nyeri_otot':1,'sakit_kepala':1,'lemas':0,'mimisan':0,'lama_demam':2,'nyeri_belakang_mata':0,'nafsu_makan_menurun':0,'pendarahan_gusi':0,'suhu_tubuh':38.2,'trombosit':155000,'hematokrit':43.0,'leukosit':4500,'ns1':1,'hasil':'DBD'},
    {'umur':65,'jenis_kelamin':0,'demam':1,'mual':1,'muntah':0,'ruam':0,'nyeri_otot':0,'sakit_kepala':0,'lemas':1,'mimisan':0,'lama_demam':2,'nyeri_belakang_mata':0,'nafsu_makan_menurun':1,'pendarahan_gusi':0,'suhu_tubuh':37.9,'trombosit':145000,'hematokrit':42.5,'leukosit':4800,'ns1':0,'hasil':'Tidak DBD'},
])

df_final = pd.concat([df, data_ambigu], ignore_index=True)
df_final.to_csv('dbd_dataset_baru.csv', index=False)

print(f"Dataset berhasil dibuat!")
print(f"Total data  : {len(df_final)}")
print(f"DBD         : {len(df_final[df_final['hasil']=='DBD'])}")
print(f"Tidak DBD   : {len(df_final[df_final['hasil']=='Tidak DBD'])}")
print(f"Kolom       : {list(df_final.columns)}")
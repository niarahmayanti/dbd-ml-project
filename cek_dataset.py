import kagglehub
from kagglehub import KaggleDatasetAdapter

df = kagglehub.load_dataset(
    KaggleDatasetAdapter.PANDAS,
    "wildarahmariskika/data-penyakit-demam-berdarah-dengue"
)

print(df.head())
print(df.columns)
print(df.shape)